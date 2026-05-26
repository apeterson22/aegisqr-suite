# AegisQR + AICX Stage 2 Productization Export

This export contains the next-stage planning files for turning the current AegisQR and AICX implementations into a unified enterprise-ready product package.

## Intended root layout

Place these files at the shared project root:

```text
project-root/
  AegisQR/
  aicx/
  enterprise-scenarios/
  docs/stage2/
    README.md
    STAGE_2_PRODUCTIZATION_PLAN.md
    AGENT_FLEET_PROMPTS_STAGE_2.md
    PACKAGING_AND_DISTRIBUTION_PLAN.md
    LICENSING_AND_SEAT_TRACKING_PLAN.md
    ENTERPRISE_SCENARIO_TESTING_PLAN.md
    VERSIONING_AND_RELEASE_PLAN.md
    CLIENT_INTEGRATION_GUIDE.md
    GITHUB_ISSUES_STAGE_2.md
    ROOT_LAUNCH_PROMPT_STAGE_2.md
    HANDOFF_AND_TOKEN_EXHAUSTION_PLAN.md
```

Recommended placement:

```bash
mkdir -p docs/stage2
unzip aegisqr_aicx_stage2_productization_export.zip -d docs/stage2
```

## Stage purpose

The current implementation is treated as the **featured baseline**. Stage 2 focuses on creating a third distribution repository, packaging AegisQR and AICX together, adding lightweight licensing and seat tracking, and expanding real-world enterprise scenario testing.

## Recommended repository model

```text
AegisQR/          Core secure capsule + signed QR + transport CLI.
aicx/             Adaptive archive/compression + sidecar + knowledge-pack CLI.
aegisqr-suite/    Third distribution/package repo.
```

## How agents should use these files

- `ROOT_LAUNCH_PROMPT_STAGE_2.md` is the first prompt to give Antigravity.
- `AGENT_FLEET_PROMPTS_STAGE_2.md` breaks work into AegisQR, AICX, Distribution, Licensing, and QA lanes.
- `STAGE_2_PRODUCTIZATION_PLAN.md` is the master implementation plan.
- `ENTERPRISE_SCENARIO_TESTING_PLAN.md` defines real-world tests.
- `PACKAGING_AND_DISTRIBUTION_PLAN.md` defines the third repo and release bundle.
- `LICENSING_AND_SEAT_TRACKING_PLAN.md` defines the simplest useful licensing system.
- `CLIENT_INTEGRATION_GUIDE.md` defines how enterprise clients should call the tools.
