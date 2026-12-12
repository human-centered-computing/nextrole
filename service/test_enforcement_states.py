import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from module_catalog import load_catalog

class EnforcementStateTest(unittest.TestCase):
    def load(self, state, scope="nextethics.view"):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps({"schemaVersion": 1, "modules": [
                {"code": "nextethics", "permissions": [
                    {"code": scope, "riskLevel": "LOW", "enforcement": state}
                ]}
            ]}))
            with patch.dict(os.environ, {"NEXTROLE_AUTHORIZATION_CATALOG": str(path)}):
                return load_catalog()

    def test_harran_ui_only_metadata_is_retained_not_promoted(self):
        modules, roles = self.load("UI_ONLY")
        self.assertEqual(set(modules), {"nextethics"})
        self.assertEqual(roles["nextethics.view"]["enforcement"], "UI_ONLY")
        self.assertNotEqual(roles["nextethics.view"]["enforcement"], "IMPLEMENTED")

    def test_unknown_enforcement_is_still_rejected(self):
        with self.assertRaisesRegex(ValueError, "Invalid enforcement state"):
            self.load("UNKNOWN")

    def test_ui_only_does_not_relax_scope_validation(self):
        with self.assertRaisesRegex(ValueError, "Invalid permission scope"):
            self.load("UI_ONLY", "nextrole.assignment.assign")

if __name__ == "__main__":
    unittest.main()
