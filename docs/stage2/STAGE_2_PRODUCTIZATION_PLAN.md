# Stage 2 Productization Plan: AegisQR + AICX Unified Enterprise Package

## Mission

Turn the current AegisQR and AICX implementations into a unified, installable, enterprise-ready product package while keeping the tools modular, CLI-first, and easy for smaller businesses to adopt.

The current implementation is the **featured baseline**. Stage 2 is the next product version focused on distribution, installation, licensing, seat tracking, enterprise client integration, real-world demos, and release automation.

## Product positioning

```text
AegisQR Suite:
Secure signed QR, offline capsule transport, and adaptive enterprise knowledge-pack packaging.
```

AegisQR remains the secure transport and signed QR system. AICX remains the adaptive compression/archive and knowledge-pack system. The unified package should install both tools together and expose a clean enterprise workflow.

## Current version versus next version

### Current featured baseline

Treat the current version as the first featured technical baseline:

```text
AegisQR:
  secure capsule CLI
  signed retail URL profile
  AICX sidecar ingestion
  strict fail-closed behavior
  QR export/import
  trust-store verification
  auto-execute denied by default

AICX:
  archive/pack/unpack CLI
  retail knowledge pack profile
  sidecar metadata
  SKU/UPC metadata support
  handoff metadata for AegisQR
  tamper/path-traversal safeguards
```

### Stage 2 next version

Stage 2 becomes the first productized distribution release:

```text
AegisQR Suite v0.2 or v1.0-beta
```

Stage 2 adds:

```text
third distribution repository
unified installers
GitHub release artifacts
license key and seat tracking
license status CLI
commercial licensing docs
client integration examples
enterprise demo scenarios
release signing/checksums/SBOM
packaged offline demo data
```

## Recommended third repository

Create a third repo:

```text
apeterson22/aegisqr-suite
```

Alternative names: `aegisqr-enterprise`, `aegisqr-distribution`, `aegisqr-aicx-suite`.

Recommended: `aegisqr-suite`.

## Repository responsibilities

### AegisQR repo

Owns capsule format, retail signed payloads, QR packet export/import, trust-store verification, AICX sidecar ingestion contract, and security policy.

### aicx repo

Owns archive format, adaptive compression, sidecar generation, retail knowledge pack profile, SKU/UPC indexes, ScoutAI/product context sidecars, and AegisQR handoff metadata.

### aegisqr-suite repo

Owns combined release bundles, installation scripts, platform packages, license templates, license tracking starter system, enterprise demo fixtures, client examples, scenario runner, release notes, SBOM/checksums/signatures.

## Stage 2 deliverables

1. Distribution repository.
2. Unified Linux and Windows packages.
3. Preserved separate CLIs: `aegisqr` and `aicx`.
4. Optional future wrapper: `aqsuite`.
5. Offline signed license file support.
6. Seat count metadata and local seat report.
7. Client integration examples.
8. Stage 2 enterprise scenario tests.
9. Release automation.
10. Versioning and featured-baseline tags.

## Client integration principle

Enterprise clients should not need a separate AegisQR phone app for standard retail shelf QR usage. Customer-facing QR codes should be HTTPS universal links that open the client's app or web fallback. AegisQR-native tooling is required only for encrypted capsules, multi-packet QR transfers, and secure offline restore.

## Minimum commands to add or standardize

### AegisQR

```bash
aegisqr --version
aegisqr license status --json
aegisqr license install ./license.aqlic
aegisqr pack-retail --sku 123 --store 0452 --out-url
aegisqr verify-retail "https://..." --json
aegisqr pack payload.aicx --aicx-sidecar payload.sidecar.json --aicx-strict --out payload.aqr
```

### AICX

```bash
aicx --version
aicx license status --json
aicx license install ./license.aqlic
aicx pack ./retail_catalog --profile retail-knowledge-pack --out store0452.aicx
aicx inspect store0452.aicx --json
aicx verify store0452.aicx --json
```

## Non-negotiable security rules

```text
No QR scan executes code.
No decrypt executes code.
No unpack executes code.
Auto-execute remains disabled by default.
Retail QR payloads must not include secrets.
Enterprise strict mode fails closed.
Unknown signing keys fail in enterprise mode.
Expired labels fail trusted verification.
License checks must not weaken security.
License checks must not require leaking customer data.
License verification public key is hardcoded with support for /etc/aegisqr/trusted_keys.d/ rotations.
Key CLI query interfaces mandate stable --json schemas.
Expired licenses trigger stderr warnings during grace days, and weekly silly reminder text + donation requests after expiration.
Expired licenses must never block core utility or package restoring functions.
```

## Stage 2 phases

### Phase 0: Freeze and tag featured baseline

Verify tests pass, write release notes, tag current baselines, save scenario reports, and document known limitations.

Suggested tags:

```text
aegisqr-v0.1-featured
aicx-v0.1-featured
```

### Phase 1: Create distribution repository

Create `aegisqr-suite` with README, docs, scripts, packaging, licenses, examples, enterprise-scenarios, and workflows.

### Phase 2: Build artifact pull/bundle pipeline

Pull release artifacts, verify checksums, bundle both CLIs, include docs/examples/licenses, generate checksums and SBOM.

### Phase 3: Install scripts

Create `install.sh`, `uninstall.sh`, `install.ps1`, and `verify-install.sh`.

### Phase 4: Licensing MVP

Create license schema, generator script, license install/status commands, seat-count fields, organization fields, and low-friction reminders.

### Phase 5: Enterprise scenario tests v2

Extend harness to test install, licenses, retail demo, offline pack, tamper rejection, and client subprocess examples.

### Phase 6: Release automation

Add GitHub Actions for package build, checksums, SBOM, and release assets.

### Phase 7: Client integration docs

Add Python, Node.js, Java, and optional .NET examples.

## Definition of done

```text
Third distribution repo exists.
Release bundle installs both aegisqr and aicx.
Both tools run from PATH after install.
License install/status commands work.
License file tracks organization and seat count.
Free/trial mode works without blocking basic usage.
Enterprise/commercial mode displays licensed organization.
Release artifacts include checksums and basic SBOM.
End-to-end packaging scenarios pass.
Docs explain how enterprise clients call the tools.
Current baseline is tagged and documented as featured.
Next-stage product version is documented and releasable.
```
