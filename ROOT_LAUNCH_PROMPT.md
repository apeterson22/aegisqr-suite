# Root Launch Prompt for Antigravity

Paste this into Antigravity after launching it at the project root.

```text
You are operating in the root workspace for the AICX + AegisQR enterprise project.

Read these files first and use them as persistent context:

1. ANTIGRAVITY_MASTER_CONTEXT.md
2. TOOL_ORCHESTRATION.md
3. ISSUE_WORKFLOW.md
4. TESTING_GOALS.md

The workspace contains:

- AegisQR/ for secure capsules, signed retail QR links, QR packet transport, AgentIndex, and AICX sidecar ingestion.
- aicx/ for deterministic adaptive archives, retail knowledge packs, sidecars, SKU indexes, AegisAI context, and safe extraction.
- enterprise-scenarios/ for black-box scenario tests using the real compiled binaries from both repos.

When assigning or executing work, choose exactly one goal area unless the task explicitly requires cross-repo integration:

- GOAL_AEGISQR.md
- GOAL_AICX.md
- GOAL_ENTERPRISE_INTEGRATION.md

Use Antigravity as the main orchestrator. Codex CLI, Copilot CLI, and Ollama are supporting tools only. Do not allow multiple agents to edit the same files or branch at the same time.

For each task:

1. Read the relevant goal file.
2. Inspect current code before changing it.
3. Create a short implementation plan.
4. Make minimal focused changes.
5. Run required tests.
6. Write a handoff using AGENT_HANDOFF_TEMPLATE.md.
7. Do not mark done until tests pass or failures are clearly documented.

Security defaults are non-negotiable:

- No QR scan executes code.
- No decrypt executes code.
- No unpack/stage executes code.
- Auto-execute is disabled by default.
- Strict mode fails closed.
- Retail QR payloads are signed HTTPS universal links.
- Customer-facing QR codes must work with standard QR scanners.
```
