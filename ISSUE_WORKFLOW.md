# GitHub Issue Workflow for Antigravity Agents

## Purpose

Use GitHub issues as the source of truth for agentic implementation. Each issue should map to one focused task that can be planned, implemented, tested, reviewed, and closed.

## Issue-to-task process

1. Read the issue.
2. Identify which goal area applies:
   - AegisQR
   - AICX
   - Enterprise Integration
3. Read the corresponding `GOAL_*.md` file.
4. Create a short implementation plan.
5. Work on a dedicated branch.
6. Make minimal focused changes.
7. Run local tests.
8. Update or add scenario tests.
9. Write an agent handoff summary.
10. Open or update a PR.

## Branch naming

```text
feature/aegisqr-<issue-number>-short-name
feature/aicx-<issue-number>-short-name
feature/enterprise-<issue-number>-short-name
fix/aegisqr-<issue-number>-short-name
fix/aicx-<issue-number>-short-name
```

## Labels

Recommended labels:

- `aegisqr`
- `aicx`
- `enterprise-integration`
- `security`
- `testing`
- `retail`
- `qr`
- `compression`
- `sidecar`
- `agent-index`
- `strict-mode`
- `good-first-agent-task`

## Definition of ready

An issue is ready for an agent when it has:

- clear outcome
- repo/folder scope
- acceptance criteria
- related goal file
- test expectation
- security expectation, if applicable

## Definition of done

An issue is done when:

- implementation is complete
- tests pass
- related scenario is updated or added
- docs updated if behavior changed
- no unrelated changes included
- handoff summary written
- PR created or branch ready for review

## Required checks

For Rust repos:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace
```

For enterprise scenarios:

```bash
cd enterprise-scenarios
./run_all.sh
```

## PR description template

```markdown
## Summary

## Related issue

## Goal area

- [ ] AegisQR
- [ ] AICX
- [ ] Enterprise Integration

## Changes

## Tests run

## Security considerations

## Risks / follow-up
```
