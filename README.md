[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextRole

**NextLife module.**

![NextRole: Defines scoped permissions](assets/module-cover.webp)

## Role in NextLife

Defines who may do what and within which scope.

### Scope and safeguards

Grants are limited to named resources and actions and may expire or be revoked. Separate the author, reviewer and approver where required.

## Related modules

- [NextApproval](https://github.com/human-centered-computing/nextapproval/blob/main/README.md) · Records an authorized human decision for the reviewed project revision.
- [NextAI](https://github.com/human-centered-computing/nextai/blob/main/README.md) · Shared infrastructure for models and tools; it checks authorization and required approval before actions.
- [NextLog](https://github.com/human-centered-computing/nextlog/blob/main/README.md) · Records authorized operational and security events. A log does not prove human benefit.
- [NextEthics](https://github.com/human-centered-computing/nextethics/blob/main/README.md) · Documents ethical rules and safeguards set by authorized people.

## Existing documentation

> Product source and Docker packaging now live in this repository. Harran deployment configuration is loaded from NextConfig; Framework owns the specification. Local domain validation is recorded in the deployment runbook.
>
> [Source specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextRole/README.md) · [Planning and analysis](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)

> **Localization standard:** English is the canonical, default and fallback language; German, Turkish and Arabic are required selectable translations. Existing additional languages may be retained. See [HCC policy](https://github.com/human-centered-computing/.github/blob/main/POLICIES.md#10-multilingual-and-universal-design).

## Place in NextLife

![NextRole: Defines scoped permissions. Permission scope for checks.](assets/module-relationships.en.svg)

## Repository and module dependencies

- **Independent product repository:** [NextRole](https://github.com/human-centered-computing/nextrole)
- [Framework repository catalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/README.md)

**Related modules and repositories (design references; not proof of runtime integration):**

- [NextID](https://github.com/human-centered-computing/nextid) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextID/README.md)
- [NextApproval](https://github.com/human-centered-computing/nextapproval) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextApproval/README.md)
- [NextAudit](https://github.com/human-centered-computing/nextaudit) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextAudit/README.md)
- [NextPerson](https://github.com/human-centered-computing/next-person) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextPerson/README.md)

## Purpose

NextRole is the NextLife application workspace for role definitions, role assignment, and role-based access control.

## Design and acceptance criteria (proposed)

Define role scope, assignment approval, least privilege, revocation and separation of duties. Role grants must be auditable.

## Architecture

Application-specific configuration, interfaces, and integrations belong here. Shared open-source Core components should remain independently versioned and be referenced through the central [Core catalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/Core/README.md), rather than copied into this module.

## Existing work and local implementation

The [personal NextLife app workspace](https://github.com/muratdelen/NextLife/tree/main/apps/NextRole) remains a historical reference. Review dependencies, licenses, privacy and secrets before further migration.

This workspace now includes an independent Compose project. The interface is built from the shared NextLife product source with a module-specific runtime configuration supplied by private NextConfig. Each deployment has its own network and lifecycle. NextID is reached by URL rather than a cross-module Compose dependency.

NextRole service code was migrated from the user-owned NextLife working copy to `service/`.

Harran configuration is maintained only in [NextConfig](https://github.com/human-centered-computing/nextconfig/tree/main/harran.edu.tr). Use its `scripts/module.sh` launcher. See [migration provenance](https://github.com/human-centered-computing/nextlife-framework/blob/main/migration-provenance.json). Local SSO/API checks were reported successful on 30 November 2026; no production cutover is claimed. Product source and Docker packaging now live in this repository. Harran deployment configuration is loaded from NextConfig; Framework owns the specification. Local domain validation is recorded in the deployment runbook.

## Build and Docker run

```bash
docker build -t hcc/nextrole:local .
# Institution configuration and one-command startup:
cd ../nextconfig/harran.edu.tr/NextRole
./run.sh up -d --build
# After preparation, the equivalent Docker command is:
docker compose --env-file .runtime/deployment.env -f docker-compose.yml up -d --build
```

Source is fetched from the independent HCC repositories at revisions pinned by private NextConfig. Run the institution launcher rather than supplying demo passwords. TLS keys and credentials are runtime-only; human records stay in private databases. See `README.tr.md` for Turkish commands.

## Complete source-to-institution deployment

Clone the HCC `nextconfig` repository beside this product, then use its institution launcher. It fetches pinned product sources from HCC and builds images without any dependency on the previous NETXLIFE directory.

```bash
cd ../nextconfig/harran.edu.tr/NextRole
./run.sh up -d --build
```

The canonical local URLs are `https://nextlife.harran.edu.tr` and `https://nextid.harran.edu.tr`. Initial local hostname and certificate installation requires the operating-system administrator step documented in NextConfig. Existing databases are preserved; changing a realm image does not overwrite an existing realm automatically.

## Institution-wide module and permission catalog

The institution authorization catalog now lists all 36 Framework products plus nine related workspaces. NextConfig owns the non-secret catalog, mounted read-only with `NEXTROLE_AUTHORIZATION_CATALOG`. It declares 229 permissions: five standard operations per module plus explicit NextOrg scope/routing and NextRole assignment/revocation contracts. Existing NextID roles remain visible and assignable. Declared planned permissions do not implement an operation or activate a service. No roles are automatically granted. Runtime scopes and each product remain authoritative.

Client/web aliases are grouped under canonical module IDs while retaining raw client and role IDs for assignments/revocations. Portal roles no longer imply all-module access in the permission map. Role-to-module mismatches are rejected; assignment and revocation permissions are separate. Permanent-delete and cross-institution scope permissions are classified as high/critical risk. Approval workflow and timed grants are not implemented by this catalog.

Use the institution command `bash harran.edu.tr/NextRole/run.sh up -d --build` from NextConfig. NextID institution initialization registers missing role definitions without changing existing user/group mappings. Verify service regressions with `cd service && python -m unittest -v test_catalog` in the supported dependency environment. Local validation: 11 service tests plus the shared 41-test frontend suite. Review before main merge or broader release.

## How a role request is handled

```mermaid
flowchart TD
    A["Receive a NextRole request"] --> H{"Health check?"}
    H -->|Yes| OK["Report service health"]
    H -->|No| B["Validate the NextID identity"]
    B --> C{"Has read permission?"}
    C -->|No| X["Reject the request"]
    C -->|Yes| D{"Read or change?"}
    D -->|Read| E["Return the requested roles or assignments"]
    D -->|Change| F{"Has the required write permission?"}
    F -->|No| X
    F -->|Yes| G["Validate and apply the assignment change"]
```

[Server](service/server.py) · [Catalog and authorization tests](service/test_catalog.py)

This diagram describes the implementation in this repository. It is not a deployment or browser acceptance claim.

### Module role manifests

`Modules/<ModuleName>/roles.json` is the English-only catalog of module
role definitions. The initial manifests capture the role codes and enforcement
states declared in the NextConfig authorization catalog; they contain no identity,
institution configuration, credentials or role assignments. The revision is
recorded in `Modules/index.json`. A catalog entry does not prove that a deployed
module enforces it.

NextSetup and the NextMonitor installation backend should use the same
version-pinned catalog and planner. For example, to inspect the create-only
plan for NextAI, after excluding an existing role:

```sh
python3 service/module_role_seed.py nextai --existing-role nextai.view
```

Only missing roles marked `IMPLEMENTED` appear in the plan. Unknown modules
fail closed; planned and UI-only entries stay in the catalog. The plan does not
contact NextID, change existing role records or grant any permission. A trusted
installer must apply the plan with its authorized NextID service identity,
separately from user or group role assignment.
