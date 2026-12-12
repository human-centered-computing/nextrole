import http.client
import json
import os
from threading import Thread
from time import time
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("NEXTROLE_NEXTID_REALM", "fixture")
os.environ.setdefault("NEXTROLE_ISSUER_URI", "https://login.example.test/realms/fixture")
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
import server

class InstalledDecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537,key_size=2048)

    def token(self, **updates):
        now = int(time())
        claims = {"sub":"fixture", "iss":server.ISSUER, "aud":"nextmonitor-installed-api", "iat":now,
                  "exp":now+60, "typ":"Bearer", "azp":"nextlife-web", "realm_access":{"roles":[
                      "nextmonitor.lifecycle.manage", "nextmonitor.lifecycle.nextshield.stop"]}}
        claims.update(updates)
        return jwt.encode(claims,self.key,algorithm="RS256")

    def test_http_opt_in_signature_and_exact_scope(self):
        with patch.object(server.JWKS_CLIENT,'get_signing_key_from_jwt',return_value=Mock(key=self.key.public_key())):
            http = server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
            worker = Thread(target=http.serve_forever,daemon=True)
            worker.start()
            try:
                def get(query, token=None, *, enabled=True):
                    with patch.object(server,'MONITOR_INSTALLED_ENABLED',enabled):
                        conn = http_module_connection(http.server_port)
                        try:
                            headers = {'Authorization':'Bearer '+(token or self.token())}
                            conn.request("GET",server.MONITOR_INSTALLED_DECISION+"?"+query,headers=headers)
                            res = conn.getresponse()
                            return res.status,json.loads(res.read())
                        finally:
                            conn.close()
                valid="module=nextshield&action=stop"
                self.assertEqual(get(valid, enabled=False)[0],404)
                self.assertEqual(get(valid),(200,{"permitted":True,"permission":"nextmonitor.lifecycle.manage","module":"nextshield","action":"stop"}))
                for query in ("module=nextvoice&action=stop","module=nextshield&action=start","module=nextshield&action=status"):
                    self.assertEqual(get(query)[0],403)
                for query in ("module=nextnotify&action=stop","module=nextvote&action=stop","module=nextunknown&action=stop",
                              "module=nextshield&action=kill","module=nextshield&module=nextvoice&action=stop"):
                    self.assertEqual(get(query)[0],400)
                for role in ("NEXTID_SUPERADMIN","nextmonitor.lifecycle.test","nextmonitor.lifecycle.manage"):
                    self.assertEqual(get(valid,self.token(realm_access={"roles":[role]}))[0],403)
                for claim in ({"aud":"nextmonitor-api"},{"sub":""},{"azp":"other"},{"typ":"ID"},{"exp":1}):
                    self.assertEqual(get(valid,self.token(**claim))[0],401)
                forged = jwt.encode(jwt.decode(self.token(),options={"verify_signature":False}),
                                    rsa.generate_private_key(public_exponent=65537,key_size=2048),algorithm="RS256")
                self.assertEqual(get(valid,forged)[0],401)
            finally:
                http.shutdown()
                worker.join()
                http.server_close()

def http_module_connection(port):
    return http.client.HTTPConnection("127.0.0.1",port,timeout=3)
