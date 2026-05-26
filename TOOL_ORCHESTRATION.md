# Tool Orchestration: Antigravity, Codex CLI, Copilot CLI, and Ollama

## Recommended hierarchy

Use Antigravity as the primary orchestration layer.

```text
Antigravity = coordinator / planner / fleet manager / verifier
Codex CLI   = implementation helper / patch generator / refactor helper
Copilot CLI = GitHub issue, PR, review, and CI helper
Ollama      = local/private reasoning, summarization, and offline task decomposition
```

## Do not recursively nest uncontrolled agents

Avoid this pattern:

```text
Antigravity launches Copilot agent
Copilot launches Codex agent
Codex launches Antigravity agent
all edit the same branch
```

This can cause:

- conflicting edits
- duplicate work
- branch corruption
- context drift
- unclear accountability
- hard-to-debug failures

## Safe patterns

### Model A: Antigravity edits, others advise

Antigravity owns the workspace and applies changes.

Codex CLI and Copilot CLI are used for:

- patch suggestions
- test ideas
- CI failure explanations
- PR descriptions
- code review suggestions

### Model B: GitHub issue/PR isolation

Copilot agent works on a GitHub issue in its own branch/PR.

Antigravity reviews the PR locally, runs tests, and produces a merge recommendation.

### Model C: Multi-worktree fleet

Each agent receives:

- separate issue
- separate branch
- separate worktree
- separate handoff file

The coordinator reconciles changes after tests pass.

## Example Antigravity root prompt

```text
Use ANTIGRAVITY_MASTER_CONTEXT.md as project context.
Use TOOL_ORCHESTRATION.md for tool boundaries.
Use GOAL_AEGISQR.md, GOAL_AICX.md, or GOAL_ENTERPRISE_INTEGRATION.md depending on the assigned task.
Use Codex CLI only for targeted code/test generation.
Use Copilot CLI only for GitHub issue/PR/CI assistance or second-opinion suggestions.
Use Ollama for local summarization and planning when useful.
Do not let multiple agents edit the same files at the same time.
```

## Example command patterns

### Ask Copilot CLI for review-style help

```bash
gh copilot suggest "Review the planned Rust API for AegisQR SignedRetailPayload verification. Focus on security, canonical signing, and trust-store lookup."
```

### Ask Codex CLI for a targeted implementation idea

```bash
codex "Inspect AegisQR crates and propose a minimal patch for --aicx-sidecar and --aicx-strict without modifying unrelated behavior."
```

### Ask Ollama for local summarization

```bash
ollama run llama3.1 "Summarize TESTING_GOALS.md into a short checklist for today's implementation task."
```

Actual command syntax may vary by local installation. Always run `--help` for each CLI before automating.

## Tool handoff rules

Every agent/tool handoff should include:

- task objective
- repo/folder scope
- files touched
- commands run
- tests passed/failed
- risks/remaining issues
- next recommended action

Use `AGENT_HANDOFF_TEMPLATE.md` for this.
