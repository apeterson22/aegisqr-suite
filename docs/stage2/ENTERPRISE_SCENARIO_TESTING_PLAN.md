# Enterprise Scenario Testing Plan: Stage 2

## Goal

Create real-world end-to-end tests that prove the unified package can be installed, licensed, used by enterprise IT, integrated into retail workflows, and safely validated under tamper/failure conditions.

## Test style

All end-to-end tests must be black-box and call actual installed binaries:

```text
aegisqr
aicx
```

Do not use internal mocks for end-to-end tests.

## Preserve existing 10 scenarios

Preserve:

```text
customer retail QR scan
associate retail QR scan
AICX retail knowledge pack
AICX wrapped by AegisQR
QR packet export/import
tamper detection
offline store knowledge pack
auto-execute denied by default
standard QR scanner compatibility
AICX sidecar discovery
```

## Add Stage 2 scenarios

### Scenario 11: Suite package install

Validate both CLIs install and run.

### Scenario 12: License trial/community mode

Validate unlicensed/trial mode works, is friendly, and does not block core commands.

### Scenario 13: Commercial license install

Validate signed `.aqlic` install, organization display, tier, seats, expiration, and signature verification.

### Scenario 14: License failure cases

Tampered, expired, unknown signer, unsupported schema, invalid seat count.

### Scenario 15: End-to-end retail demo from package

Create AICX pack, inspect sidecar, wrap with AegisQR, generate retail URL, verify URL.

### Scenario 16: Client app subprocess integration

Run Python, Node, Java examples that call the CLIs.

### Scenario 17: Offline enterprise demo

Verify no network required, local trust store works, local AICX pack resolves context.

### Scenario 18: Release artifact verification

Validate checksums, SBOM, VERSION.json, and install verification.

### Scenario 19: Key rotation / license key rotation

Validate current, previous, revoked, and unknown keys.

### Scenario 20: Large-file package workflow

Use 100MB fixture, pack, wrap, optionally export/import, unpack, compare hash, and verify bounded memory.

## Reports

Every run should produce:

```text
reports/scenario_report_TIMESTAMP.txt
reports/scenario_report_TIMESTAMP.json
reports/command_log_TIMESTAMP.txt
reports/failures_TIMESTAMP.txt
```

## Definition of done

```text
all original 10 scenarios pass
all Stage 2 packaging/licensing scenarios pass
package install is tested
license install/status/failure is tested
client subprocess examples are tested
offline demo is tested
release artifact verification is tested
reports are produced
failures are clear and actionable
```
