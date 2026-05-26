# Root Launch Prompt for Antigravity Stage 2

```text
We are starting Stage 2 productization for AegisQR + AICX.

Project root layout:
- AegisQR/ contains the AegisQR secure capsule and signed QR CLI.
- aicx/ contains the AICX adaptive archive/compression CLI.
- enterprise-scenarios/ contains cross-repo black-box scenario tests.
- docs/stage2/ contains the Stage 2 plan files.

Read these first:
1. docs/stage2/STAGE_2_PRODUCTIZATION_PLAN.md
2. docs/stage2/PACKAGING_AND_DISTRIBUTION_PLAN.md
3. docs/stage2/LICENSING_AND_SEAT_TRACKING_PLAN.md
4. docs/stage2/ENTERPRISE_SCENARIO_TESTING_PLAN.md
5. docs/stage2/AGENT_FLEET_PROMPTS_STAGE_2.md
6. docs/stage2/GITHUB_ISSUES_STAGE_2.md

Mission:
Create the next-stage productization layer by creating a third distribution repository named aegisqr-suite, packaging both tools together, adding installation scripts, creating a lightweight offline license and seat tracking model, adding Stage 2 scenario tests, and preparing the project for enterprise demos and early adoption.

Rules:
- Treat current AegisQR and AICX as the featured baseline.
- Do not merge the AegisQR and AICX codebases.
- Use a third repo for distribution and productization.
- Keep the product CLI-first.
- Do not require a separate AegisQR phone app for standard retail QR flows.
- Use HTTPS universal links for customer-facing retail QR.
- Keep AegisQR-native scanning only for encrypted capsules and advanced offline QR transport.
- Add licensing without heavy DRM or online activation in Stage 2.
- Keep small-business adoption low-friction.
- Security must remain fail-closed.
- Auto-execute must remain disabled by default.
- Stop and write AGENT_HANDOFF.md before context/token exhaustion.

First tasks:
1. Verify current baseline status.
2. Create issues from GITHUB_ISSUES_STAGE_2.md.
3. Create or prepare the aegisqr-suite repo.
4. Add the stage2 docs to the suite repo.
5. Implement packaging skeleton and install scripts.
6. Implement licensing MVP.
7. Extend scenario tests for Stage 2.
```
