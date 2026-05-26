# Handoff and Token Exhaustion Plan

## Goal

Ensure Antigravity, Copilot Coding Agent, Codex CLI, and local models can pick up work without losing context.

## Primary rule

Before token exhaustion, every agent must stop and write:

```text
AGENT_HANDOFF.md
AGENT_HANDOFF.diff
TEST_RESULTS.md
NEXT_STEPS.md
```

## Handoff template

```markdown
# Agent Handoff

## Repo
## Branch
## Issue
## Current goal
## Completed work
## Files changed
## Commands run
## Test results
## Current blocker
## Next exact step
## Do not modify
## Definition of done
## Recommended next agent
```

## Tool routing

Use Antigravity for orchestration and cross-repo work. Use Copilot Coding Agent for issue-sized GitHub PR work. Use Codex CLI for local terminal debugging and scenario failures. Use local Ollama models for summarization and context compression.

## Safe handoff workflow

```bash
git status
git diff > AGENT_HANDOFF.diff
cargo test --workspace > TEST_RESULTS.md 2>&1 || true
# write AGENT_HANDOFF.md
git checkout -b agent-handoff/<task-name>
git add AGENT_HANDOFF.md AGENT_HANDOFF.diff TEST_RESULTS.md
git commit -m "handoff: preserve progress for <task-name>"
git push -u origin agent-handoff/<task-name>
```
