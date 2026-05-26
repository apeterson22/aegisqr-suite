# Decoupled AICX and AegisQR Integration & Scenario Build Plan

This plan details the decoupled, contract-based integration of the sibling libraries **AICX** (deterministic, semantic adaptive compression) and **AegisQR** (secure transport capsules), the implementation of compact retail signed deep-linking profiles, and the creation of a cross-repo end-to-end scenario test suite.

---

## 1. AICX Sidecar Ingestion

The preferred production path for capsule packing is **explicit AICX sidecar ingestion** via the `--aicx-sidecar <PATH>` flag. AegisQR will operate as a secure courier/wrapper of `.aicx` files and store parsed metadata in `AgentIndex` without compiling or calling Rust code from `aicx-core` directly.

### Production Execution

```bash
aegisqr pack payload.aicx \
  --aicx-sidecar payload.sidecar.json \
  --out payload.aqr \
  [--aicx-strict]
```

### Precise Digest Validation Rules
AegisQR must distinguish and treat the following digests as separate concepts:
- **`archive_digest`**: Hash of the complete `.aicx` archive file itself (the encrypted payload section).
- **`manifest_digest`**: Hash of the manifest section/schema inside the archive.
- **`sidecar_digest`**: Hash of the sidecar section or sidecar metadata file.

AegisQR must not treat these values as interchangeable unless the AICX sidecar schema explicitly declares a corresponding alias.

### Ingestion & In-depth Validation Protocol
During capsule packing, AegisQR will:
1. **Parse** the JSON/CBOR AICX sidecar (supporting both the unified `ArchiveInspection` envelope and the raw `ArchiveSidecar` formats).
2. **Validate** that the sidecar matches the supplied `.aicx` archive:
   - Compute the BLAKE3/SHA-256 hash of the complete `.aicx` payload archive.
   - Verify that this computed hash matches the `archive_digest` specified in the sidecar.
3. **Populate** the `AgentIndex` with:
   - `aicx_archive_reference` (mapped from `manifest_digest`)
   - `manifest_digest`
   - `sidecar_digest`
   - `risk_level` (evaluated from risk hints: "low", "medium", "high")
   - `risk_hints`
   - `entrypoint_candidate` (first matching from `entrypoint_candidates`)
   - `query_hints`
   - `sku_index_digest` (if present)
   - `scoutai_context_digest` (if present)
   - Recommended AegisQR profile (if present)

### Local Developer Autodiscovery
If `--aicx` is passed without an explicit `--aicx-sidecar` path, AegisQR will search for companion sidecars next to the `.aicx` file in this exact extension order:
1. `<payload>.aicx.sidecar.json`
2. `<payload>.sidecar.json`
3. `<payload>.aicx.json`
4. `<payload>.aicx.sidecar.cbor`
5. `<payload>.sidecar.cbor`

- **Advisory Warning:** If no sidecar is discovered, AegisQR will log a warning and fall back to a **reduced, digest-only mode** where only the payload hash is verified, generating a reduced `AgentIndex`.
- **Strict Mode (`--aicx-strict`):** If this flag is set, the package process will immediately fail closed (hard, immediate failure) on any of the following:
  - Missing sidecar file.
  - Malformed sidecar JSON/CBOR.
  - Sidecar, manifest, or archive digest mismatch.
  - Unsupported sidecar version or schema mismatch.
  - Unsupported digest algorithm.
  - Missing `archive_digest` when required.
  - Sidecar or manifest digest algorithm mismatch.

---

## 2. Retail QR Encoding

For compact retail profiles, use **signed HTTPS universal links** as the default customer-facing QR payload format.

### Universal Link QR Text Format
```text
https://aegisqr.app/qr/product?p=<base64url_signed_payload>
```

- **Commodity Scanner Compatibility:** Standard phone cameras and generic QR scanner apps must decode the payload directly to this URL, allowing them to open the web fallback in a browser if the app is not installed, or open the app via Universal Links / App Links.
- **Raw JSON/CBOR Payloads:** Allowed only for internal, native AegisQR scanning applications (e.g., store device inventory scanners) or offline administration.
- **Secondary URI Schemes:** Schemes such as `aegisqr://scoutai/product?p=...` are supported only as secondary options for internal associate-only tasks.

---

## 3. Signed Retail Payload Structure

Compact retail signatures are formatted as:
```text
p = base64url(cbor(SignedRetailPayload))
```

### Struct Layout
```rust
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SignedRetailPayload {
    pub protected_header: RetailHeader,
    pub payload: RetailPayload,
    pub signature: Vec<u8>, // Ed25519Signature
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RetailHeader {
    pub v: u32,             // Version (must be 1)
    pub alg: String,        // Algorithm ("Ed25519")
    pub kid: String,        // Retail signing key ID
    pub typ: String,        // Payload type ("retail-product-link")
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RetailPayload {
    pub retailer_id: String,
    pub sku: String,
    pub upc: Option<String>,
    pub store_id: String,
    pub aisle: Option<String>,
    pub bay: Option<String>,
    pub shelf: Option<String>,
    pub campaign_id: Option<String>,
    pub experience_id: Option<String>,
    pub role: Option<String>,          // "customer", "associate"
    pub label_version: u32,
    pub issued_at: u64,
    pub expires_at: u64,
    pub fallback_url_id: Option<String>,
}
```

### Retail Trust Store Verification
Retail payload verification must strictly perform the following steps:
1. Decode the Base64url CBOR envelope: `p = base64url(cbor(SignedRetailPayload))`.
2. Parse `protected_header` parameters.
3. Resolve `kid` (key ID) in the local offline trust store.
4. **Reject unknown `kid`** immediately in strict/enterprise mode.
5. Verify that `alg == "Ed25519"`.
6. Verify that `typ` matches an allowed retail payload type.
7. Verify that `issued_at` and `expires_at` parameters are within current time bounds (signature has not expired).
8. Verify the cryptographic signature over the canonical `protected_header + payload`.
9. Return the trusted context only after **all** verification checks successfully pass.

### Security Isolation Rule
The signed payload **must never contain sensitive data** (such as credentials, customer personal details, private pricing, or secret API endpoints). All such rich contexts belong inside the encrypted AICX knowledge packs, authenticated APIs, or the app cache.

---

## 4. Standard QR Scanner Compatibility & Access Controls

- **Customer Flow:** Customer scans shelf label. Standard reader decodes the HTTPS URL. If the AegisQR app is not present, browser fallback opens product landing page safely. AegisQR app is **not** required.
- **Associate Flow:** Associate scans the same shelf label. The AegisQR app intercepts the Universal Link, parses the `p` parameter, validates the Ed25519 signature offline, detects `role: "associate"`, checks expiration, and launches internal inventory/planogram screens.
- **AegisQR-native scanner** is strictly required only for:
  - Encrypted `.aqr` capsules.
  - Multi-packet animated/static QR transfers.
  - Offline encrypted agent capsules.
  - Offline store knowledge pack restoration.

### Associate Role Security Authorization Rules
A signed retail payload requesting `role: "associate"` is **only a requested route, not proof of associate identity**.
The retail app must also explicitly verify and enforce:
- An authenticated associate session.
- Valid associate authorization / enterprise role scope.
- Store location scope permissions.
- Device/app security policy, where applicable.

A customer scanning an associate-capable QR code **must never** receive associate-only fields or routes without an active, verified, authenticated associate session.

---

## 5. Proposed Changes

We divide the implementation into three main components: **AegisQR Ingestion & Custom Signing**, **Retail Deep-Link Commands**, and the **Cross-Repo Integration Scenario Harness**.

### Component A: AegisQR Ingestion Core

#### [MODIFY] [lib.rs](file:///home/aaron/projects/SecComm/AegisQR/crates/aegisqr-core/src/lib.rs)
- Update `PackOptions` to include sidecar metadata paths and strict verification flags:
  ```rust
  pub struct PackOptions {
      pub profile: String,
      pub compression: CompressionProfile,
      pub auto_execute_capable: bool,
      pub auto_execute_requested: bool,
      pub payload_type: Option<PayloadType>,
      pub aicx_sidecar_path: Option<std::path::PathBuf>,
      pub aicx_strict: bool,
  }
  ```
- Implement parsing and validation of AICX sidecar files. Extract and validate `manifest_digest`, `sidecar_digest`, and recommended compression profiles.
- Inject sidecar parameters directly into `AgentIndex` dynamically.
- Implement CBOR serialization and Ed25519 signature validation helpers for `SignedRetailPayload` structures.

#### [MODIFY] [main.rs](file:///home/aaron/projects/SecComm/AegisQR/crates/aegisqr-cli/src/main.rs)
- Add arguments to `Pack` command:
  - `--aicx-sidecar <PATH>`
  - `--aicx-strict`
- Wire CLI options into the underlying `PackOptions` structure.
- Add `pack-retail` and `verify-retail` subcommands to allow creating and verifying signed URL deep-links.

---

## 6. Cross-Repo End-to-End Test Harness

Create a dedicated black-box testing harness at the repository root to validate integration across the sibling repositories using compiled release binaries.

### Directory Layout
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

#### [NEW] [README.md](file:///home/aaron/projects/SecComm/enterprise-scenarios/README.md)
- Explains scenario definitions, pre-requisites (compiled binaries in `target/release`), and execution steps.

#### [NEW] [run_all.sh](file:///home/aaron/projects/SecComm/enterprise-scenarios/run_all.sh)
- Re-compiles both crates in release mode and triggers the Python `pytest` suite.

#### [NEW] [scenario_tests.py](file:///home/aaron/projects/SecComm/enterprise-scenarios/scenario_tests.py)
- Python integration test suite using `subprocess` calls against `../aicx/target/release/aicx` and `../AegisQR/target/release/aegisqr`.
- Strictly validates the following **11 required production scenarios**:

### Scenario Checklist & Validation Rules

1. **Scenario 1: Customer Retail QR Scan**
   - Generate signed retail URL with customer profile.
   - Verify: URL uses HTTPS, successfully decodes via generic QR tooling, contains `p=` parameter, Ed25519 signature is valid, and SKU/Store context parses correctly. Validate expiration behavior.
2. **Scenario 2: Associate Retail QR Scan**
   - Generate signed retail URL with associate profile.
   - Verify: Intercepted link parses `role: "associate"`, verifies signature, and allows routing to associate workflows (e.g. planogram/inventory), while customer contexts are blocked from associate routes.
3. **Scenario 3: AICX Retail Knowledge Pack**
   - Pack product catalogs, SDS documents, and prompts with the `retail-knowledge-pack` profile in AICX.
   - Verify: `.aicx` archive and sidecar created, SKU index is populated, and sidecar is inspectable without full payload extraction.
4. **Scenario 4: AICX Wrapped by AegisQR**
   - Pack files in AICX, wrap output `.aicx` in AegisQR `.aqr` capsule, supplying the `--aicx-sidecar`.
   - Verify: `AgentIndex` is populated with parsed AICX sidecar metadata, capsule successfully seals/verifies, and unpacked `.aicx` matches the original archive bit-for-bit.
5. **Scenario 5: QR Packet Export/Import**
   - Split capsule into static QR packets. Reassemble packets.
   - Verify: Packet checksums validate, reassembled capsule BLAKE3 hash matches original, and decodes successfully.
6. **Scenario 6: Tamper Detection**
   - Deliberately tampered bytes in: signed retail URL query parameter, `.aqr` capsule byte, single QR packet file, and `.aicx` archive chunk.
   - Verify: Decryption/verification fails closed, no plaintext data is leaked, and clear error logs are emitted.
7. **Scenario 7: Offline Store Knowledge Pack**
   - Verify offline capabilities: parse signed retail URL without network access, validate signature against local trust store, and resolve SKU reference to retrieve document payloads directly from local store AICX knowledge pack.
8. **Scenario 8: Auto-Execute Denied by Default**
   - Package capsule with requested auto-execution. Attempt extraction under default policy.
   - Verify: Auto-execution is blocked, no code/script runs, and execution denial is logged.
9. **Scenario 9: Standard QR Scanner Compatibility**
   - Verify retail link QR codes decode to standard web URLs and can be successfully handled by browser simulation, not requiring AegisQR-native scanner app installation.
10. **Scenario 10: AICX Sidecar Discovery**
    - Verify: Explicit `--aicx-sidecar` path parses successfully; `--aicx` autodiscovery resolves companion sidecars beside the input file; missing sidecar issues an advisory log warning; and `--aicx-strict` fails closed on missing/malformed sidecars.
11. **Scenario 11: Retail Key Rotation / Unknown Key**
    - Generate retail signed URLs with: current trusted signing key, previous trusted signing key, revoked signing key, and unknown signing key.
    - Verify: Current and previous trusted keys pass successfully based on trust store policy; revoked key fails verification; unknown key fails in strict/enterprise mode; and failure reason is logged clearly.

---

## 7. Production Security Requirements

- **No Silent Execution:** Scanning, decrypting, and staging operations **must never** execute code. Auto-execution must remain explicitly gated by local policy and disabled by default.
- **Strict Verification:** Encrypted capsules must verify their cryptographic signatures and policy criteria before decrypting any privileged payload sections.
- **Fail Closed:**
  - Expired signatures or retail link expiration timestamps must reject payload context.
  - Unknown signers, revoked keys, or untrusted keys must fail verification.
  - Sidecar digest mismatches under `--aicx-strict` must cause immediate capsule packing aborts.

---

## 8. Memory & Resource Management

- **Streaming APIs:** Decompression, archive creation, and packetization must handle file data in chunks using streaming buffers (Tokio/Rayon bounded readers) rather than loading entire files or capsules into memory.
- **Secret Zeroization:** Cryptographic keys, salts, and nonces must be zeroized (`zeroize::Zeroizing`) immediately after use.
- **Job Cleanup:** AegisQR must clean up and delete partial/malformed unpacked files immediately upon decryption or verification failures unless the `--keep-failed` option is explicitly supplied.
- **Large-File Scenario:** The integration test harness will include at least one large-file streaming test (minimum 50MB payload) to verify memory limits remain bounded.

---

## 9. Enterprise Readiness Gates

### AICX Readiness checklist
- [x] Crate workspace compiles cleanly with no clippy warnings (`cargo clippy --workspace --all-targets -- -D warnings`).
- [x] Formatting is verified (`cargo fmt --check`).
- [x] Crate unit and integration tests pass successfully (`cargo test`).
- [ ] Selective extraction of individual files by path or prefix works.
- [ ] Heuristic classification and path traversal validation are fully verified.
- [ ] Integration scenario harness yields 100% success on all AICX-related scenarios.

### AegisQR Readiness checklist
- [x] Crate workspace compiles cleanly with no clippy warnings.
- [x] Formatting is verified.
- [x] Crate unit and scenario tests pass.
- [ ] Retail signed URLs serialize, verify, and expire correctly.
- [ ] Standard QR scanner compatibility is validated.
- [ ] QR packet export/import round-trip successfully reassembles capsules.
- [ ] Strict mode (`--aicx-strict`) fails closed on malformed inputs.
- [ ] Scenario harness yields 100% success on all AegisQR-related scenarios.
