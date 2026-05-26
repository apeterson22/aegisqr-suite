# Versioning and Release Plan

## Goal

Clearly separate the current featured baseline from the next productized release.

## Version strategy

Suggested:

```text
AegisQR current featured baseline: 0.1.0-featured
AICX current featured baseline: 0.1.0-featured
AegisQR Suite stage 2: 0.2.0-beta.1
```

## Product stages

### v0.1 featured baseline

Technical proof, enterprise demo foundation, current CLI behavior, scenario harness baseline.

### v0.2 beta productization

Third distribution repo, combined release package, license file support, installation scripts, client examples, packaging scenario tests.

### v1.0 enterprise-ready

Stable APIs, signed releases, SBOM, commercial license docs, support process, enterprise deployment guide, full scenario reports.

## Release channels

```text
dev
alpha
beta
featured
stable
enterprise
```

## Release notes template

```markdown
# Release vX.Y.Z

## Summary
## Included versions
## Highlights
## Security notes
## Breaking changes
## Install
## Verify
## Known limitations
## Scenario test report
## Checksums
```

## Definition of done

```text
current featured baseline tagged in both repos
suite repo version starts at 0.2.0-beta.1 or equivalent
VERSION.json exists in suite package
release notes include exact tool versions
scenario report attached or linked
known limitations documented
```
