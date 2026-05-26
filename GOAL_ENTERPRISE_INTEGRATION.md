# Goal Area 3: Enterprise Integration

## Primary goal

Prove that AICX and AegisQR work together as separate enterprise tools through real command-line contracts, signed retail QR flows, offline store knowledge packs, QR packet transport, and fail-closed security behavior.

## Scope

Enterprise integration owns:

- Cross-repo black-box test harness.
- Real binary orchestration.
- Retail customer QR flow.
- Retail associate QR flow.
- AICX-to-AegisQR wrapping.
- QR packet export/import.
- Tamper detection across both tools.
- Offline store knowledge pack validation.
- Auto-execute denial verification.
- Standard QR scanner compatibility.
- Large-file streaming scenario.
- Signer/key rotation scenario.

## Directory layout

```text
enterprise-scenarios/
  README.md
  run_all.sh
  scenario_tests.py
  fixtures/
    retail_catalog/
    store_0452/
    scoutai_prompts/
    planograms/
  tmp/
  reports/
```

## Binary contract

The harness must call real compiled binaries:

```text
../aicx/target/release/aicx
../AegisQR/target/release/aegisqr
```

No internal mocks are allowed for end-to-end scenarios.

## Required scenarios

### Scenario 1: Customer Retail QR Scan

Validate:

- QR text is HTTPS.
- Generic QR decoding succeeds.
- `p=` payload exists.
- Signature verifies.
- SKU/store/campaign are correct.
- Expiration is enforced.
- Fallback URL exists.

### Scenario 2: Associate Retail QR Scan

Validate:

- Role is associate.
- Signature verifies.
- Associate route is generated.
- App-side associate authentication is still required.
- Customer mode cannot access associate-only fields.

### Scenario 3: AICX Retail Knowledge Pack

Validate:

- `.aicx` archive is created.
- Sidecar is created.
- SKU index exists.
- ScoutAI context exists.
- Sidecar is inspectable without extraction.
- Archive verifies.

### Scenario 4: AICX Wrapped by AegisQR

Validate:

- `--aicx-sidecar` populates AgentIndex.
- `.aqr` capsule is created.
- Capsule verifies.
- Unpacked `.aicx` hash matches original.

### Scenario 5: QR Packet Export/Import

Validate:

- AegisQR exports QR packet files.
- Import reconstructs capsule.
- Capsule hash matches original.
- Unpack succeeds.
- Payload hash matches original.

### Scenario 6: Tamper Detection

Tamper with:

- retail URL payload
- AegisQR capsule byte
- QR packet file
- AICX archive byte

Validate:

- Verification fails.
- Decryption fails if applicable.
- No plaintext is written.
- Clear error is logged.

### Scenario 7: Offline Store Knowledge Pack

Validate:

- No network is required.
- Signed retail link validates with local trust store.
- SKU resolves into local AICX knowledge pack.
- ScoutAI/product context is found offline.

### Scenario 8: Auto-Execute Denied by Default

Validate:

- Capsule requests auto-execute.
- Default policy denies execution.
- No file runs.
- Denial reason is logged.

### Scenario 9: Standard QR Scanner Compatibility

Validate:

- Retail QR decodes with generic QR tooling.
- Decoded text is a URL.
- URL can be opened by browser simulation.
- AegisQR app is not required.

### Scenario 10: AICX Sidecar Discovery

Validate:

- Explicit `--aicx-sidecar` works.
- `--aicx` autodiscovers sidecar.
- Missing sidecar falls back with warning in non-strict mode.
- `--aicx-strict` fails closed.

### Scenario 11: Retail Key Rotation / Unknown Key

Validate:

- Current trusted key passes.
- Previous trusted key passes only if policy allows it.
- Revoked key fails.
- Unknown key fails in strict mode.
- Failure reason is logged.

### Scenario 12: Large-File Streaming

Validate:

- At least 50MB payload is processed.
- Memory remains bounded.
- Streaming is used.
- Hashes match after wrap/export/import/unpack.

## Definition of done

Enterprise integration goal is complete when:

- Both repos build in release mode.
- Both repos pass format, clippy, and tests.
- `enterprise-scenarios/run_all.sh` passes 100%.
- Reports are written to `enterprise-scenarios/reports/`.
- Failures are clear and actionable.
- No failure leaves plaintext behind unless `--keep-failed` is explicitly set.
