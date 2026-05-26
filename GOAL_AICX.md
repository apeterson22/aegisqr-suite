# Goal Area 2: AICX

## Primary goal

Build AICX into a deterministic, adaptive, inspectable, enterprise-grade archive and compression system that can create retail knowledge packs, sidecar metadata, SKU/UPC indexes, ScoutAI context, digest metadata, and safe selective extraction workflows.

## Scope

AICX owns:

- `.aicx` archive format.
- Adaptive compression profiles.
- Deterministic archive creation.
- Sidecar metadata export.
- Archive inspection without full extraction.
- Retail knowledge pack profile.
- SKU/UPC/category indexes.
- ScoutAI context metadata.
- Safe extraction and path traversal protection.
- AegisQR handoff metadata.

## Required CLI capabilities

```bash
aicx pack ./fixtures/retail_catalog \
  --profile retail-knowledge-pack \
  --out ./tmp/catalog.aicx \
  --sidecar ./tmp/catalog.sidecar.json

aicx inspect ./tmp/catalog.aicx --json

aicx verify ./tmp/catalog.aicx

aicx list ./tmp/catalog.aicx

aicx extract ./tmp/catalog.aicx \
  --path products/dog-food.json \
  --out ./tmp/extracted/
```

## Sidecar requirements

AICX must export sidecar metadata that AegisQR can ingest without linking to AICX code.

Sidecar should include:

- schema version
- archive digest
- manifest digest
- sidecar digest
- digest algorithms
- compression profile
- risk hints
- entrypoint candidates
- query hints
- SKU/UPC index metadata
- ScoutAI context metadata
- recommended AegisQR profile
- archive inspection envelope or raw sidecar compatibility mode

Digest concepts must remain distinct:

```text
archive_digest  = hash of complete .aicx archive file
manifest_digest = hash of AICX manifest section
sidecar_digest  = hash of sidecar metadata
```

## Retail knowledge pack requirements

AICX must support a `retail-knowledge-pack` profile for packaging:

- product catalog data
- SKU/UPC mappings
- product category data
- SDS/safety documents
- product training content
- ScoutAI prompt/context files
- planogram references
- media metadata, not video blobs unless explicitly requested

The sidecar must allow agents to inspect useful metadata without extracting the full archive.

## Compression requirements

AICX should support adaptive compression while preserving deterministic output where required.

The implementation should support:

- streaming reads/writes
- bounded memory
- content classification
- per-chunk compression strategy
- safe no-compression rules for already-compressed or sensitive data
- future content-defined chunking interface
- large-file handling

## Security requirements

AICX must protect against:

- path traversal during extraction
- malformed archive headers
- tampered chunks
- digest mismatches
- unsafe symlink restoration
- decompression bombs
- excessive memory growth

## Definition of done

AICX goal is complete when:

- `cargo fmt --check` passes.
- `cargo clippy --workspace --all-targets -- -D warnings` passes.
- `cargo test --workspace` passes.
- Archive creation is deterministic where profile requires it.
- Sidecar generation works.
- Archive inspection works without full extraction.
- Retail knowledge pack profile works.
- SKU/UPC index metadata is present.
- ScoutAI context metadata is present.
- Archive verification rejects tampering.
- Selective extraction works safely.
- Path traversal is blocked.
- AegisQR handoff metadata validates.
