import os
import unittest
os.environ.setdefault("NEXTROLE_NEXTID_REALM", "nextlife")
os.environ.setdefault("NEXTROLE_ISSUER_URI", "http://nextlife.localhost/id/realms/nextlife")
from server import LOCAL_DIRECTORY_ISSUER, local_admin_directory_read


class LocalAdminDirectoryTest(unittest.TestCase):
    subject = "abf11284-1f69-4920-afd0-1d532ccf1631"

    def permitted(self, claim_changes=None, **options):
        claims = {"iss": LOCAL_DIRECTORY_ISSUER, "sub": self.subject,
                  "azp": "nextlife-web", "typ": "Bearer",
                  "realm_access": {"roles": ["nextlife.admin"]}}
        opts = {"method": "GET", "write": False, "issuer": LOCAL_DIRECTORY_ISSUER,
                "subject": self.subject}
        return local_admin_directory_read(claims | (claim_changes or {}), **(opts | options))

    def test_only_the_configured_admin(self):
        self.assertTrue(self.permitted())
        for changes in ({"sub": "someone-else"}, {"azp": "another-client"},
                        {"iss": "https://example.invalid"}, {"typ": "ID"},
                        {"realm_access": {"roles": ["nextai.manage"]}}):
            self.assertFalse(self.permitted(changes))

    def test_no_production_or_default_grant(self):
        self.assertFalse(self.permitted(issuer="https://example.invalid"))
        self.assertFalse(self.permitted(subject=""))
        self.assertFalse(self.permitted(subject="superadmin"))

    def test_no_write_grant(self):
        self.assertFalse(self.permitted(method="POST", write=True))
        self.assertFalse(self.permitted(method="DELETE", write=True))
        self.assertFalse(self.permitted(write=True))
