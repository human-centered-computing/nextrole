# Installed NextMonitor decision endpoint

Off by default. Set `NEXTROLE_ENABLE_INSTALLED_MONITOR=true` only in a
reviewed isolated environment. No users, Keycloak roles, audience mappers,
gateways, or portal flags are provisioned by this change.

GET
`/api/nextrole/nextmonitor/installed/decision?module=<id>&action=<status|start|stop>`
requires a valid NextID RS256 bearer for the configured issuer, with exact
audience `nextmonitor-installed-api` and authorized party `nextlife-web`.
In addition to `nextmonitor.lifecycle.manage`, the caller must hold
`nextmonitor.lifecycle.<module>.<action>` (e.g.
`nextmonitor.lifecycle.nextshield.stop`). Neither the synthetic pilot
permission nor a general superadmin role is sufficient. Protected and
unknown modules have no action scopes in this endpoint.

Allow responses echo the exact module and action. The broker separately
validates installation identity and human confirmation and asks for the
decision again before apply. This endpoint itself does not access Docker.
Roles reflected in already-issued tokens follow their configured lifetime;
for immediate revocation, the issuer must invalidate active sessions
and deployments must use an online revocation mechanism.
