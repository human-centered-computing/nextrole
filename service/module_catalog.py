"""Validated, non-secret institution module/permission metadata; never grants roles."""
import json
import os
from pathlib import Path

# Catalog labels are metadata; authorization still comes from NextID claims.
ENFORCEMENT_STATES = frozenset({'IMPLEMENTED', 'PLANNED', 'UI_ONLY'})

def load_catalog():
    filename=os.getenv('NEXTROLE_AUTHORIZATION_CATALOG','')
    if not filename:return {},{}
    path=Path(filename)
    if path.stat().st_size>1_048_576:raise ValueError('Authorization catalog too large')
    data=json.loads(path.read_text());modules={};permissions={}
    if data.get('schemaVersion')!=1:raise ValueError('Unsupported authorization catalog')
    for module in data['modules']:
        code=module['code']
        if not code.startswith('next') or not code.isalnum() or code!=code.lower() or code in modules:raise ValueError('Invalid module code')
        modules[code]=module
        for permission in module['permissions']:
            role=permission['code']
            if not role.startswith(code+'.') or role in permissions:raise ValueError('Invalid permission scope')
            if permission['riskLevel'] not in {'LOW','MEDIUM','HIGH','CRITICAL'}:raise ValueError('Invalid risk')
            if permission['enforcement'] not in ENFORCEMENT_STATES:raise ValueError('Invalid enforcement state')
            permissions[role]=permission
    return modules,permissions
