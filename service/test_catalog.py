import base64
import importlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock,patch

fixture=tempfile.TemporaryDirectory()
path=Path(fixture.name)/'catalog.json'
modules=[]
for code,name in [('nextorg','NextOrg'),('nextrole','NextRole'),('nextlife','NextLife'),('nextledger','NextLedger'),('nexthuman','NextHuman'),('nexthumancenteredtransformationarchitect','NextHumanCenteredTransformationArchitect')]:
 modules.append({'code':code,'name':name,'entryPath':'/'+code,'readiness':'PLANNED' if code=='nextledger' else 'LOCAL_PILOT','permissions':[{'code':code+'.view','name':'View '+name,'riskLevel':'LOW','enforcement':'IMPLEMENTED'},{'code':code+'.delete','name':'Delete '+name,'riskLevel':'HIGH','enforcement':'PLANNED'}]})
path.write_text(json.dumps({'schemaVersion':1,'modules':modules}))
os.environ.update(NEXTROLE_AUTHORIZATION_CATALOG=str(path),NEXTROLE_NEXTID_REALM='synthetic',NEXTROLE_ISSUER_URI='https://identity.example.invalid/realms/synthetic')
import server
from module_catalog import load_catalog

class CatalogTests(unittest.TestCase):
 def test_grouping_preserves_boundaries_and_longest_module_id(self):
  for role,expected in [('nextorg.view','nextorg'),('NEXTORG_ADMIN','nextorg'),('nextledger.verify','nextledger'),('nexthumancenteredtransformationarchitect.view','nexthumancenteredtransformationarchitect'),('NEXTSUPPORT_ADMIN','nextsupport')]:
   self.assertEqual(server.application_for_role(role),expected)
  self.assertEqual(server.application_for_role('viewer','nextorg-web'),'nextorg')
  self.assertEqual(server.application_for_role('nextorgother.view'),'nextid')
 def test_raw_client_identity_survives_canonical_grouping(self):
  role=server.nextid._role_model({'id':'role-a','name':'viewer'},'CLIENT','nextorg-web','Legacy web client')
  self.assertEqual(role['applicationCode'],'nextorg');self.assertEqual(role['clientId'],'nextorg-web');self.assertEqual(role['code'],'nextorg-web:viewer')
  assigned=server.assignment_model(role,'DIRECT','test','USER','synthetic-user',{'id':'role-a'})
  payload=server.decode_assignment_id(assigned['id']);self.assertEqual(payload['clientCode'],'nextorg-web')
 def test_all_declared_modules_appear_without_oidc_web_clients(self):
  with patch.object(server.nextid,'catalog',return_value=([],[],[])),patch.object(server.nextid,'admin') as admin:
   applications=server.application_catalog();self.assertEqual({m['code'] for m in applications},set(server.MODULES)|{"nextid","nextrole"});admin.assert_not_called()
 def test_global_portal_role_does_not_imply_other_module_access(self):
  role={'id':'assignment','roleCode':'NEXTLIFE_ADMIN','roleName':'Portal admin','description':'synthetic','source':'DIRECT','sourceLabel':'test','applicationCode':'nextlife','riskLevel':'LOW'}
  with patch.object(server.nextid,'catalog',return_value=([],[],[])),patch.object(server,'audit_events',return_value=[]):
   result=server.build_permission_map('USER','synthetic','Synthetic','',[role],[])
  org=next(m for m in result['applications'] if m['code']=='nextorg');self.assertEqual(org['status'],'NO_ACCESS');self.assertEqual(org['permissions'],[])
 def test_planned_module_is_not_reported_as_active_service(self):
  role={'id':'assignment','roleCode':'nextledger.view','roleName':'View','description':'synthetic','source':'DIRECT','sourceLabel':'test','applicationCode':'nextledger','riskLevel':'LOW'}
  with patch.object(server.nextid,'catalog',return_value=([],[],[])),patch.object(server,'audit_events',return_value=[]):
   result=server.build_permission_map('USER','synthetic','Synthetic','',[role],[])
  self.assertEqual(next(m for m in result['applications'] if m['code']=='nextledger')['status'],'LIMITED')
 def test_delete_and_global_scope_are_not_low_risk(self):
  self.assertEqual(server.risk_level('nextorg.delete'),'HIGH');self.assertEqual(server.risk_level('nextorg.global'),'CRITICAL')
 def test_catalog_rejects_cross_module_permission_and_duplicate(self):
  for role in ['nextrole.delete','nextorg.view']:
   data={'schemaVersion':1,'modules':[{'code':'nextorg','permissions':[{'code':'nextorg.view','riskLevel':'LOW','enforcement':'IMPLEMENTED'},{'code':role,'riskLevel':'HIGH','enforcement':'PLANNED'}]}]}
   bad=Path(fixture.name)/'bad.json';bad.write_text(json.dumps(data))
   with patch.dict(os.environ,{'NEXTROLE_AUTHORIZATION_CATALOG':str(bad)}):
    with self.assertRaises(ValueError):load_catalog()
 def test_assign_rejects_a_role_selected_under_another_module(self):
  role=server.nextid._role_model({'id':'realm-role','name':'nextorg.view'},'REALM','nextid','NextID')
  with patch.object(server.nextid,'catalog',return_value=([],[],[role])),patch.object(server.nextid,'admin') as admin:
   with self.assertRaises(server.ApiError) as error:server.assignment_role({'applicationCode':'nextrole','roleCode':'nextorg.view'})
   self.assertEqual(error.exception.status,400);admin.assert_not_called()
 def test_client_role_revoke_uses_matching_client_and_role_id(self):
  a=server.nextid._role_model({'id':'role-a','name':'viewer'},'CLIENT','nextorg-web','A');b=server.nextid._role_model({'id':'role-b','name':'viewer'},'CLIENT','nextrole-web','B')
  assignment=server.assignment_model(b,'DIRECT','test','USER','synthetic-user',{'id':'role-b'})
  clients=[{'id':'client-a','clientId':'nextorg-web'},{'id':'client-b','clientId':'nextrole-web'}]
  with patch.object(server.nextid,'catalog',return_value=([],clients,[a,b])),patch.object(server.nextid,'admin') as admin,patch.object(server,'write_audit',return_value={}):
   server.revoke_assignment(assignment['id'],'synthetic regression')
  args=admin.call_args;self.assertEqual(args.args[1],'users/synthetic-user/role-mappings/clients/client-b');self.assertEqual(args.args[2][0]['id'],'role-b')
 def test_public_role_catalog_preserves_planned_enforcement_state(self):
  role=server.nextid._role_model({'id':'planned','name':'nextledger.delete'},'REALM','nextid','NextID')
  with patch.object(server.nextid,'catalog',return_value=([],[],[role])):
   self.assertEqual(server.role_catalog()[0]['enforcement'],'PLANNED')
 def test_ui_only_is_preserved_and_unknown_enforcement_is_rejected(self):
  data={'schemaVersion':1,'modules':[{'code':'nextethics','permissions':[{'code':'nextethics.view','riskLevel':'LOW','enforcement':'UI_ONLY'}]}]}
  target=Path(fixture.name)/'ui-only.json'
  target.write_text(json.dumps(data))
  with patch.dict(os.environ,{'NEXTROLE_AUTHORIZATION_CATALOG':str(target)}):
   _,permissions=load_catalog()
   self.assertEqual(permissions['nextethics.view']['enforcement'],'UI_ONLY')
   data['modules'][0]['permissions'][0]['enforcement']='UNKNOWN'
   target.write_text(json.dumps(data))
   with self.assertRaisesRegex(ValueError,'Invalid enforcement state'):load_catalog()
 def test_assign_and_revoke_permissions_are_separate(self):
  handler=object.__new__(server.Handler);handler.path='/api/nextrole/assignments';handler.headers={'Authorization':'Bearer synthetic'}
  for allowed in ['assign','revoke']:
   claims={'realm_access':{'roles':['nextrole.view','nextrole.assignment.'+allowed]}}
   with patch.object(server.nextid,'validate_user_token',return_value=claims):
    handler.command='POST' if allowed=='assign' else 'DELETE';server.Handler.authorized_request(handler,write=True)
    handler.command='DELETE' if allowed=='assign' else 'POST'
    with self.assertRaises(server.ApiError) as error:server.Handler.authorized_request(handler,write=True)
    self.assertEqual(error.exception.status,403)
if __name__=='__main__':unittest.main()
