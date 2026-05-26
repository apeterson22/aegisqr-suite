# Stage 2 Agent Fleet Prompts

## Fleet mission

Create the next-stage productization layer for AegisQR and AICX by building a third distribution repository, unified release package, licensing MVP, seat tracking MVP, installation scripts, client examples, and Stage 2 enterprise scenario tests.

## Lead coordinator prompt

```text
You are the Stage 2 lead coordinator for AegisQR + AICX productization.

Read all docs/stage2 files. Coordinate work across AegisQR, aicx, and the new aegisqr-suite repository.

Rules:
- Keep AegisQR and AICX independent.
- Create the third suite repo for packaging, docs, licensing, and demos.
- Prefer CLI-first distribution.
- Do not build an online activation server in Stage 2.
- Use GitHub releases for initial distribution.
- Keep security fail-closed.
- Keep adoption friction low.
- Stop and write AGENT_HANDOFF.md before losing context.
```

## Agent lanes

### Distribution repository agent

Create `aegisqr-suite` structure and README.

### Packaging agent

Create release bundles and install scripts.

### Licensing agent

Create `.aqlic` schema, sample licenses, generator, status/install/show commands, and customer registry.

### Scenario QA agent

Extend the harness with Stage 2 scenarios 11-20.

### Client integration/docs agent

Write client integration guide and Python/Node/Java examples.

### Release automation agent

Create GitHub Actions release workflow, checksums, SBOM, and release notes.

## Fleet operating model

```text
One issue per task.
One branch per issue.
No concurrent edits to the same file unless coordinated.
Use AGENT_HANDOFF.md for continuation.
Run tests before handoff.
Do not weaken security to pass tests.
```
