# AegisQR + AICX Stage 2 Productization Export

This export contains the next-stage planning files for turning the current AegisQR and AICX implementations into a unified enterprise-ready product package.

## Intended Root Layout

Place these files at the shared project root:

```text
project-root/
  AegisQR/
  aicx/
  enterprise-scenarios/
  docs/
    stage2/
      AGENT_FLEET_PROMPTS_STAGE_2.md
      CLIENT_INTEGRATION_GUIDE.md
      ENTERPRISE_SCENARIO_TESTING_PLAN.md
      EXPORT_MANIFEST.json
      GITHUB_ISSUES_STAGE_2.md
      HANDOFF_AND_TOKEN_EXHAUSTION_PLAN.md
      LICENSING_AND_SEAT_TRACKING_PLAN.md
      PACKAGING_AND_DISTRIBUTION_PLAN.md
      README.md
      ROOT_LAUNCH_PROMPT_STAGE_2.md
      STAGE_2_PRODUCTIZATION_PLAN.md
      VERSIONING_AND_RELEASE_PLAN.md
```

Recommended placement:

```bash
mkdir -p docs/stage2
unzip aegisqr_aicx_stage2_productization_export.zip -d docs/stage2
```

## Stage Purpose

The current implementation is treated as the **featured baseline**. Stage 2 focuses on creating a third distribution repository, packaging AegisQR and AICX together, adding lightweight licensing and seat tracking, and expanding real-world enterprise scenario testing.

## Recommended Repository Model

```text
AegisQR/          Core secure capsule + signed QR + transport CLI.
aicx/             Adaptive archive/compression + sidecar + knowledge-pack CLI.
aegisqr-suite/    Third distribution/package repo.
```

## Documentation Files Index

All documentation files in this directory are listed alphabetically below with their respective purposes:

- **[AGENT_FLEET_PROMPTS_STAGE_2.md](AGENT_FLEET_PROMPTS_STAGE_2.md)**: Defines specific instructions and prompt templates for specialized subagents (Distribution, Packaging, Licensing, QA, Docs).
- **[CLIENT_INTEGRATION_GUIDE.md](CLIENT_INTEGRATION_GUIDE.md)**: Outlines integration options for enterprise clients, including CLI subprocess execution and retail deep-linking setups.
- **[ENTERPRISE_SCENARIO_TESTING_PLAN.md](ENTERPRISE_SCENARIO_TESTING_PLAN.md)**: Outlines the 17 integration testing scenarios to prove installation, offline resolution, licensing, and tamper resistance.
- **[EXPORT_MANIFEST.json](EXPORT_MANIFEST.json)**: Serialized JSON manifest containing file records and metadata for the stage 2 plan files.
- **[GITHUB_ISSUES_STAGE_2.md](GITHUB_ISSUES_STAGE_2.md)**: Trackable GitHub issue descriptions mapped to the Epic milestones of Stage 2.
- **[HANDOFF_AND_TOKEN_EXHAUSTION_PLAN.md](HANDOFF_AND_TOKEN_EXHAUSTION_PLAN.md)**: Specifies safety procedures, state templates, and handoff protocols when transitioning between coding agents.
- **[LICENSING_AND_SEAT_TRACKING_PLAN.md](LICENSING_AND_SEAT_TRACKING_PLAN.md)**: Details the offline cryptographic `.aqlic` license model, client registries, and trial grace period mechanisms.
- **[PACKAGING_AND_DISTRIBUTION_PLAN.md](PACKAGING_AND_DISTRIBUTION_PLAN.md)**: Details the layout, release pipelines, and binaries collection plan for the new `aegisqr-suite` package.
- **[README.md](README.md)**: This file. Provides the entry point, directory layout structure, and alphabetical guide.
- **[ROOT_LAUNCH_PROMPT_STAGE_2.md](ROOT_LAUNCH_PROMPT_STAGE_2.md)**: The initial master coordination prompt used to bootstrap Stage 2 execution.
- **[STAGE_2_PRODUCTIZATION_PLAN.md](STAGE_2_PRODUCTIZATION_PLAN.md)**: The primary implementation roadmap containing mission definitions, command standards, and core security guidelines.
- **[VERSIONING_AND_RELEASE_PLAN.md](VERSIONING_AND_RELEASE_PLAN.md)**: Defines the semantic versioning strategy, pre-release checklists, and build tag configurations.

