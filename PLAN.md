# AICX + AegisQR Enhanced Build Plan

**Document purpose:** This plan is written for coding agents and human maintainers to evolve the current AICX prototype into a production-grade AI-native compression/archive engine, and to build AegisQR as a secure encrypted QR/air-gap/agent capsule system that can use AICX as its compression and semantic archive layer.

**Primary outcome:**

```text
AICX = AI-native adaptive compression, semantic archive, selective retrieval, deduplication, and archive intelligence layer.
AegisQR = encrypted, signed, recoverable, policy-gated QR/air-gapped agent capsule transport and execution layer.
```

**Recommended project relationship:** Keep AICX and AegisQR as separate but tightly integrated sibling projects. AegisQR should treat AICX as a first-class payload/archive engine.

---

## 0. Current AICX Starting Point

The uploaded AICX project is a Python prototype with:

- `aicx/chunking.py`: fixed-size chunking only.
- `aicx/classifier.py`: simple heuristic labels: JSON, YAML, text, binary.
- `aicx/transforms.py`: reversible transform interface; JSON canonicalization currently returns canonical JSON rather than byte-exact original formatting.
- `aicx/compressors.py`: LZ4, Zstd, Gzip, XZ/LZMA wrappers.
- `aicx/codec_selector.py`: tries candidate codecs and picks the smallest output.
- `aicx/container.py`: packs files into a simple `.aicx` archive with an 8-byte header length, JSON header, and concatenated compressed blocks.
- `aicx/cli.py`: `pack` and `unpack` commands.
- Current limitations: no integrity hashes, no encryption, no Merkle tree, no true content-defined chunking, no semantic sidecar, no selective extract, no streaming unpack, no safe path validation hardening, no scenario test harness.

The current prototype is a good research seed, but the production direction should make it deterministic, verifiable, agent-readable, selectively retrievable, secure-by-design, and optimized for AegisQR QR transport.

---

# Part A — Product Architecture

## A1. Keep AICX and AegisQR Separate

### Why separate?

AICX should be reusable by many systems, not only QR transport:

- AegisQR
- Autonomous AI agents and swarms
- local LLM archives
- RAG stores
- model artifact packaging
- GitHub Actions artifacts
- air-gapped deployment bundles
- edge AI nodes
- backup and disaster recovery systems

AegisQR should consume AICX but not own compression research.

### Final relationship

```text
Input project/files
  ↓
AICX archive build
  - adaptive chunking
  - per-chunk codec selection
  - deduplication
  - semantic sidecar
  - Merkle root
  ↓
AegisQR capsule build
  - encryption
  - signing
  - policy
  - hardware-key support
  - Reed-Solomon recovery
  - QR / animated QR / spritesheet / PDF / bootstrap transfer
```

---

## A2. Target Scores and How to Reach Them

```text
Performance:      11 / 10
Compressibility:  12 / 10
Security:         12 / 10
Agentic use:      15 / 10
QR efficiency:    10 / 10
```

### Performance 11 / 10

Implement:

- streaming pack/unpack
- selective file/chunk extraction
- memory-mapped archive reading where possible
- parallel compression and hash calculation
- lazy metadata loading
- section-level decryption in AegisQR
- QR missing-chunk prioritization
- zero-copy or low-copy decode paths where practical

### Compressibility 12 / 10

Implement:

- FastCDC/content-defined chunking
- adaptive per-chunk codec tournaments
- zstd dictionary training
- repeated block/file deduplication
- deterministic normalization for JSON/YAML/CSV/logs/source code
- binary delta updates
- QR-max profile optimized for smallest signed/encrypted transport size

### Security 12 / 10

Implement:

- BLAKE3 hashes per chunk/file/archive
- Merkle tree archive integrity
- deterministic signed metadata
- AegisQR Ed25519 signatures
- AegisQR XChaCha20-Poly1305 section encryption
- AegisQR Argon2id passphrase fallback
- X25519 recipient key wrapping
- path traversal prevention
- malicious archive validation
- fuzzing
- signed releases
- SBOM
- no plaintext temp files by default

### Agentic Use 15 / 10

Implement:

- AICX semantic sidecar
- TOON and CBOR metadata exports
- agent query API
- file summaries, dependency graph, entrypoints, permission hints
- extraction by query, tag, file type, runtime, or semantic role
- AegisQR Agent Index
- AegisQR Workflow section
- AegisQR policy explanation engine
- MCP-compatible wrapper later

### QR Efficiency 10 / 10

Implement:

- AICX QR-max profile
- compact CBOR sidecars
- AegisQR CBOR short-key QR packets
- Base45/raw-byte QR modes
- Reed-Solomon recovery shards
- animated QR with adaptive frame scheduling
- spritesheets
- printable contact-sheet PDF
- delta QR update mode
- bootstrap QR for large payloads

---

# Part B — AICX Production Plan

## B1. AICX Mission

AICX should become:

```text
An AI-native, adaptive, deterministic, verifiable, selectively retrievable compression/archive format with semantic metadata for agents.
```

AICX is not just a compressor. It is an archive intelligence layer.

---

## B2. AICX v1 Format

### File extension

```text
.aicx
```

### Magic bytes

```text
AICX1\n
```

### High-level layout

```text
AICX Archive
├── Magic/version
├── Header length
├── Canonical metadata block
├── File table
├── Chunk table
├── Transform table
├── Codec table
├── Dedup table
├── Merkle tree
├── Optional semantic sidecar
├── Compressed chunk blocks
└── Footer with archive hash and offsets
```

### Required metadata fields

```yaml
archive:
  magic: AICX1
  version: 1
  profile: balanced | fast | archive | qr-max | agent | cold-storage | edge
  deterministic: true | false
  created_by: aicx
  created_at: optional_timestamp
  root_hash: blake3_merkle_root
  metadata_encoding: cbor | json
  sidecars:
    semantic_index: optional
    toon_summary: optional
    embeddings: optional
```

### Encoding strategy

- Production default: deterministic CBOR.
- Debug export: JSON.
- Agent-readable export: TOON.
- Do not rely on JSON-only headers in production.

---

## B3. AICX Profiles

### `fast`

Goal: fastest pack/unpack.

```yaml
chunker: fixed
codec_candidates: [lz4, zstd]
compression_scoring:
  speed_weight: high
  ratio_weight: low
dedup: false
semantic_sidecar: minimal
```

### `balanced`

Goal: good default.

```yaml
chunker: fastcdc
codec_candidates: [zstd, lz4, gzip]
compression_scoring:
  speed_weight: medium
  ratio_weight: medium
dedup: true
semantic_sidecar: standard
```

### `archive`

Goal: long-term maximum ratio.

```yaml
chunker: fastcdc
codec_candidates: [zstd, xz, brotli]
compression_scoring:
  speed_weight: low
  ratio_weight: high
dedup: true
semantic_sidecar: full
```

### `qr-max`

Goal: smallest practical AegisQR transport.

```yaml
chunker: fastcdc
codec_candidates: [zstd, xz, brotli]
compression_scoring:
  speed_weight: low
  ratio_weight: extreme
metadata_encoding: cbor
sidecar: compact-agent-index
chunk_index: compact
dedup: aggressive
dictionary_training: enabled
skip_poor_compression: true
```

### `agent`

Goal: best AI/agent inspectability.

```yaml
chunker: semantic-plus-fastcdc
codec_candidates: [zstd, lz4]
semantic_sidecar: full
toon_export: true
query_index: true
file_summaries: true
symbol_map: true
```

### `secure`

Goal: minimize compression side-channel risk for sensitive data.

```yaml
chunker: fixed_or_fastcdc
secrets_detect: true
compress_secrets: false
cross_file_dictionary: disabled
padding: optional
deterministic: true
hashing: blake3
```

---

## B4. AICX Chunking Roadmap

### Current state

Fixed-size chunks only.

### Target implementations

1. Fixed-size chunker
   - Keep for simple and deterministic mode.
   - Useful for debugging and low-complexity streams.

2. FastCDC chunker
   - Default for production.
   - Better deduplication across shifted data.
   - Better for delta updates.

3. Semantic chunker
   - For source code, Markdown, logs, JSON, YAML, Kubernetes manifests, OpenAPI specs.
   - Use semantic boundaries first, then FastCDC within large sections.

### New module layout

```text
aicx/chunking/
├── __init__.py
├── fixed.py
├── fastcdc.py
├── rabin.py
├── semantic.py
└── strategies.py
```

### Agent task

Implement a chunker interface:

```python
class Chunker(Protocol):
    def chunk(self, data: bytes, *, path: str | None = None, media_type: str | None = None) -> Iterator[Chunk]:
        ...
```

Chunk object:

```python
@dataclass
class Chunk:
    id: str
    offset: int
    length: int
    data: bytes
    boundary_reason: str
```

---

## B5. AICX Classification Roadmap

### Current labels

```text
json, yaml, text, binary
```

### Target labels

```text
json
yaml
toml
xml
csv
log
markdown
python
javascript
typescript
go
rust
java
csharp
shell
powershell
dockerfile
github_actions
kubernetes_yaml
helm_chart
openapi
terraform
binary
image
audio
video
archive
compressed
executable
model_artifact
unknown
```

### Detection strategy

Use layered detection:

1. File extension hints.
2. Magic bytes/file signatures.
3. UTF-8 validation.
4. Parser validation for structured formats.
5. Statistical entropy checks.
6. Lightweight syntax heuristics.
7. Optional tree-sitter for source code later.

### New module layout

```text
aicx/classification/
├── __init__.py
├── signatures.py
├── entropy.py
├── text.py
├── structured.py
├── source.py
├── devops.py
└── classifier.py
```

---

## B6. AICX Transform Roadmap

### Critical correction

Transforms must be byte-exact reversible unless explicitly documented as semantic-normalization-only.

The current JSON canonicalization changes whitespace and may not restore byte-identical input. For an archive format, this is not acceptable unless the original bytes are separately preserved or the transform is marked non-byte-exact and disallowed for default pack.

### Required transform classes

```text
byte_exact_transform:
  must restore original bytes exactly

semantic_transform:
  preserves meaning but not exact bytes
  only allowed in derived sidecars or explicit lossy/semantic modes
```

### Recommended default

For pack/unpack archive preservation:

```text
Never change original bytes unless the transform can reverse exactly.
```

### Future byte-exact transforms

- JSON token stream with whitespace map.
- YAML token stream with formatting map.
- CSV columnar encoding with exact delimiter/newline metadata.
- Log template/value split with exact reconstruction.
- Source code tokenization with exact spacing/comment preservation.

### Semantic sidecar transforms

These can normalize without impacting restored files:

- JSON canonical form for agent search.
- TOON summary.
- AST/symbol maps.
- Kubernetes resource index.
- GitHub Actions workflow index.

---

## B7. Codec Selection Roadmap

### Current state

Pick smallest compressed result among candidates.

### Target scoring

```text
score = ratio_score
      + compression_speed_score
      + decompression_speed_score
      + memory_score
      + target_profile_score
      + target_device_score
```

### New API

```python
@dataclass
class CodecScore:
    codec: str
    compressed_size: int
    ratio: float
    compress_ms: float
    decompress_ms: float | None
    memory_estimate_mb: float | None
    score: float
```

### Tournament mode

- Compress whole small chunks.
- Sample large chunks.
- Skip aggressive codecs if sample savings are below threshold.
- Cache decisions by file type and entropy bucket.

### Profiles

```text
fast: prefer LZ4/Zstd low level
balanced: prefer Zstd unless LZ4 is close and faster
archive: allow XZ/Brotli when ratio gain is meaningful
qr-max: choose smallest unless CPU/memory is extreme
edge: choose fastest decompression under memory limit
```

---

## B8. Deduplication Roadmap

### Add BLAKE3

Use BLAKE3 for:

- chunk IDs
- file hashes
- archive root hashes
- dedup table
- Merkle tree nodes

### Dedup levels

1. Whole-file deduplication.
2. Content-defined chunk deduplication.
3. Optional near-duplicate/delta mode later.

### Dedup table

```yaml
dedup_table:
  chunks:
    - chunk_id: blake3_hex
      first_offset: 12345
      compressed_ref: block_001
      ref_count: 4
```

### AegisQR benefit

Dedup plus delta means AegisQR can transport only changed chunks, greatly reducing QR count.

---

## B9. AICX Semantic Sidecar

### Purpose

Let agents inspect and query an archive without full extraction.

### Sidecar content

```yaml
semantic_sidecar:
  archive_summary: string
  file_map:
    - path: string
      media_type: string
      language: optional
      size: int
      hash: blake3
      summary: optional
      token_count: optional
      entrypoint: bool
      risk_hints: []
      dependencies: []
      capabilities: []
  dependency_graph: []
  config_schemas: []
  devops_resources: []
  query_tags: []
  chunk_retrieval_map: []
```

### TOON export

```bash
aicx inspect archive.aicx --toon
```

### Query commands

```bash
aicx query archive.aicx "show python entrypoints"
aicx query archive.aicx "list Kubernetes deployments"
aicx query archive.aicx "find files that request network access"
aicx extract archive.aicx --query "GitHub Actions workflows"
```

---

## B10. AICX CLI Roadmap

### Existing

```bash
aicx pack --output mydata.aicx file1 dir2
aicx unpack mydata.aicx --target ./restored
```

### Target CLI

```bash
# Build archives
aicx pack ./project --output project.aicx --profile balanced
aicx pack ./project --output project-qr.aicx --profile qr-max --deterministic
aicx pack ./project --output project-agent.aicx --profile agent --sidecar full

# Inspect
aicx inspect project.aicx
aicx inspect project.aicx --json
aicx inspect project.aicx --toon
aicx list project.aicx

# Extract
aicx unpack project.aicx --target ./restored
aicx extract project.aicx path/to/file.py --target ./one-file
aicx extract project.aicx --chunk-id <id>
aicx extract project.aicx --query "deployment scripts"

# Verify
aicx verify project.aicx
aicx verify project.aicx --deep

# Delta
aicx delta old.aicx ./new-folder --output update.aicxd
aicx apply old.aicx update.aicxd --output new.aicx

# Benchmark
aicx bench ./sample-data --profiles fast,balanced,qr-max,archive
```

---

## B11. AICX Implementation Phases

### Phase AICX-1: Stabilize current prototype

Deliverables:

- Add tests for current pack/unpack.
- Add path traversal protection.
- Add byte-exact round-trip checks.
- Add file hash validation.
- Add safe errors for corrupted headers.
- Change JSON canonical transform to sidecar-only or make it byte-exact reversible.

Acceptance criteria:

- Every packed file restores byte-identically.
- Archive cannot write outside target directory.
- Truncated archive fails safely.
- Unknown codec fails safely.

### Phase AICX-2: Production metadata format

Deliverables:

- Add magic bytes.
- Add archive version.
- Add CBOR metadata option.
- Add footer with offsets.
- Add BLAKE3 file and chunk hashes.
- Add Merkle root.

Acceptance criteria:

- Archive validates before extraction.
- Single corrupted chunk is detected.
- Metadata can be inspected without reading all compressed blocks.

### Phase AICX-3: Chunking and dedup

Deliverables:

- FastCDC chunker.
- Whole-file dedup.
- Chunk dedup.
- Deterministic file ordering.
- Deterministic mode.

Acceptance criteria:

- Similar shifted files deduplicate better than fixed chunking.
- Deterministic builds produce identical root hashes.
- Archive size improves on duplicate-heavy test corpus.

### Phase AICX-4: Advanced classification and transforms

Deliverables:

- File signature classifier.
- DevOps file classifiers.
- Source code classifiers.
- Sidecar-only semantic transforms.
- Exact CSV/log transform prototype.

Acceptance criteria:

- JSON/YAML/source/logs are correctly classified in scenario tests.
- Default archive restore remains byte-exact.

### Phase AICX-5: Semantic sidecar and query

Deliverables:

- Agent sidecar.
- TOON export.
- Query API.
- Selective extract.
- File summaries and dependency graph.

Acceptance criteria:

- Agent can answer what is inside the archive without full extraction.
- Agent can extract only files matching a query.

### Phase AICX-6: Delta update mode

Deliverables:

- `aicx delta`.
- `aicx apply`.
- Reuse chunk hashes and dedup table.

Acceptance criteria:

- Delta archive is significantly smaller for small changes.
- Applying delta reproduces the new archive root hash.

### Phase AICX-7: AegisQR integration package

Deliverables:

- `aicx pack --profile qr-max`.
- `aicx export-sidecar --format cbor|toon`.
- `aicx merkle-root`.
- `aicx inspect --aegisqr-manifest`.

Acceptance criteria:

- AegisQR can consume AICX archive, Merkle root, sidecar, and chunk map.

---

# Part C — AegisQR Production Plan

## C1. AegisQR Mission

AegisQR should become:

```text
A secure encrypted signed QR-native and air-gap capsule format for files, AICX archives, secrets, code, workflows, and enterprise agent tasks.
```

It should support auto-execute as an enterprise policy-gated feature, disabled by default.

---

## C2. AegisQR Core Principles

1. Scanning never equals execution.
2. Decrypting never equals execution.
3. Restoring never equals execution.
4. Auto-execute must be explicitly enabled by the client.
5. Unsigned enterprise capsules cannot execute.
6. Unknown signers cannot execute.
7. Policy mismatch blocks execution.
8. All executable payloads are staged into a sandbox.
9. AICX archives are first-class payload sections.
10. Agents inspect indexes before payloads.

---

## C3. AegisQR Capsule Format

### File extension

```text
.aqr
```

### Logical layout

```text
AegisQR Capsule
├── Public Header
├── Section Table
├── Trust Block
├── Policy Block
├── Key Wrap Table
├── Agent Index
├── Semantic Index
├── Workflow Section
├── Payload Section
│   └── usually AICX archive
├── Secrets Section
├── Signature Block
├── Chunk Table
├── Reed-Solomon Recovery Metadata
└── Audit Metadata
```

### Public header

Readable without decryption.

```yaml
public_header:
  magic: AQR1
  version: 1
  bundle_id: uuid
  profile: enterprise-agent-v1 | airgap-v1 | personal-v1
  created_at: optional
  chunk_count: int
  recovery_required: int
  auto_execute_capable: bool
  auto_execute_default: false
  requires_signature: true
  payload_type: aicx | raw | workflow | secret-bundle
```

### Section table

```yaml
sections:
  - id: public_header
    encrypted: false
    compressed: false
  - id: policy_block
    encrypted: false
    signed: true
  - id: agent_index
    encrypted: true
    compressed: optional
  - id: semantic_index
    encrypted: true
    compressed: zstd-fast
  - id: workflow
    encrypted: true
    compressed: zstd-balanced
  - id: payload
    encrypted: true
    compressed: false_if_aicx_already_compressed
  - id: secrets
    encrypted: true
    compressed: false
```

---

## C4. AegisQR Crypto

### Defaults

```yaml
encryption:
  payload: xchacha20-poly1305
  optional_enterprise_mode: aes-256-gcm

signing:
  algorithm: ed25519

passphrase_kdf:
  algorithm: argon2id

recipient_wrapping:
  algorithm: x25519
```

### Section keys

Use independent keys:

```text
K_agent_index
K_semantic_index
K_workflow
K_payload
K_secrets
K_execution_authorization
```

### Associated data

Each encrypted section binds:

```text
capsule_id
section_id
section_hash
policy_hash
signer_key_id
format_version
profile
```

This prevents section swapping and downgrade attacks.

---

## C5. AegisQR Signing and Trust

Signature covers:

- public header
- section table
- policy block
- key wrap table
- encrypted section hashes
- AICX Merkle root claim
- chunk table
- recovery metadata
- auto-execute declaration
- expiration

Trust store:

```text
enterprise_trust/
├── signers/
├── policies/
├── revocations/
├── device/
└── roots/
```

Offline mode must use local trust and revocation snapshots.

---

## C6. AegisQR Payload Strategy

### AICX-first payload

AegisQR should prefer AICX for anything beyond tiny payloads.

```bash
aegisqr pack ./project --aicx --aicx-profile qr-max --profile enterprise-agent
```

Internal pipeline:

```text
aicx pack ./project --profile qr-max --deterministic
  ↓
AegisQR imports .aicx, Merkle root, semantic sidecar
  ↓
AegisQR encrypts AICX archive as payload section
  ↓
AegisQR encrypts AICX sidecar as semantic_index or agent_index
  ↓
AegisQR signs capsule
  ↓
AegisQR exports QR transport
```

---

## C7. QR Transport

### QR packet format

Use compact CBOR, not JSON.

```yaml
qr_packet:
  m: AQR1
  v: 1
  b: bundle_id
  i: chunk_index
  n: total_chunks
  t: data | recovery | manifest
  h: manifest_hash
  p: payload_bytes
  c: crc32c
```

### Export modes

```bash
aegisqr export qr capsule.aqr --out ./qr
aegisqr export animated capsule.aqr --fps 6 --out transfer.webp
aegisqr export spritesheet capsule.aqr --columns 8 --out spritesheet.png
aegisqr export pdf capsule.aqr --out contact_sheet.pdf
aegisqr export bootstrap capsule.aqr --out bootstrap.png
```

### Animated QR features

- preamble frames
- manifest frames repeated every cycle
- data frames
- recovery frames
- missing-chunk priority schedule
- visible chunk counter
- bundle fingerprint on each frame

### PDF features

- cover sheet
- security instructions
- bundle fingerprint
- chunk grid
- page labels
- restore instructions
- hash verification instructions

---

## C8. Reed-Solomon Recovery

Profiles:

```yaml
minimal: 10% parity
standard: 20% parity
rugged: 33% parity
airgap: 50% parity
hostile_print: 75% parity
```

Restore succeeds when enough data/recovery shards are available.

After recovery:

1. Verify QR packet CRC.
2. Verify chunk table hashes.
3. Verify capsule signature.
4. Verify encrypted section hashes.
5. Decrypt.
6. Verify AICX Merkle root.
7. Extract if allowed.

---

## C9. Agent Index and Auto-Execute

### Auto-execute defaults

```yaml
auto_execute:
  capable: true
  requested: false
  default_enabled: false
  client_must_enable: true
```

### Client policy

```yaml
client_policy:
  auto_execute_enabled: false
  trusted_signers:
    - enterprise-prod-signing-001
  allowed_profiles:
    - enterprise-agent-v1
  allowed_runtimes:
    - workflow
    - wasm
    - container
    - python
  native_execution_allowed: false
  required_controls:
    signature: true
    sandbox: true
    audit_log: true
    hardware_key: optional_or_required
  max_risk_level: medium
```

### Execution runtime priority

1. Signed workflow.
2. WASM/WASI.
3. Container sandbox.
4. Python isolated worker.
5. Native executable only in enterprise-high-trust profile.

### Required refusal conditions

Deny execution if:

- local auto-execute is disabled
- signature missing
- signer unknown
- capsule expired
- policy mismatch
- requested permissions exceed local policy
- sandbox unavailable
- hardware key required but missing
- AICX Merkle root mismatch
- payload hash mismatch

---

## C10. AegisQR CLI Roadmap

```bash
# Build from AICX
aegisqr pack ./project \
  --aicx \
  --aicx-profile qr-max \
  --profile enterprise-agent \
  --recipient enterprise-agents.pub \
  --sign enterprise-signing.key \
  --recovery rugged \
  --out project.aqr

# Inspect
aegisqr inspect project.aqr
aegisqr inspect project.aqr --unlock-index
aegisqr policy explain project.aqr --client-policy client.yml

# Export
aegisqr export qr project.aqr --out ./qr
aegisqr export animated project.aqr --fps 6 --out transfer.webp
aegisqr export spritesheet project.aqr --out spritesheet.png
aegisqr export pdf project.aqr --out contact_sheet.pdf

# Scan and restore
aegisqr scan ./qr-images --out recovered.aqr
aegisqr verify recovered.aqr --trust-store ./enterprise_trust
aegisqr unpack recovered.aqr --out ./restored --no-execute

# Stage and run
aegisqr stage recovered.aqr --out ./staging
aegisqr run recovered.aqr --policy client-policy.yml
```

---

## C11. AegisQR Implementation Phases

### Phase AQR-1: Capsule core

Deliverables:

- `.aqr` reader/writer.
- Public header.
- Section table.
- Payload section.
- CLI inspect.

Acceptance:

- Can create/read a capsule with raw payload.
- Can inspect public metadata without decryption.

### Phase AQR-2: Crypto and signing

Deliverables:

- XChaCha20-Poly1305.
- Argon2id passphrase mode.
- Ed25519 signing.
- Trust store.
- Section-bound AEAD associated data.

Acceptance:

- Tampering fails verification.
- Wrong key fails.
- Section swapping fails.

### Phase AQR-3: AICX integration

Deliverables:

- `--aicx` pack mode.
- Import AICX Merkle root.
- Import AICX sidecar.
- Verify AICX after decrypt.

Acceptance:

- AegisQR restores an AICX archive and verifies its root hash.
- AegisQR can expose the encrypted agent index without full payload extraction.

### Phase AQR-4: QR transport

Deliverables:

- Static QR PNG export.
- QR image scan/import.
- CBOR QR packet format.
- Missing chunk report.

Acceptance:

- QR export/import round-trips.
- Duplicate chunks ignored.
- Wrong-bundle chunks rejected.

### Phase AQR-5: Recovery

Deliverables:

- Reed-Solomon shard generation.
- Recovery repair.
- Recovery profile selection.

Acceptance:

- Rugged profile restores with expected missing QR images.
- Bad recovery output fails cryptographic verification.

### Phase AQR-6: Advanced outputs

Deliverables:

- Animated QR.
- Spritesheet.
- Contact-sheet PDF.
- Bootstrap QR.

Acceptance:

- Animated QR can be scanned from screen recording/images.
- PDF-printed QR set restores in scenario test.
- Bootstrap mode validates remote/local encrypted payload hash.

### Phase AQR-7: Policy and agent runtime

Deliverables:

- Agent Index.
- Workflow section.
- Policy engine.
- Policy explanation.
- WASM sandbox MVP.
- Audit log.

Acceptance:

- Auto-execute disabled by default.
- Policy can explain allow/deny decisions.
- WASM task runs in workspace-only sandbox.

### Phase AQR-8: Hardware keys and enterprise integrations

Deliverables:

- Hardware key provider abstraction.
- YubiKey/FIDO2 prototype.
- TPM provider later.
- Offline revocation snapshots.

Acceptance:

- Protected section unlock requires hardware-backed proof.
- Missing hardware key blocks execution when required.

---

# Part D — Integration Contract Between AICX and AegisQR

## D1. AICX Outputs for AegisQR

AICX should provide:

```text
archive.aicx
archive.root_hash
archive.chunk_map.cbor
archive.semantic_sidecar.cbor
archive.semantic_sidecar.toon
archive.file_manifest.cbor
archive.profile.json
```

## D2. AegisQR Inputs from AICX

AegisQR should consume:

```text
AICX archive as encrypted payload section
AICX root hash as signed claim
AICX semantic sidecar as encrypted semantic_index section
AICX file manifest as encrypted agent_index section
AICX chunk map for selective restore and future QR delta mode
```

## D3. Shared metadata fields

```yaml
aicx_claim:
  archive_version: AICX1
  archive_profile: qr-max
  archive_root_hash: blake3
  archive_size: int
  semantic_sidecar_hash: blake3
  deterministic: true
```

## D4. Future direct integration

AegisQR can call AICX as:

1. CLI subprocess initially.
2. Python API during prototype.
3. Rust library/bindings later.
4. Stable FFI after format stabilizes.

---

# Part E — Scenario Validation Tests for Agents

Unit tests are not enough. Coding agents must validate full user workflows, failure modes, and enterprise policy behavior.

Each scenario below should be automated as a CLI-level integration test with generated fixtures, deterministic expected outputs, and clear pass/fail criteria.

Recommended layout:

```text
tests/
├── unit/
├── integration/
├── scenarios/
│   ├── s01_basic_roundtrip/
│   ├── s02_qr_airgap/
│   ├── s03_enterprise_policy/
│   └── ...
└── fixtures/
```

---

## E1. AICX Scenario Tests

### Scenario AICX-S01: Basic directory round-trip

**Goal:** Verify current archive behavior remains byte-exact.

**Fixture:**

```text
project/
├── README.md
├── config.json
├── workflow.yml
├── src/main.py
└── bin/random.bin
```

**Steps:**

```bash
aicx pack project --output project.aicx --profile balanced
aicx verify project.aicx
aicx unpack project.aicx --target restored
compare_hash_tree project restored/project
```

**Pass criteria:**

- All files restore byte-identically.
- Relative paths are preserved safely.
- Archive verifies successfully.

---

### Scenario AICX-S02: Path traversal defense

**Goal:** Ensure malicious archive cannot write outside target.

**Fixture:** Build or mutate archive metadata with paths:

```text
../evil.sh
/absolute/path.txt
subdir/../../escape.txt
C:\Windows\system32\bad.txt
```

**Steps:**

```bash
aicx unpack malicious.aicx --target restored
```

**Pass criteria:**

- Extraction fails safely.
- No files are written outside `restored`.
- Error message identifies unsafe path.

---

### Scenario AICX-S03: Corruption detection

**Goal:** Detect tampered compressed block.

**Steps:**

1. Pack archive.
2. Flip one byte in compressed block.
3. Run `aicx verify`.
4. Attempt unpack.

**Pass criteria:**

- `verify` fails.
- unpack refuses or fails safely before writing corrupted output.

---

### Scenario AICX-S04: Deterministic build

**Goal:** Same input produces same archive hash in deterministic mode.

**Steps:**

```bash
aicx pack project --output a.aicx --deterministic --profile qr-max
aicx pack project --output b.aicx --deterministic --profile qr-max
blake3 a.aicx
blake3 b.aicx
```

**Pass criteria:**

- Same root hash.
- Same semantic metadata hash.
- Archive bytes match or canonical root hash matches, depending on timestamp policy.

---

### Scenario AICX-S05: Duplicate-heavy corpus

**Goal:** Prove dedup improves compression.

**Fixture:**

```text
100 repeated config files
10 similar log files with shifted prefixes
5 duplicated binary blobs
```

**Steps:**

```bash
aicx pack corpus --output fixed.aicx --chunker fixed --dedup off
aicx pack corpus --output dedup.aicx --chunker fastcdc --dedup on
```

**Pass criteria:**

- Dedup archive is significantly smaller.
- Both restore byte-identically.
- Dedup table shows reused chunks.

---

### Scenario AICX-S06: Codec tournament profile comparison

**Goal:** Verify profile-specific behavior.

**Fixture:** Mixed files:

- JSON
- YAML
- text logs
- random binary
- already-compressed ZIP/PNG
- source code

**Steps:**

```bash
aicx bench fixture --profiles fast,balanced,qr-max,archive
```

**Pass criteria:**

- Fast profile has fastest compression/decompression.
- QR-max/archive produce smaller output than fast.
- Already-compressed files are skipped or low-effort compressed.
- Report includes codec choices per chunk.

---

### Scenario AICX-S07: Agent semantic query

**Goal:** Agent can inspect archive without full extraction.

**Fixture:** DevOps project with:

```text
.github/workflows/deploy.yml
k8s/deployment.yaml
src/app.py
Dockerfile
openapi.yaml
```

**Steps:**

```bash
aicx pack fixture --output devops.aicx --profile agent
aicx inspect devops.aicx --toon
aicx query devops.aicx "list deployment entrypoints"
aicx query devops.aicx "find Kubernetes deployments"
```

**Pass criteria:**

- Query returns expected files.
- No full unpack required.
- TOON output is agent-readable.

---

### Scenario AICX-S08: Selective extract

**Goal:** Extract only one file or query result.

**Steps:**

```bash
aicx extract devops.aicx src/app.py --target one-file
aicx extract devops.aicx --query "GitHub Actions workflows" --target workflows
```

**Pass criteria:**

- Only requested files are written.
- Hashes match original files.
- Unneeded chunks are not decompressed where possible.

---

### Scenario AICX-S09: Delta update

**Goal:** Transfer only changed content.

**Steps:**

```bash
aicx pack v1 --output v1.aicx --profile qr-max
# Modify 1 small file and add 1 file
aicx delta v1.aicx v2 --output v1_to_v2.aicxd
aicx apply v1.aicx v1_to_v2.aicxd --output rebuilt_v2.aicx
aicx pack v2 --output direct_v2.aicx --profile qr-max
```

**Pass criteria:**

- Delta is much smaller than full v2 archive.
- Rebuilt archive root hash equals direct v2 root hash.

---

### Scenario AICX-S10: Low-memory streaming extraction

**Goal:** Archive extraction works without loading all compressed data into memory.

**Fixture:** Large generated corpus, e.g., 2 GB if test environment allows, otherwise simulated smaller CI fixture.

**Steps:**

```bash
aicx unpack large.aicx --target restored --streaming
```

**Pass criteria:**

- Peak memory stays below configured threshold.
- Output hashes match.

---

## E2. AegisQR Scenario Tests

### Scenario AQR-S01: Pack AICX into AegisQR and restore

**Goal:** Validate end-to-end AICX payload flow.

**Steps:**

```bash
aegisqr pack project --aicx --aicx-profile qr-max --profile personal --passphrase test-pass --out project.aqr
aegisqr verify project.aqr
aegisqr unpack project.aqr --passphrase test-pass --out restored
compare_hash_tree project restored/project
```

**Pass criteria:**

- AICX root hash claim verifies.
- Restored project matches original.
- Wrong passphrase fails.

---

### Scenario AQR-S02: Static QR round-trip

**Goal:** Validate QR export/import.

**Steps:**

```bash
aegisqr export qr project.aqr --out qr-set
aegisqr scan qr-set --out recovered.aqr
aegisqr verify recovered.aqr
aegisqr unpack recovered.aqr --passphrase test-pass --out restored
```

**Pass criteria:**

- QR images reconstruct capsule.
- Restored files match original.
- Duplicate QR images do not break scan.

---

### Scenario AQR-S03: Missing QR chunks with Reed-Solomon recovery

**Goal:** Validate recovery profile.

**Steps:**

```bash
aegisqr pack project --aicx --recovery rugged --passphrase test-pass --out project.aqr
aegisqr export qr project.aqr --out qr-set
remove_random_percent qr-set 20
aegisqr scan qr-set --out recovered.aqr
aegisqr verify recovered.aqr
aegisqr unpack recovered.aqr --passphrase test-pass --out restored
```

**Pass criteria:**

- Recovery succeeds within parity limit.
- Output matches original.

---

### Scenario AQR-S04: Recovery failure beyond threshold

**Goal:** Ensure failed recovery does not produce bad output.

**Steps:**

1. Export rugged QR set.
2. Remove more chunks than allowed.
3. Attempt scan/recover.

**Pass criteria:**

- Recovery fails clearly.
- No partial decrypted payload is emitted.

---

### Scenario AQR-S05: Tampered QR chunk

**Goal:** Detect modified chunk.

**Steps:**

1. Export QR set.
2. Modify one QR payload or decoded packet byte.
3. Scan.

**Pass criteria:**

- CRC or hash detects tampered chunk.
- If recovery can replace it, restore succeeds.
- If not, verify fails.

---

### Scenario AQR-S06: Enterprise signature trust

**Goal:** Validate signer trust store.

**Steps:**

```bash
aegisqr pack project --aicx --profile enterprise-agent --recipient recipient.pub --sign signer.key --out signed.aqr
aegisqr verify signed.aqr --trust-store trust-with-signer
aegisqr verify signed.aqr --trust-store trust-without-signer
```

**Pass criteria:**

- Trusted store verifies.
- Missing signer store rejects.

---

### Scenario AQR-S07: Capsule tampering

**Goal:** Detect tampered metadata, encrypted section, and signature block.

**Steps:**

Run three mutations:

1. Flip bit in public policy block.
2. Flip bit in encrypted payload section.
3. Replace signature block.

**Pass criteria:**

- Each mutation fails verification.
- Error identifies the failed verification stage.

---

### Scenario AQR-S08: Agent index inspect without payload decrypt

**Goal:** Agent can inspect task metadata without decrypting full payload.

**Steps:**

```bash
aegisqr inspect task.aqr
aegisqr inspect task.aqr --unlock-index --key agent-index-key
aegisqr inspect task.aqr --unlock-index --debug-metrics
```

**Pass criteria:**

- Public metadata visible without keys.
- Agent Index visible with index authorization.
- Payload remains encrypted and unread.
- Metrics prove payload section was not decrypted/decompressed.

---

### Scenario AQR-S09: Auto-execute disabled by default

**Goal:** Prevent accidental execution.

**Steps:**

```bash
aegisqr run auto-task.aqr --policy client-default.yml
```

Where `client-default.yml` has:

```yaml
auto_execute_enabled: false
```

**Pass criteria:**

- Execution is denied.
- Explanation says local auto-execute is disabled.
- Payload may be staged only if policy allows staging.

---

### Scenario AQR-S10: Policy-approved WASM execution

**Goal:** Run safe WASM task under policy.

**Fixture:** WASM module writes `diagnostic_report.json` to workspace.

**Steps:**

```bash
aegisqr run wasm-task.aqr --policy enterprise-allow-wasm.yml
```

**Pass criteria:**

- Signature verifies.
- Policy allows runtime.
- WASM runs with workspace-only filesystem.
- Output file exists.
- Audit log includes exit code and output hash.

---

### Scenario AQR-S11: Permission denial

**Goal:** Deny task requesting excessive permissions.

**Fixture:** Capsule requests unrestricted network or host filesystem.

**Steps:**

```bash
aegisqr run risky-task.aqr --policy enterprise-medium.yml
```

**Pass criteria:**

- Execution denied before payload execution.
- Policy explanation lists denied permissions.

---

### Scenario AQR-S12: Native executable quarantine

**Goal:** Native executable never runs unless high-trust policy allows it.

**Steps:**

```bash
aegisqr unpack native-task.aqr --out restored
aegisqr run native-task.aqr --policy default.yml
aegisqr run native-task.aqr --policy enterprise-high-trust-native.yml
```

**Pass criteria:**

- Unpack places executable in quarantine/staging.
- Default policy denies execution.
- High-trust policy may execute only in configured sandbox and records audit log.

---

### Scenario AQR-S13: Animated QR capture

**Goal:** Validate animated transfer.

**Steps:**

```bash
aegisqr export animated capsule.aqr --fps 6 --out transfer.webp
aegisqr scan transfer.webp --out recovered.aqr
```

**Pass criteria:**

- Frames decode into complete capsule.
- Repeated manifest frames are handled.
- Missing/duplicate frame behavior is robust.

---

### Scenario AQR-S14: PDF contact sheet print simulation

**Goal:** Validate print-oriented export.

**Steps:**

```bash
aegisqr export pdf capsule.aqr --out contact_sheet.pdf
render_pdf_to_images contact_sheet.pdf rendered-pages
aegisqr scan rendered-pages --out recovered.aqr
```

**Pass criteria:**

- Rendered PDF pages scan successfully.
- Labels and chunk numbers match manifest.

---

### Scenario AQR-S15: Bootstrap QR large payload

**Goal:** QR bootstraps trust while payload transfers separately.

**Steps:**

```bash
aegisqr export bootstrap large.aqr --payload-file large.aqr.payload --out bootstrap.png
aegisqr import bootstrap.png --payload-file large.aqr.payload --out recovered.aqr
aegisqr verify recovered.aqr
```

**Pass criteria:**

- Bootstrap QR contains signed manifest/hash.
- Payload hash must match.
- Wrong payload is rejected.

---

### Scenario AQR-S16: Hardware key required but absent

**Goal:** Enterprise hardware-key enforcement.

**Steps:**

```bash
aegisqr unpack hardware-protected.aqr --out restored
```

With no hardware key present.

**Pass criteria:**

- Protected sections remain locked.
- Clear error says hardware key required.
- No plaintext output emitted.

---

### Scenario AQR-S17: Offline trust store and revocation

**Goal:** Work offline but reject revoked signer.

**Steps:**

1. Build signed capsule with signer A.
2. Create offline trust store that trusts signer A.
3. Verify succeeds.
4. Add signer A to revocation snapshot.
5. Verify again.

**Pass criteria:**

- Verification succeeds before revocation.
- Verification fails after revocation.
- No network is required.

---

## E3. Cross-Project Scenario Tests

### Scenario X-S01: AICX QR-max improves AegisQR QR count

**Goal:** Prove AICX profile reduces QR transport size.

**Steps:**

```bash
aegisqr pack corpus --raw --out raw.aqr
aegisqr pack corpus --aicx --aicx-profile qr-max --out aicx.aqr
aegisqr estimate-qr raw.aqr
aegisqr estimate-qr aicx.aqr
```

**Pass criteria:**

- AICX-based capsule requires fewer QR chunks for compressible corpus.
- Restoration matches original.

---

### Scenario X-S02: Agent inspects AICX sidecar inside AegisQR

**Goal:** Validate agent-readable metadata path.

**Steps:**

```bash
aegisqr inspect project.aqr --unlock-index --toon
```

**Pass criteria:**

- Agent sees AICX-derived summaries, entrypoints, file map, and risk hints.
- Full AICX payload remains encrypted.

---

### Scenario X-S03: Delta update over QR

**Goal:** Use AICX delta to minimize AegisQR transfer.

**Steps:**

```bash
aicx pack v1 --output v1.aicx --profile qr-max
aicx delta v1.aicx v2 --output v1_to_v2.aicxd
aegisqr pack v1_to_v2.aicxd --profile airgap --out delta.aqr
aegisqr export qr delta.aqr --out qr-delta
# On target
aegisqr scan qr-delta --out recovered-delta.aqr
aegisqr unpack recovered-delta.aqr --out delta-restored
aicx apply v1.aicx delta-restored/v1_to_v2.aicxd --output rebuilt_v2.aicx
```

**Pass criteria:**

- Delta QR set is much smaller than full v2 QR set.
- Rebuilt v2 archive root hash matches direct v2 archive.

---

# Part F — Testing Strategy Beyond Scenarios

## F1. Unit tests

Cover every module:

- chunking
- classification
- transforms
- codec wrappers
- selector scoring
- container metadata
- path safety
- BLAKE3/Merkle
- QR packet encode/decode
- crypto section encryption
- signature verification
- policy decisions

## F2. Property tests

Use generated random fixtures:

- random bytes
- random directory trees
- random file names
- random chunk boundaries
- random duplicated chunks
- random corruption

Properties:

- pack/unpack is byte-exact
- deterministic mode is stable
- corrupted data fails verification
- unsafe paths never extract outside target
- no panic on malformed archives

## F3. Fuzz tests

Fuzz inputs:

- AICX metadata parser
- AICX chunk table parser
- AegisQR capsule parser
- QR packet parser
- policy parser
- TOON/JSON/CBOR importers

## F4. Benchmark tests

Track:

- compression ratio
- pack time
- unpack time
- memory usage
- QR chunk count
- scan recovery time
- agent inspect time without payload decrypt

Benchmark corpora:

- source repo
- DevOps YAML repo
- logs
- binary files
- mixed media
- duplicated data
- already compressed data

---

# Part G — Security Requirements

## G1. AICX security requirements

- Always validate metadata before extraction.
- Reject unsafe paths.
- Reject unknown codecs unless explicitly allowed.
- Verify chunk hashes before writing output.
- Verify Merkle root.
- Do not execute anything.
- Do not follow symlinks during extraction unless safe mode explicitly allows and validates them.
- Do not overwrite existing files unless configured.

## G2. AegisQR security requirements

- Auto-execute disabled by default.
- Enterprise execution requires trusted signature.
- All encrypted sections use AEAD.
- Section associated data prevents swapping.
- Private keys are never exported.
- Hardware keys supported for protected sections.
- Runtime sandbox required for execution.
- Native execution disabled unless high-trust policy allows it.
- Audit logs must be signed or hash-chained.

---

# Part H — Suggested Repositories

```text
staics-secure-formats/
├── aicx
├── aegisqr
├── aegis-agent-sdk
├── aegis-mobile-scanner
└── specs
```

Or:

```text
aegis-labs/
├── aicx
├── aegisqr
├── aegis-runtime
└── aegis-specs
```

---

# Part I — Immediate Next Tasks for Coding Agents

## I1. Current AICX repo tasks

1. Add `tests/` with basic pack/unpack fixtures.
2. Add safe path validation in `container.py`.
3. Add byte-exact round-trip scenario test.
4. Add archive magic/version.
5. Add chunk/file BLAKE3 hashes.
6. Add `aicx verify` CLI command.
7. Change JSON canonicalization to sidecar-only or make it byte-exact reversible.
8. Add `aicx inspect` command.
9. Add deterministic file ordering.
10. Add scenario test runner.

## I2. New AegisQR repo tasks

1. Create Rust workspace or Python prototype if speed of experimentation is preferred.
2. Define `.aqr` capsule structs.
3. Implement public header and section table.
4. Implement passphrase encryption with Argon2id + XChaCha20-Poly1305.
5. Implement Ed25519 signing.
6. Implement static QR export/import.
7. Implement AICX payload import.
8. Implement verify/unpack.
9. Implement Reed-Solomon recovery.
10. Implement policy engine and disabled-by-default auto-execute.

---

# Part J — Definition of Done

## AICX v1 is done when:

- It restores files byte-identically.
- It validates archive integrity with BLAKE3/Merkle root.
- It supports deterministic builds.
- It supports adaptive compression profiles.
- It supports content-defined chunking and deduplication.
- It supports semantic sidecar and TOON export.
- It supports selective extract and query.
- It has scenario tests for round-trip, corruption, dedup, query, delta, and streaming.
- It exposes stable outputs for AegisQR: archive, root hash, sidecar, chunk map.

## AegisQR v1 is done when:

- It can encrypt/sign an AICX archive into `.aqr`.
- It can export/import static QR sets.
- It can restore via passphrase or recipient key.
- It verifies signatures and trust policy.
- It supports Reed-Solomon recovery.
- It supports animated QR, spritesheet, and PDF export.
- It exposes Agent Index inspection without full payload decrypt.
- It refuses auto-execute by default.
- It can run approved WASM workflows under explicit enterprise policy.
- It has scenario tests for QR loss, tampering, policy denial, trusted execution, PDF/animated transfer, and bootstrap transfer.

---

# Final Direction

AICX should become the AI-native compression and semantic archive engine.

AegisQR should become the secure encrypted signed recoverable QR/air-gap/agent capsule system.

Together, they form a future-ready secure agent transport stack:

```text
AICX makes the payload smaller, smarter, searchable, deterministic, and selectively retrievable.
AegisQR makes that payload encrypted, signed, recoverable, policy-gated, QR-transferable, and enterprise executable.
```
