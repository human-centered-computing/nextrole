# NextRole

[English](README.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

> The implementation and local Compose project currently remain in the Framework; standalone source transfer and validation are separate work. This repository does not claim a working deployment.
>
> [Source specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextRole/README.md) · [Planning and analysis](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)

> **Localization standard:** English is the canonical, default and fallback language; German, Turkish and Arabic are required selectable translations. Existing additional languages may be retained. See [HCC policy](https://github.com/human-centered-computing/.github/blob/main/POLICIES.md#10-multilingual-and-universal-design).

## Repository and module dependencies

- **Independent product repository:** [NextRole](https://github.com/human-centered-computing/nextrole)
- [Framework repository catalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/README.md)

**Related modules and repositories (design references; not proof of runtime integration):**

- [NextID](https://github.com/human-centered-computing/nextid) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextID/README.md)
- [NextApproval](https://github.com/human-centered-computing/nextapproval) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextApproval/README.md)
- [NextAudit](https://github.com/human-centered-computing/nextaudit) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextAudit/README.md)
- [NextPerson](https://github.com/human-centered-computing/next-person) · [Framework specification](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextPerson/README.md)

## Purpose

NextRole is the NextLife application workspace for role definitions, role assignment, and role-based access control.

## Design and acceptance criteria (proposed)

Define role scope, assignment approval, least privilege, revocation and separation of duties. Role grants must be auditable.

## Architecture

Application-specific configuration, interfaces, and integrations belong here. Shared open-source Core components should remain independently versioned and be referenced through the central [Core catalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/Core/README.md), rather than copied into this module.

## Existing work and local implementation

The [personal NextLife app workspace](https://github.com/muratdelen/NextLife/tree/main/apps/NextRole) remains a historical reference. Review dependencies, licenses, privacy and secrets before further migration.

This workspace now includes an independent Compose project. The interface is built from `../NextLife/frontend` with a module-specific runtime configuration supplied by private NextConfig. Each deployment has its own network and lifecycle. NextID is reached by URL rather than a cross-module Compose dependency.

NextRole service code was migrated from the user-owned NextLife working copy to `service/`.

Harran configuration is maintained only in [NextConfig](https://github.com/human-centered-computing/nextconfig/tree/main/harran.edu.tr). Use its `scripts/module.sh` launcher. See [migration provenance](https://github.com/human-centered-computing/nextlife-framework/blob/main/migration-provenance.json). Local SSO/API checks were reported successful on 30 November 2026; no production cutover is claimed. The implementation and local Compose project currently remain in the Framework; standalone source transfer and validation are separate work. This repository does not claim a working deployment.
