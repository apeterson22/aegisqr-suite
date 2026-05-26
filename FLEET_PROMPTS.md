# Antigravity Fleet Prompts

## Recommended use

Use these prompts when launching multiple Antigravity agents from the root project directory.

Do not assign multiple agents to edit the same files at the same time. Each agent should work on a separate branch, issue, or worktree when possible.

---

# Fleet Prompt: Three-Agent Project Build

You are coordinating a three-lane enterprise build across AegisQR, AICX, and cross-repo enterprise scenario testing.

Use the project files at the root as persistent context:

- `ANTIGRAVITY_MASTER_CONTEXT.md`
- `GOAL_AEGISQR.md`
- `GOAL_AICX.md`
- `GOAL_ENTERPRISE_INTEGRATION.md`
- `TOOL_ORCHESTRATION.md`
- `ISSUE_WORKFLOW.md`
- `TESTING_GOALS.md`

## Agent assignments

### Agent 1: AegisQR Agent

Read `GOAL_AEGISQR.md`.

Focus only on the `AegisQR/` folder unless a task explicitly requires the enterprise scenario harness.

Deliver:

- AICX sidecar ingestion flags.
- Strict mode fail-closed behavior.
- Signed retail HTTPS universal link generation and verification.
- Trust-store key lookup.
- QR packet export/import functionality.
- Auto-execute denial by default.
- Unit and integration tests.

### Agent 2: AICX Agent

Read `GOAL_AICX.md`.

Focus only on the `aicx/` folder unless a task explicitly requires the enterprise scenario harness.

Deliver:

- Retail knowledge pack profile.
- Sidecar generation.
- SKU/UPC index metadata.
- ScoutAI context metadata.
- Archive inspection without extraction.
- Safe selective extraction.
- Path traversal prevention.
- AegisQR handoff metadata.
- Unit and integration tests.

### Agent 3: Enterprise Integration Agent

Read `GOAL_ENTERPRISE_INTEGRATION.md`.

Focus on `enterprise-scenarios/` and black-box validation using real compiled binaries.

Deliver:

- `run_all.sh`
- `scenario_tests.py`
- fixtures
- reports
- all required scenarios
- CI-friendly execution

## Coordinator rules

The lead coordinator must:

1. Keep AegisQR and AICX decoupled.
2. Use CLI/file contracts, not internal crate dependencies.
3. Prevent branch/file conflicts.
4. Require tests before marking a task complete.
5. Run cross-repo scenario tests before final acceptance.
6. Summarize changes in `AGENT_OUTPUT.md` after each task.

---

# Single-Agent Prompt: AegisQR

Use `ANTIGRAVITY_MASTER_CONTEXT.md` and `GOAL_AEGISQR.md` as your reference context.

Work only in `AegisQR/` unless instructed otherwise.

Implement the next missing AegisQR requirement safely and incrementally. Before editing, inspect the current code and create a short task plan. After editing, run relevant tests and write a concise handoff summary.

Do not change AICX internals.

Do not introduce behavior where QR scan, decrypt, unpack, or stage executes code by default.

---

# Single-Agent Prompt: AICX

Use `ANTIGRAVITY_MASTER_CONTEXT.md` and `GOAL_AICX.md` as your reference context.

Work only in `aicx/` unless instructed otherwise.

Implement the next missing AICX requirement safely and incrementally. Before editing, inspect the current code and create a short task plan. After editing, run relevant tests and write a concise handoff summary.

Do not add a dependency on AegisQR internals.

Expose integration through archive files, sidecars, digests, and CLI contracts.

---

# Single-Agent Prompt: Enterprise Integration

Use `ANTIGRAVITY_MASTER_CONTEXT.md`, `GOAL_ENTERPRISE_INTEGRATION.md`, and `TESTING_GOALS.md` as your reference context.

Work primarily in `enterprise-scenarios/`.

Create black-box tests using Python/pytest and Bash that call the real compiled binaries:

- `../aicx/target/release/aicx`
- `../AegisQR/target/release/aegisqr`

Do not mock the CLIs for end-to-end tests.

The finish line is `enterprise-scenarios/run_all.sh` passing 100%.
