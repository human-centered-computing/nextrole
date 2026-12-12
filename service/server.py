import base64
import json
import os
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

import jwt
from module_catalog import load_catalog

MODULES, PERMISSIONS = load_catalog()


HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "8096"))
NEXTID_URL = os.getenv("NEXTROLE_NEXTID_URL", "http://nextid:8080").rstrip("/")
REALM = os.environ["NEXTROLE_NEXTID_REALM"]
ISSUER = os.environ["NEXTROLE_ISSUER_URI"].rstrip("/")
CLIENT_ID = os.getenv("NEXTROLE_NEXTID_CLIENT_ID", "nextid-admin-api")
CLIENT_SECRET = os.getenv("NEXTROLE_NEXTID_CLIENT_SECRET", "")
ADMIN_USERNAME = os.getenv("NEXTROLE_NEXTID_ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("NEXTROLE_NEXTID_ADMIN_PASSWORD", "")
NEXTLOG_URL = os.getenv(
    "NEXTROLE_NEXTLOG_AUDIT_URL",
    "http://nextlog-core:8095/api/audit-events",
)
NEXTLOG_API_KEY = os.getenv("NEXTLOG_INGEST_API_KEY", "")
TIMEOUT = float(os.getenv("NEXTROLE_HTTP_TIMEOUT_SECONDS", "8"))

ROLE_RISK = {
    "NEXTID_SUPERADMIN": "CRITICAL",
    "NEXTID_APP_SUPERADMIN": "CRITICAL",
    "NEXTID_ADMIN": "HIGH",
    "NEXTID_ACCESS_MANAGER": "HIGH",
    "NEXTID_USER_LIFECYCLE_MANAGER": "HIGH",
    "nextlog.admin": "HIGH",
    "realm-admin": "CRITICAL",
    "manage-users": "HIGH",
    "manage-realm": "CRITICAL",
}
MONITOR_PILOT_PERMISSION = "nextmonitor.lifecycle.test"
MONITOR_PILOT_AUDIENCE = "nextmonitor-api"
MONITOR_PORTAL_CLIENT = "nextlife-web"
MONITOR_PILOT_DECISION = "/api/nextrole/nextmonitor/pilot/decision"
MONITOR_INSTALLED_DECISION = "/api/nextrole/nextmonitor/installed/decision"
MONITOR_INSTALLED_ENABLED = os.getenv("NEXTROLE_ENABLE_INSTALLED_MONITOR") == "true"
MONITOR_INSTALLED_PERMISSION = "nextmonitor.lifecycle.manage"
MONITOR_INSTALLED_AUDIENCE = "nextmonitor-installed-api"
MONITOR_INSTALLED_TARGETS = frozenset({"nextai", "nextcontribution", "nextorg", "nextproject",
                                      "nextresult", "nextvoice", "nextshield", "nextledger"})
MONITOR_INSTALLED_ACTIONS = frozenset({"status", "start", "stop"})

IGNORED_CLIENTS = {
    "account",
    "account-console",
    "admin-cli",
    "broker",
    "realm-management",
    "security-admin-console",
}
WRITE_ROLES = {
    "NEXTID_SUPERADMIN",
    "NEXTID_APP_SUPERADMIN",
    "NEXTID_ADMIN",
    "NEXTID_ACCESS_MANAGER",
}
READ_ROLES = WRITE_ROLES | {"NEXTID_AUDITOR", "NEXTID_SUPPORT", "nextrole.view"}
READ_GROUPS = {
    "/system/superadmins",
    "/system/admins",
    "/system/auditors",
    "/system/support",
    "/system/user-lifecycle-managers",
}
WRITE_GROUPS = {
    "/system/superadmins",
    "/system/admins",
    "/system/user-lifecycle-managers",
}
JWKS_CLIENT = jwt.PyJWKClient(
    f"{NEXTID_URL}/realms/{REALM}/protocol/openid-connect/certs",
    cache_keys=True,
)


class ApiError(Exception):
    def __init__(self, status, message, details=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details


def utc_iso(timestamp=None):
    value = timestamp if timestamp is not None else time.time()
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def json_bytes(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()


def request_json(method, url, headers=None, body=None, expected=(200,)):
    data = None
    request_headers = {"Accept": "application/json", **(headers or {})}
    if body is not None:
        if isinstance(body, bytes):
            data = body
        else:
            data = json_bytes(body)
            request_headers["Content-Type"] = "application/json"
    request = Request(url, data=data, headers=request_headers, method=method)
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            raw = response.read()
            if response.status not in expected:
                raise ApiError(response.status, f"Unexpected upstream status: {response.status}")
            if not raw:
                return None
            return json.loads(raw.decode())
    except HTTPError as error:
        raw = error.read().decode(errors="replace")
        try:
            details = json.loads(raw)
        except json.JSONDecodeError:
            details = raw
        raise ApiError(error.code, "Upstream request failed", details) from error
    except (URLError, TimeoutError, OSError) as error:
        raise ApiError(502, "NextID is unavailable", str(error)) from error


class NextIdClient:
    def __init__(self):
        self.access_token = ""
        self.access_token_expires_at = 0
        self.catalog_expires_at = 0
        self.groups_cache = []
        self.clients_cache = []
        self.roles_cache = []

    def token(self):
        if self.access_token and self.access_token_expires_at > time.time() + 15:
            return self.access_token
        token_url = f"{NEXTID_URL}/realms/{REALM}/protocol/openid-connect/token"
        form = {"grant_type": "client_credentials", "client_id": CLIENT_ID}
        if CLIENT_SECRET:
            form["client_secret"] = CLIENT_SECRET
        elif ADMIN_USERNAME and ADMIN_PASSWORD:
            token_url = f"{NEXTID_URL}/realms/master/protocol/openid-connect/token"
            form = {
                "grant_type": "password",
                "client_id": "admin-cli",
                "username": ADMIN_USERNAME,
                "password": ADMIN_PASSWORD,
            }
        else:
            raise ApiError(
                503,
                "NextRole NextID credentials are not configured",
                "Set NEXTROLE_NEXTID_CLIENT_SECRET or the NextID admin fallback variables.",
            )
        result = request_json(
            "POST",
            token_url,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            body=urlencode(form).encode(),
        )
        self.access_token = result["access_token"]
        self.access_token_expires_at = time.time() + int(result.get("expires_in", 60))
        return self.access_token

    def admin(self, method, path, body=None, expected=(200,)):
        url = f"{NEXTID_URL}/admin/realms/{REALM}/{path.lstrip('/')}"
        return request_json(
            method,
            url,
            headers={"Authorization": f"Bearer {self.token()}"},
            body=body,
            expected=expected,
        )

    def validate_user_token(self, token):
        try:
            signing_key = JWKS_CLIENT.get_signing_key_from_jwt(token)
            return jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                issuer=ISSUER,
                options={"verify_aud": False},
            )
        except jwt.ExpiredSignatureError as error:
            raise ApiError(401, "Bearer token has expired") from error
        except jwt.InvalidTokenError as error:
            raise ApiError(401, "Invalid identity bearer token") from error

    def authorize_monitor_pilot(self, token):
        """Explicit, non-administrative write decision for the local test operator."""
        try:
            signing_key = JWKS_CLIENT.get_signing_key_from_jwt(token)
            claims = jwt.decode(token, signing_key.key, algorithms=["RS256"],
                                issuer=ISSUER, audience=MONITOR_PILOT_AUDIENCE,
                                options={"require": ["sub", "iss", "aud", "exp", "iat"]})
        except (jwt.InvalidTokenError, jwt.PyJWKClientError) as error:
            raise ApiError(401, "Invalid NextMonitor identity token") from error
        if (claims.get("azp") != MONITOR_PORTAL_CLIENT or claims.get("typ") != "Bearer"
                or not isinstance(claims.get("sub"), str) or not claims["sub"]):
            raise ApiError(401, "Wrong NextMonitor identity token")
        realm = claims.get("realm_access")
        roles = realm.get("roles") if isinstance(realm, dict) else None
        if not isinstance(roles, list) or MONITOR_PILOT_PERMISSION not in roles:
            raise ApiError(403, "Explicit NextMonitor test permission is required")
        return {"permitted": True, "permission": MONITOR_PILOT_PERMISSION}

    def authorize_monitor_installed(self, token, module, action):
        if not MONITOR_INSTALLED_ENABLED:
            raise ApiError(404, "Endpoint not found")
        if (not isinstance(module, str) or module not in MONITOR_INSTALLED_TARGETS
                or not isinstance(action, str) or action not in MONITOR_INSTALLED_ACTIONS):
            raise ApiError(400, "Invalid installed lifecycle target or action")
        try:
            signing_key = JWKS_CLIENT.get_signing_key_from_jwt(token)
            claims = jwt.decode(token, signing_key.key, algorithms=["RS256"], issuer=ISSUER,
                                audience=MONITOR_INSTALLED_AUDIENCE,
                                options={"require": ["sub", "iss", "aud", "exp", "iat"]})
        except (jwt.InvalidTokenError, jwt.PyJWKClientError) as error:
            raise ApiError(401, "Invalid installed lifecycle identity token") from error
        if (claims.get("azp") != MONITOR_PORTAL_CLIENT or claims.get("typ") != "Bearer"
                or not isinstance(claims.get("sub"), str) or not claims["sub"]):
            raise ApiError(401, "Wrong installed lifecycle identity token")
        realm = claims.get("realm_access")
        roles = realm.get("roles") if isinstance(realm, dict) else None
        scoped = f"nextmonitor.lifecycle.{module}.{action}"
        if not isinstance(roles, list) or not all(role in roles for role in (MONITOR_INSTALLED_PERMISSION, scoped)):
            raise ApiError(403, "Explicit installed lifecycle permission and target scope are required")
        return {"permitted": True, "permission": MONITOR_INSTALLED_PERMISSION, "module": module, "action": action}

    def catalog(self, force=False):
        if not force and self.catalog_expires_at > time.time():
            return self.groups_cache, self.clients_cache, self.roles_cache
        groups = []
        for root in self.admin("GET", "groups?briefRepresentation=false&max=1000") or []:
            groups.extend(self._group_tree(root))
        clients = [
            client for client in self.admin("GET", "clients?max=1000") or []
            if self._application_client(client)
        ]
        realm_roles = self.admin("GET", "roles?briefRepresentation=false&max=1000") or []
        roles = [self._role_model(role, "REALM", "nextid", "NextID") for role in realm_roles]
        for client in clients:
            client_roles = self.admin(
                "GET",
                f"clients/{client['id']}/roles?briefRepresentation=false&max=1000",
            ) or []
            roles.extend(
                self._role_model(role, "CLIENT", client["clientId"], display_name(client["clientId"]))
                for role in client_roles
            )
        self.groups_cache = groups
        self.clients_cache = clients
        self.roles_cache = roles
        self.catalog_expires_at = time.time() + 20
        return groups, clients, roles

    def _group_tree(self, group):
        result = [group]
        children = self.admin(
            "GET",
            f"groups/{group['id']}/children?briefRepresentation=false&max=1000",
        ) or []
        for child in children:
            result.extend(self._group_tree(child))
        return result

    def _application_client(self, client):
        client_id = client.get("clientId", "")
        return (
            client.get("enabled", True)
            and not client.get("serviceAccountsEnabled", False)
            and client_id not in IGNORED_CLIENTS
            and not client_id.endswith("-api")
            and "session-monitor" not in client_id
            and not client_id.startswith("${")
            and (
                client_id.startswith("next")
                or client_id in {"formio", "minio", "superset"}
            )
        )

    def _role_model(self, role, kind, application_code, application_name):
        raw_code = role["name"]
        code = raw_code if kind == "REALM" else f"{application_code}:{raw_code}"
        risk = risk_level(raw_code)
        return {
            "code": code,
            "rawCode": raw_code,
            "roleId": role["id"],
            "kind": kind,
            "containerId": role.get("containerId"),
            "clientId": application_code if kind=="CLIENT" else None,
            "enforcement": PERMISSIONS.get(raw_code,{}).get("enforcement","EXISTING"),
            "name": PERMISSIONS.get(raw_code,{}).get("name") or readable_role(raw_code),
            "description": role.get("description") or f"{raw_code} NextID rolü",
            "applicationCode": application_for_role(raw_code, application_code),
            "applicationName": display_name(application_for_role(raw_code, application_code)),
            "riskLevel": risk,
            "approvalRequired": risk in {"HIGH", "CRITICAL"},
        }


nextid = NextIdClient()


def risk_level(role_code):
    if role_code in PERMISSIONS:return PERMISSIONS[role_code]["riskLevel"]
    if role_code in ROLE_RISK:
        return ROLE_RISK[role_code]
    normalized = role_code.upper()
    if "SUPERADMIN" in normalized or "REALM-ADMIN" in normalized:
        return "CRITICAL"
    if normalized.endswith(".GLOBAL"):return "CRITICAL"
    if normalized.endswith(".DELETE"):return "HIGH"
    if "ADMIN" in normalized or "MANAGE" in normalized or "ACCESS_MANAGER" in normalized:
        return "HIGH"
    if "AUDIT" in normalized or "APPROVE" in normalized or "SECURITY" in normalized:
        return "MEDIUM"
    return "LOW"


def readable_role(code):
    return code.replace(".", " ").replace("_", " ").replace("-", " ").title()


def application_for_role(role_code, default="nextid"):
    lower=role_code.lower()
    for code in sorted(set(MODULES)|{"nextid","nextlife","nextlog","nextrole","nextorg","nextvoice","nextsupport"},key=len,reverse=True):
        if lower==code or any(lower.startswith(code+boundary) for boundary in ['.','_','-']):return code
    aliases={"formio":"nextform","minio":"nextstorage","superset":"nextview"}
    if lower in aliases:return aliases[lower]
    if default!=role_code:return application_for_role(default,default)
    return aliases.get(default,default)


def display_name(code):
    if code in MODULES:return MODULES[code]["name"]
    special = {
        "nextid": "NextID",
        "nextlife": "NextLife",
        "nextlog": "NextLog",
        "nextrole": "NextRole",
        "nextdeveloper": "NextDeveloper",
        "nextdocs": "NextDocs",
        "nextform": "NextForm",
        "nextcollect": "NextCollect",
        "nexttask": "NextTask",
        "nextvote": "NextVote",
        "nextview": "NextView",
    }
    return special.get(code.lower(), code.replace("-", " ").replace("_", " ").title())


def icon_for(code):
    name = display_name(code).replace("Next", "")
    return (name[:2] or code[:2]).upper()


def user_summary(user, groups=None):
    attributes = user.get("attributes") or {}
    group_paths = [group.get("path", group.get("name", "")) for group in (groups or [])]
    first_name = user.get("firstName", "")
    last_name = user.get("lastName", "")
    display = f"{first_name} {last_name}".strip() or user.get("username", "")
    return {
        "id": user["id"],
        "username": user.get("username", ""),
        "displayName": display,
        "email": user.get("email", ""),
        "department": first_attribute(attributes, "department", "organization", default="NextID"),
        "title": first_attribute(attributes, "title", "jobTitle", default="Kullanıcı"),
        "groups": group_paths,
    }


def first_attribute(attributes, *keys, default=""):
    for key in keys:
        value = attributes.get(key)
        if isinstance(value, list) and value:
            return value[0]
        if isinstance(value, str) and value:
            return value
    return default


def role_assignments(mapping, source, source_label, target_type, target_id, roles):
    assignments = []
    realm_mappings = mapping.get("realmMappings") or []
    client_mappings = mapping.get("clientMappings") or {}
    for role in realm_mappings:
        catalog_role = find_role(roles, role["name"], "REALM")
        if catalog_role:
            assignments.append(
                assignment_model(
                    catalog_role, source, source_label, target_type, target_id, role
                )
            )
    for client_id, client_mapping in client_mappings.items():
        for role in client_mapping.get("mappings") or []:
            catalog_role = find_role(roles, role["name"], "CLIENT", client_id)
            if catalog_role:
                assignments.append(
                    assignment_model(
                        catalog_role, "CLIENT" if source == "DIRECT" else source,
                        source_label if source != "DIRECT" else client_id,
                        target_type, target_id, role,
                    )
                )
    return assignments


def find_role(roles, raw_code, kind, client_id=None):
    for role in roles:
        if role["rawCode"] != raw_code or role["kind"] != kind:
            continue
        if kind == "REALM" or role["code"].startswith(f"{client_id}:"):
            return role
    return None


def assignment_model(role, source, source_label, target_type, target_id, representation):
    payload = {
        "targetType": target_type,
        "targetId": target_id,
        "kind": role["kind"],
        "roleId": representation["id"],
        "rawCode": role["rawCode"],
        "clientCode": role.get("clientId", role["applicationCode"]) if role["kind"] == "CLIENT" else "",
    }
    assignment_id = base64.urlsafe_b64encode(json_bytes(payload)).decode().rstrip("=")
    return {
        "id": assignment_id,
        "roleCode": role["code"],
        "roleName": role["name"],
        "description": role["description"],
        "source": source,
        "sourceLabel": source_label,
        "applicationCode": role["applicationCode"],
        "applicationName": role["applicationName"],
        "assignedAt": utc_iso(),
        "enforcement": role.get("enforcement","EXISTING"),
        "riskLevel": role["riskLevel"],
        "approvalRequired": role["approvalRequired"],
    }


def decode_assignment_id(value):
    try:
        padded = value + "=" * (-len(value) % 4)
        return json.loads(base64.urlsafe_b64decode(padded.encode()).decode())
    except (ValueError, json.JSONDecodeError) as error:
        raise ApiError(400, "Invalid assignment id") from error


def permission_for_role(role):
    return {
        "code": role["roleCode"],
        "name": role["roleName"],
        "description": role["description"],
        "applicationCode": role["applicationCode"],
        "source": role["source"],
        "sourceLabel": role["sourceLabel"],
        "riskLevel": role["riskLevel"],
        "enforcement": role.get("enforcement","EXISTING"),
    }


def build_permission_map(target_type, target_id, target_label, target_subtitle, direct, inherited):
    all_roles = unique_assignments([*direct, *inherited])
    applications = application_catalog()
    application_access = []
    for application in applications:
        app_roles = [
            role for role in all_roles
            if role["applicationCode"] == application["code"]
        ]
        permissions = [permission_for_role(role) for role in app_roles]
        status = ("LIMITED" if application.get("readiness")=="PLANNED" else "ACTIVE") if app_roles else "NO_ACCESS"
        application_access.append({
            **application,
            "status": status,
            "accessLabel": access_label(app_roles) if app_roles else "Erişim yok",
            "permissions": permissions,
            "roles": app_roles,
        })
    risks = [
        {
            "id": f"risk-{role['id']}",
            "title": role["roleName"],
            "description": (
                f"{role['roleCode']} rolü yüksek yetki verir. "
                f"Kaynak: {role['sourceLabel']}"
            ),
            "level": role["riskLevel"],
            "sourceLabel": role["sourceLabel"],
        }
        for role in all_roles
        if role["riskLevel"] in {"HIGH", "CRITICAL"}
    ]
    return {
        "targetType": target_type,
        "targetId": target_id,
        "targetLabel": target_label,
        "targetSubtitle": target_subtitle,
        "directRoles": direct,
        "inheritedRoles": inherited,
        "applications": application_access,
        "effectivePermissions": [permission_for_role(role) for role in all_roles],
        "risks": risks,
        "auditEvents": audit_events(),
    }


def unique_assignments(assignments):
    seen = set()
    result = []
    for assignment in assignments:
        key = (assignment["roleCode"], assignment["source"], assignment["sourceLabel"])
        if key not in seen:
            seen.add(key)
            result.append(assignment)
    return result


def access_label(roles):
    if any(role["riskLevel"] == "CRITICAL" or "ADMIN" in role["roleCode"].upper() for role in roles):
        return "Yönetici erişimi"
    if len(roles) > 1:
        return "Çoklu yetki"
    return roles[0]["roleName"]


def application_catalog():
    _, clients, roles = nextid.catalog()
    codes = set(MODULES) | {"nextid", "nextrole"}
    codes.update(application_for_role(client["clientId"],client["clientId"]) for client in clients)
    codes.update(role["applicationCode"] for role in roles)
    return [
        {"code": code, "name": display_name(code), "icon": icon_for(code),
         "entryPath": MODULES.get(code,{}).get("entryPath","/"+code),
         "readiness": MODULES.get(code,{}).get("readiness","DISCOVERED"),
         "permissionDefinitions": MODULES.get(code,{}).get("permissions",[])}
        for code in sorted(codes, key=lambda value: (value != "nextid", value))
    ]


def group_summaries():
    groups, _, _ = nextid.catalog()
    result = []
    for group in groups:
        members = nextid.admin("GET", f"groups/{group['id']}/members?max=1000") or []
        result.append({
            "id": group["id"],
            "path": group.get("path", f"/{group['name']}"),
            "name": group.get("name", ""),
            "description": group.get("description") or "NextID grubu",
            "memberCount": len(members),
        })
    return result


def user_permission_map(user_id):
    user = nextid.admin("GET", f"users/{user_id}")
    memberships = nextid.admin("GET", f"users/{user_id}/groups?briefRepresentation=false&max=1000") or []
    groups, _, roles = nextid.catalog()
    direct_mapping = nextid.admin("GET", f"users/{user_id}/role-mappings") or {}
    direct = role_assignments(direct_mapping, "DIRECT", "Doğrudan rol", "USER", user_id, roles)
    inherited = []
    membership_paths = {group.get("path", "") for group in memberships}
    expanded_groups = [
        group for group in groups
        if any(path == group.get("path") or path.startswith(f"{group.get('path')}/") for path in membership_paths)
    ]
    for group in expanded_groups:
        mapping = nextid.admin("GET", f"groups/{group['id']}/role-mappings") or {}
        inherited.extend(
            role_assignments(
                mapping,
                "GROUP",
                group.get("path", group.get("name", "")),
                "GROUP",
                group["id"],
                roles,
            )
        )
    summary = user_summary(user, memberships)
    return build_permission_map(
        "USER",
        user_id,
        summary["displayName"],
        f"{summary['username']} · {summary['department']}",
        direct,
        inherited,
    )


def group_permission_map(group_id):
    group = nextid.admin("GET", f"groups/{group_id}")
    members = nextid.admin("GET", f"groups/{group_id}/members?max=1000") or []
    _, _, roles = nextid.catalog()
    mapping = nextid.admin("GET", f"groups/{group_id}/role-mappings") or {}
    direct = role_assignments(
        mapping,
        "GROUP",
        group.get("path", group.get("name", "")),
        "GROUP",
        group_id,
        roles,
    )
    description = group.get("description") or "NextID grubu"
    return build_permission_map(
        "GROUP",
        group_id,
        group.get("path", group.get("name", "")),
        f"{len(members)} üye · {description}",
        direct,
        [],
    )


def role_catalog():
    _, _, roles = nextid.catalog()
    return [
        {key: role[key] for key in (
            "code",
            "name",
            "description",
            "applicationCode",
            "applicationName",
            "riskLevel",
            "approvalRequired",
            "enforcement",
        )}
        for role in roles
    ]


def search_users(query):
    params = {"max": 100}
    if query.strip():
        params["search"] = query.strip()
    users = nextid.admin("GET", f"users?{urlencode(params)}") or []
    return [
        user_summary(
            user,
            nextid.admin("GET", f"users/{user['id']}/groups?max=1000") or [],
        )
        for user in users
        if not user.get("username", "").startswith("service-account-")
    ]


def summary():
    groups, _, roles = nextid.catalog()
    users = search_users("")
    risky_count = 0
    for user in users:
        mapping = nextid.admin("GET", f"users/{user['id']}/role-mappings") or {}
        assignments = role_assignments(mapping, "DIRECT", "Doğrudan rol", "USER", user["id"], roles)
        risky_count += sum(role["riskLevel"] in {"HIGH", "CRITICAL"} for role in assignments)
    for group in groups:
        mapping = nextid.admin("GET", f"groups/{group['id']}/role-mappings") or {}
        assignments = role_assignments(
            mapping, "GROUP", group.get("path", ""), "GROUP", group["id"], roles
        )
        risky_count += sum(role["riskLevel"] in {"HIGH", "CRITICAL"} for role in assignments)
    user_count = nextid.admin("GET", "users/count")
    return {
        "userCount": int(user_count or 0),
        "groupCount": len(groups),
        "roleCount": len(roles),
        "riskyAssignmentCount": risky_count,
        "expiringAssignmentCount": 0,
        "lastSyncAt": utc_iso(),
    }


def audit_events():
    events = nextid.admin("GET", "admin-events?max=50") or []
    result = []
    for event in events:
        resource_type = event.get("resourceType", "")
        if resource_type not in {
            "REALM_ROLE_MAPPING",
            "CLIENT_ROLE_MAPPING",
            "GROUP_MEMBERSHIP",
            "GROUP",
            "USER",
        }:
            continue
        auth = event.get("authDetails") or {}
        representation = event.get("representation") or ""
        result.append({
            "id": event.get("id") or str(event.get("time")),
            "action": f"{event.get('operationType', 'ACTION')}_{resource_type}",
            "actorUsername": auth.get("userId", "nextid"),
            "targetLabel": event.get("resourcePath", resource_type),
            "description": representation[:300] or f"NextID {resource_type} işlemi",
            "createdAt": utc_iso((event.get("time") or 0) / 1000),
            "reason": "NextID yönetim işlemi",
        })
    return result[:20]


def assignment_role(request, actor_username="nextrole"):
    _, clients, roles = nextid.catalog(force=True)
    role = next((item for item in roles if item["code"] == request["roleCode"]), None)
    if not role:
        raise ApiError(404, "NextID role not found")
    if request["applicationCode"] != role["applicationCode"]:raise ApiError(400,"Role belongs to another module")
    representation = {
        "id": role["roleId"],
        "name": role["rawCode"],
        "description": role["description"],
        "composite": False,
        "clientRole": role["kind"] == "CLIENT",
        "containerId": role["containerId"],
    }
    target_path = "users" if request["targetType"] == "USER" else "groups"
    if role["kind"] == "REALM":
        mapping_path = f"{target_path}/{request['targetId']}/role-mappings/realm"
    else:
        client = next(
            (item for item in clients if item["clientId"] == role.get("clientId",role["applicationCode"])),
            None,
        )
        if not client:
            raise ApiError(404, "NextID client not found")
        mapping_path = (
            f"{target_path}/{request['targetId']}/role-mappings/clients/{client['id']}"
        )
    nextid.admin("POST", mapping_path, [representation], expected=(204,))
    source = "DIRECT" if request["targetType"] == "USER" else "GROUP"
    assignment = assignment_model(
        role,
        source,
        request["targetLabel"] if source == "GROUP" else "Doğrudan rol",
        request["targetType"],
        request["targetId"],
        representation,
    )
    event = write_audit(
        "ROLE_ASSIGNED",
        request["targetType"],
        request["targetId"],
        request["targetLabel"],
        f"{role['code']} rolü NextID üzerinde atandı.",
        request["reason"],
        actor_username,
    )
    return {"assignment": assignment, "auditEvent": event}


def revoke_assignment(assignment_id, reason, actor_username="nextrole"):
    payload = decode_assignment_id(assignment_id)
    _, clients, roles = nextid.catalog(force=True)
    role = next(
        (
            item for item in roles
            if item["rawCode"] == payload["rawCode"] and item["kind"] == payload["kind"]
            and (item["kind"]=="REALM" or item.get("clientId",item["applicationCode"])==payload.get("clientCode"))
            and item["roleId"]==payload.get("roleId")
        ),
        None,
    )
    if not role:
        raise ApiError(404, "NextID role not found")
    target_path = "users" if payload["targetType"] == "USER" else "groups"
    representation = {
        "id": role["roleId"],
        "name": role["rawCode"],
        "description": role["description"],
        "composite": False,
        "clientRole": role["kind"] == "CLIENT",
        "containerId": role["containerId"],
    }
    if role["kind"] == "REALM":
        mapping_path = f"{target_path}/{payload['targetId']}/role-mappings/realm"
    else:
        client = next(
            (item for item in clients if item["clientId"] == payload.get("clientCode")),
            None,
        )
        if not client:
            raise ApiError(404, "NextID client not found")
        mapping_path = (
            f"{target_path}/{payload['targetId']}/role-mappings/clients/{client['id']}"
        )
    nextid.admin("DELETE", mapping_path, [representation], expected=(204,))
    event = write_audit(
        "ROLE_REMOVED",
        payload["targetType"],
        payload["targetId"],
        payload["targetId"],
        f"{role['code']} rolü NextID üzerinden kaldırıldı.",
        reason,
        actor_username,
    )
    return {"assignmentId": assignment_id, "auditEvent": event}


def write_audit(
    action,
    target_type,
    target_id,
    target_name,
    message,
    reason,
    actor_username,
):
    event_id = str(uuid.uuid4())
    event = {
        "id": event_id,
        "action": action,
        "actorUsername": actor_username,
        "targetLabel": target_name,
        "description": message,
        "createdAt": utc_iso(),
        "reason": reason,
    }
    metadata = json.dumps({"reason": reason}, ensure_ascii=False)
    payload = {
        "eventTime": event["createdAt"],
        "module": "nextrole",
        "environment": "production",
        "eventType": "AUTHORIZATION",
        "action": action,
        "actorUsername": actor_username,
        "targetType": target_type,
        "targetId": target_id,
        "targetName": target_name,
        "severity": "INFO",
        "status": "SUCCESS",
        "message": message,
        "metadataJson": metadata,
    }
    headers = {}
    if NEXTLOG_API_KEY:
        headers["X-NextLog-Api-Key"] = NEXTLOG_API_KEY
    try:
        stored = request_json(
            "POST", NEXTLOG_URL, headers=headers, body=payload, expected=(201,)
        )
        if stored and stored.get("id") is not None:
            event["id"] = str(stored["id"])
    except ApiError as error:
        print(f"NextLog audit delivery failed: {error.message}", flush=True)
    return event


def require_fields(payload, *fields):
    missing = [field for field in fields if not str(payload.get(field, "")).strip()]
    if missing:
        raise ApiError(400, f"Missing required fields: {', '.join(missing)}")


class Handler(BaseHTTPRequestHandler):
    server_version = "NextRoleCore/1.0"

    def do_GET(self):
        try:
            if self.path == MONITOR_PILOT_DECISION:
                authorization = self.headers.get_all("Authorization", [])
                if len(authorization) != 1 or not authorization[0].startswith("Bearer "):
                    raise ApiError(401, "Bearer token is required")
                token = authorization[0].removeprefix("Bearer ")
                if not token or len(token) > 8192 or any(char.isspace() for char in token):
                    raise ApiError(401, "Invalid NextMonitor identity token")
                return self.send_json(200, nextid.authorize_monitor_pilot(token))
            route = urlparse(self.path)
            if route.path == MONITOR_INSTALLED_DECISION:
                if not MONITOR_INSTALLED_ENABLED:
                    raise ApiError(404, "Endpoint not found")
                if len(route.query) > 192 or route.fragment:
                    raise ApiError(400, "Invalid installed lifecycle request")
                try:
                    query = parse_qs(route.query, keep_blank_values=True, strict_parsing=True, max_num_fields=2)
                except ValueError as error:
                    raise ApiError(400, "Invalid installed lifecycle request") from error
                if set(query) != {"module", "action"} or any(len(values) != 1 for values in query.values()):
                    raise ApiError(400, "Exactly one module and action are required")
                authorization = self.headers.get_all("Authorization", [])
                if len(authorization) != 1 or not authorization[0].startswith("Bearer "):
                    raise ApiError(401, "Bearer token is required")
                token = authorization[0].removeprefix("Bearer ")
                if not token or len(token) > 8192 or any(char.isspace() for char in token):
                    raise ApiError(401, "Invalid installed lifecycle identity token")
                return self.send_json(200, nextid.authorize_monitor_installed(token, query["module"][0], query["action"][0]))
            path, query = self.authorized_request()
            if path == "/health":
                return self.send_json(200, {"status": "ok", "realm": REALM, "issuer": ISSUER})
            if path == "/api/nextrole/summary":
                return self.send_json(200, summary())
            if path == "/api/nextrole/users/search":
                return self.send_json(200, search_users(query.get("query", [""])[0]))
            if path.startswith("/api/nextrole/users/") and path.endswith("/permission-map"):
                user_id = path.removeprefix("/api/nextrole/users/").removesuffix("/permission-map")
                return self.send_json(200, user_permission_map(user_id))
            if path == "/api/nextrole/groups":
                return self.send_json(200, group_summaries())
            if path.startswith("/api/nextrole/groups/") and path.endswith("/permission-map"):
                group_id = path.removeprefix("/api/nextrole/groups/").removesuffix("/permission-map")
                return self.send_json(200, group_permission_map(group_id))
            if path == "/api/nextrole/roles":
                return self.send_json(200, role_catalog())
            if path == "/api/nextrole/applications":
                return self.send_json(200, application_catalog())
            if path == "/api/nextrole/audit-events":
                return self.send_json(200, audit_events())
            raise ApiError(404, "Endpoint not found")
        except ApiError as error:
            self.send_error_json(error)

    def do_POST(self):
        try:
            path, _ = self.authorized_request(write=True)
            if path != "/api/nextrole/assignments":
                raise ApiError(404, "Endpoint not found")
            payload = self.read_json()
            require_fields(
                payload,
                "targetType",
                "targetId",
                "targetLabel",
                "applicationCode",
                "roleCode",
                "reason",
            )
            if payload["targetType"] not in {"USER", "GROUP"}:
                raise ApiError(400, "targetType must be USER or GROUP")
            if payload.get("duration", "PERMANENT") != "PERMANENT":
                raise ApiError(400, "NextID assignments currently support permanent duration only")
            self.send_json(
                201,
                assignment_role(
                    payload,
                    self.claims.get("preferred_username", "nextrole"),
                ),
            )
        except ApiError as error:
            self.send_error_json(error)

    def do_DELETE(self):
        try:
            path, query = self.authorized_request(write=True)
            prefix = "/api/nextrole/assignments/"
            if not path.startswith(prefix):
                raise ApiError(404, "Endpoint not found")
            reason = query.get("reason", [""])[0].strip()
            if not reason:
                raise ApiError(400, "Reason is required")
            self.send_json(
                200,
                revoke_assignment(
                    path.removeprefix(prefix),
                    reason,
                    self.claims.get("preferred_username", "nextrole"),
                ),
            )
        except ApiError as error:
            self.send_error_json(error)

    def authorized_request(self, write=False):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            return parsed.path, parse_qs(parsed.query)
        authorization = self.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            raise ApiError(401, "Bearer token is required")
        claims = nextid.validate_user_token(authorization.removeprefix("Bearer ").strip())
        roles = set((claims.get("realm_access") or {}).get("roles") or [])
        groups = set(claims.get("groups") or [])
        if not roles.intersection(READ_ROLES) and not groups.intersection(READ_GROUPS):
            raise ApiError(403, "NextRole read permission is required")
        if write:
            operation="nextrole.assignment.revoke" if self.command=="DELETE" else "nextrole.assignment.assign"
            if not roles.intersection(WRITE_ROLES | {operation}) and not groups.intersection(WRITE_GROUPS):
                raise ApiError(403, "NextID access manager role is required")
        self.claims = claims
        return parsed.path, parse_qs(parsed.query)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        try:
            return json.loads(self.rfile.read(length).decode())
        except json.JSONDecodeError as error:
            raise ApiError(400, "Invalid JSON request") from error

    def send_json(self, status, payload):
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, error):
        self.send_json(error.status, {
            "title": error.message,
            "status": error.status,
            "detail": error.details,
        })

    def log_message(self, message, *args):
        print(f"{self.address_string()} - {message % args}", flush=True)


if __name__ == "__main__":
    print(
        f"NextRole Core listening on {HOST}:{PORT}; "
        f"realm={REALM}; issuer={ISSUER}",
        flush=True,
    )
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
