"""Build a module-specific, create-only role plan. Never grants or writes roles."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "Modules"
CODE = re.compile(r"next[a-z0-9]+")
ROLE_SUFFIX = re.compile(r"[a-z0-9_-]+(?:\.[a-z0-9_-]+)*")
STATES = {"IMPLEMENTED", "PLANNED", "UI_ONLY"}
RISKS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}

def _json(path):
    if path.stat().st_size > 1_048_576:
        raise ValueError("Catalog file too large")
    return json.loads(path.read_text(encoding="utf-8"))

def roles_for(module, root=ROOT):
    if not CODE.fullmatch(module):
        raise ValueError("Invalid module code")
    index = _json(root / "index.json")
    if index.get("schemaVersion") != 1 or index.get("language") != "en":
        raise ValueError("Unsupported module role catalog")
    relative = index["modules"].get(module)
    if not isinstance(relative, str) or not re.fullmatch(r"Next[A-Za-z0-9]+/roles\.json", relative):
        raise ValueError("No declared role catalog for this module")
    path = (root / relative).resolve(strict=True)
    if path.parent.parent != root.resolve():
        raise ValueError("Role definition outside catalog")
    data = _json(path)
    if (data.get("schemaVersion") != 1 or data.get("language") != "en"
            or data.get("module") != module or not isinstance(data.get("roles"), list)):
        raise ValueError("Invalid module role definition")
    seen = set()
    for role in data["roles"]:
        code = role["code"]
        prefix = module + "."
        if (not code.startswith(prefix) or code in seen
                or not ROLE_SUFFIX.fullmatch(code[len(prefix):])):
            raise ValueError("Invalid or duplicate module role")
        if (role["enforcement"] not in STATES or role["riskLevel"] not in RISKS
                or not role["name"].strip() or not role["description"].strip()):
            raise ValueError("Invalid role metadata")
        seen.add(code)
    return data["roles"]

def seed_plan(module, existing_roles=(), root=ROOT):
    existing = set(existing_roles)
    return {"module": module, "target": "NextID",
            "create": [{"name": r["code"], "description": r["description"]}
                       for r in roles_for(module, root)
                       if r["enforcement"] == "IMPLEMENTED" and r["code"] not in existing]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module")
    parser.add_argument("--existing-role", action="append", default=[])
    args = parser.parse_args()
    try:
        print(json.dumps(seed_plan(args.module, args.existing_role), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Invalid role plan: {type(error).__name__}\n")

if __name__ == "__main__":
    main()
