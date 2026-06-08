# Testing Goals for AICX + AegisQR

## Primary testing goal

Create a production-grade cross-repository scenario test harness that validates AICX and AegisQR together through their real compiled CLI binaries.

The harness must prove that:

- AICX can build deterministic retail knowledge packs with sidecar metadata, SKU indexes, AegisAI context, and digest exports.
- AegisQR can ingest that metadata, populate AgentIndex, create signed HTTPS retail QR links, wrap AICX archives into secure capsules, export/import QR packet sets, verify signatures and digests, decrypt/unpack safely, and fail closed under tampering or policy violations.

All end-to-end tests must be black-box scenario tests using `subprocess` against release binaries, not internal mocks.

## Required binaries

```text
../aicx/target/release/aicx-cli
../AegisQR/target/release/aegisqr-cli
```

## Required scenario checklist

- [x] Customer retail QR scan validates HTTPS URL, `p=` payload, SKU/store/campaign, signature, expiration, and fallback URL.
- [x] Associate retail QR scan validates role routing, signature, and app-side role authorization.
- [x] AICX retail knowledge pack creates archive, sidecar, SKU index, AegisAI context, and verification metadata.
- [x] AICX wrapped by AegisQR populates AgentIndex and restores the exact original `.aicx` archive.
- [x] QR packet export/import reconstructs the capsule byte-for-byte or hash-for-hash.
- [x] Tampering with retail URL, `.aqr` capsule, QR packet, or `.aicx` archive fails closed.
- [x] Offline store knowledge pack resolves product context without network access.
- [x] Auto-execute is denied by default and nothing runs.
- [x] Retail QR works with generic QR scanning and does not require AegisQR app.
- [x] AICX sidecar discovery supports explicit path, autodiscovery, digest-only warning, and strict fail-closed behavior.
- [x] Key rotation scenario validates current, previous, revoked, and unknown signing keys.
- [x] Large-file streaming scenario validates bounded memory behavior.

## Definition of done

Testing is complete when:

- [x] `cargo test --workspace` passes in both repos.
- [x] `cargo clippy --workspace --all-targets -- -D warnings` passes in both repos.
- [x] The cross-repo Python scenario harness passes 100%.
- [x] All reports are written to `enterprise-scenarios/reports/`.
- [x] All failed cases produce clear logs.
- [x] No failed decrypt/unpack leaves plaintext behind.
- [x] All tests can run offline except dependency installation/build steps.
