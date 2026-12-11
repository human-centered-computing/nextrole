# NextMonitor local test permission

`GET /api/nextrole/nextmonitor/pilot/decision` is a read-only authorization
decision. It never modifies an assignment. It accepts a signed, unexpired
NextID bearer token issued for `nextmonitor-api` and requested by
`nextlife-web`. It allows only explicit `nextmonitor.lifecycle.test`.
The read scope, portal admin, role-assignment permissions and generic admin
groups do not imply permission. A deployment must explicitly provision the
audience and assign the pilot role to a human-approved test identity. This
change does not perform provisioning or activate real module controls.
