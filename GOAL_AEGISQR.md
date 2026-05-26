# Goal Area 1: AegisQR

## Primary goal

Build AegisQR into a secure, enterprise-grade capsule and QR transport system that can package payloads, ingest AICX sidecar metadata, generate signed retail QR links, export/import QR packets, verify trust, and fail closed under tampering or policy violations.

## Scope

AegisQR owns:

- `.aqr` secure capsule format.
- Signed retail HTTPS universal links.
- AICX sidecar ingestion through `--aicx-sidecar`.
- AICX sidecar autodiscovery through `--aicx`.
- Enterprise fail-closed behavior through `--aicx-strict`.
- AgentIndex population.
- QR packet export/import.
- Trust store verification.
- Auto-execute denial by default.
- Safe unpack/stage behavior.

## Required CLI capabilities

```bash
aegisqr pack payload.aicx \
  --aicx-sidecar payload.sidecar.json \
  --out payload.aqr \
  --aicx-strict

aegisqr verify payload.aqr

aegisqr unpack payload.aqr --out restored/

aegisqr export qr payload.aqr --out qr_packets/

aegisqr import qr qr_packets/ --out recovered.aqr

aegisqr pack-retail \
  --sku 123456 \
  --store 0452 \
  --campaign dogfood_nutrition_v3 \
  --role customer \
  --out-url

aegisqr verify-retail 'https://aegisqr.app/qr/product?p=...'
```

## AICX ingestion requirements

AegisQR must support:

- `--aicx-sidecar <PATH>` as the preferred production path.
- `--aicx` as a developer convenience autodiscovery flag.
- `--aicx-strict` as fail-closed enterprise behavior.

Autodiscovery order:

```text
<payload>.aicx.sidecar.json
<payload>.sidecar.json
<payload>.aicx.json
<payload>.aicx.sidecar.cbor
<payload>.sidecar.cbor
```

Strict mode must fail closed on:

- missing sidecar
- malformed sidecar
- digest mismatch
- schema mismatch
- unsupported sidecar version
- unsupported digest algorithm

## Retail QR requirements

Customer-facing retail QR codes must be HTTPS universal links:

```text
https://aegisqr.app/qr/product?p=<base64url_signed_payload>
```

Raw JSON/CBOR QR payloads are allowed only for native/internal scanner workflows.

Custom enterprise domains are secondary options via `--base-url`; the universal-link baseline remains `https://aegisqr.app/qr/product?p=...`.

## SignedRetailPayload

```rust
SignedRetailPayload {
    protected_header: {
        v: 1,
        alg: "Ed25519",
        kid: "retail-signing-key-id",
        typ: "retail-product-link"
    },
    payload: RetailPayload,
    signature: Ed25519Signature
}
```

Verification must:

1. Decode base64url.
2. Decode canonical CBOR.
3. Resolve `kid` in local trust store.
4. Reject unknown or revoked keys in strict mode.
5. Verify `alg == "Ed25519"`.
6. Verify `typ` is allowed.
7. Verify `issued_at` and `expires_at`.
8. Verify signature over protected header and payload.
9. Return trusted context only after all checks pass.

## Non-negotiable safety rules

- No QR scan executes code.
- No decrypt executes code.
- No unpack/stage executes code.
- Auto-execute is denied by default.
- Unknown signers fail in enterprise strict mode.
- Expired retail labels fail trusted verification.
- Tampered capsules fail without writing plaintext.

## Definition of done

AegisQR goal is complete when:

- `cargo fmt --check` passes.
- `cargo clippy --workspace --all-targets -- -D warnings` passes.
- `cargo test --workspace` passes.
- Retail signed URLs serialize, verify, expire, and reject tampering.
- Standard QR scanner compatibility is validated.
- QR packet export/import round-trip works.
- AICX sidecar ingestion populates AgentIndex.
- `--aicx-strict` fails closed.
- Trust store verification works.
- Auto-execute denial works.
