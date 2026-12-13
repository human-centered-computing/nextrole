import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from module_role_seed import ROOT, roles_for, seed_plan

class ModuleRoleSeedTests(unittest.TestCase):
    def test_all_modules_validate(self):
        index = json.loads((ROOT / "index.json").read_text())
        declared = set(index["modules"].values())
        self.assertEqual(declared, {str(p.relative_to(ROOT)) for p in ROOT.glob("*/roles.json")})
        for module in index["modules"]:
            with self.subTest(module=module):
                self.assertTrue(roles_for(module))

    def test_nextai_creates_implemented_missing_roles_only(self):
        plan = seed_plan("nextai", ["nextai.view"])
        self.assertEqual([r["name"] for r in plan["create"]], ["nextai.create"])
        self.assertFalse(seed_plan("nextai", ["nextai.view", "nextai.create"])["create"])
        self.assertEqual(set(plan), {"module", "target", "create"})

    def test_unknown_and_noncanonical_ids_are_rejected(self):
        for code in ("nextunknown", "../nextai", "NextAI"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                seed_plan(code)

    def test_rejects_cross_module_metadata(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "NextAI").mkdir()
            (root / "index.json").write_text(json.dumps({
                "language":"en", "schemaVersion":1, "modules":{"nextai":"NextAI/roles.json"}}))
            (root / "NextAI/roles.json").write_text(json.dumps({
                "language":"en", "schemaVersion":1, "module":"nextai",
                "roles":[{"code":"nextrole.view","name":"View","description":"View",
                          "riskLevel":"LOW","enforcement":"IMPLEMENTED"}]}))
            with self.assertRaises(ValueError):
                seed_plan("nextai", root=root)
