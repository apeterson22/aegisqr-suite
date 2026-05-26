# AICX + AegisQR Antigravity Project Export

This folder is intended to be copied into the root project directory that contains:

```text
<project-root>/
  AegisQR/
  aicx/
  enterprise-scenarios/
  README.md
  ANTIGRAVITY_MASTER_CONTEXT.md
  GOAL_AEGISQR.md
  GOAL_AICX.md
  GOAL_ENTERPRISE_INTEGRATION.md
  FLEET_PROMPTS.md
  TOOL_ORCHESTRATION.md
  ISSUE_WORKFLOW.md
  TESTING_GOALS.md
  AGENT_HANDOFF_TEMPLATE.md
```

## Recommended use

Use these files as persistent reference context for Google Antigravity, Codex CLI, Copilot CLI, and local Ollama-backed coding agents.

Do **not** paste every file into every prompt. Instead:

1. Start Antigravity at the root folder.
2. Give Antigravity the master context file.
3. Assign goals from the three goal files.
4. Use the fleet prompt only when coordinating multiple agents.
5. Use the testing goal as the finish line for implementation.
6. Use the issue workflow file when turning GitHub issues into isolated tasks.

## Recommended prompt style

```text
Use ANTIGRAVITY_MASTER_CONTEXT.md as the project context.
Use GOAL_AEGISQR.md for AegisQR work.
Use GOAL_AICX.md for AICX work.
Use GOAL_ENTERPRISE_INTEGRATION.md for cross-repo enterprise work.
Follow TOOL_ORCHESTRATION.md for Codex CLI, Copilot CLI, and Ollama usage.
Do not edit both AegisQR and aicx in the same task unless assigned an enterprise integration goal.
Run the required tests before marking the task complete.
```

## Goals vs planning vs references

Use all three, but for different purposes:

- **Goals**: best for Antigravity agents and fleets. Goals define the desired outcome and success criteria.
- **Plans**: best for step-by-step implementation. Plans should be created per issue, feature, or PR.
- **Reference files**: best for reducing context-window usage. Agents should read the relevant file instead of relying on a long pasted prompt.

Recommended pattern:

```text
Persistent reference: ANTIGRAVITY_MASTER_CONTEXT.md
Agent goal: one of the GOAL_*.md files
Task plan: generated per GitHub issue or work item
Verification: TESTING_GOALS.md and enterprise-scenarios/run_all.sh
```

## Client Demonstration & Live Runbook

An interactive, self-documenting executable runbook is available in the root folder to showcase the core capabilities of **AegisQR** and **AICX**:

```bash
# Make the runbook executable
chmod +x demo_runbook.sh

# Run the interactive demo
./demo_runbook.sh
```

It walks the presenter step-by-step through 5 live stages:
1. **Cryptographic Retail QR Deep-Linking & Universal Fallbacks** (Dynamic parameters & offline cryptographic validation)
2. **Active Associate Gating & Key Rotation** (Fail-closed access gating & simulated associate SSO)
3. **AICX Retail Knowledge Packaging** (Compiling store catalog datasets into optimized `.aicx` archives)
4. **Secure Capsule Encryption & Sidecar Autodiscovery** (AegisQR sibling integration & automated risk profiling)
5. **Low-Bandwidth Air-Gapped Transport** (Splitting secure `.aqr` capsules into scannable QR packets and reassembling them with perfect bit-for-bit fidelity)
