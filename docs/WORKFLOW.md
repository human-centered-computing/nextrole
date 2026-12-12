# NextRole · Scoped grant and operation check

[English](WORKFLOW.md) · [Türkçe](WORKFLOW.tr.md) · [Module page](../README.md)

The permission catalog describes available or planned permissions. A catalog entry, a request, and an effective grant are different records; a planned permission does not activate a service.

![Workflow stages and stop condition](../assets/workflow.en.svg)

## Algorithm

1. **Identify the requested operation.** Record subject, resource, action, institution, expiry and who can decide. Do not transfer authorization between unrelated modules.
2. **Review against the role policy.** Use least privilege and separation of author, reviewer and approver where required. Check required decisions and contradictions.
3. **Record only the authorized grant.** Use the approved assignment and authorized NextID mapping. Missing, expired or revoked grants do not count.
4. **Check at the target service.** Validate the current identity and institution, resource scope, exact action and effective grant. The runtime decision outranks a menu indicator.
5. **Review expiry and revocation.** Remove or stop honoring revoked and expired grants according to policy; keep an auditable, minimized reason and outcome.

## Stop conditions

If assignment authority, scope, effective grant or live enforcement is unclear, deny or mark unresolved. Documentation review is not authority to grant a role.

## Proposed acceptance checks

- A catalog entry with no effective role must not permit an operation.
- An authorized role in one institution must not permit the same operation in another.
- A revoked or expired synthetic grant is denied at the target service.

This documentation change is not evidence of a new runtime test or deployment.

## Sources and scope

- Reviewed `main` commit: `266160ed9d023da14a18fd3e20bd199b8220b586`.
- [NextID](https://github.com/human-centered-computing/nextid)
- [NextRole planning](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)
