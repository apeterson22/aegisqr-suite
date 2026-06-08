# Antigravity Master Context: AICX + AegisQR

## Project structure

This root project contains two separate repositories and one cross-repo enterprise scenario layer:

```text
<project-root>/
  AegisQR/              # Secure encrypted/signed capsule + QR transport tool
  aicx/                 # Adaptive Intelligent Compression eXchange archive tool
  enterprise-scenarios/ # Black-box end-to-end scenario tests across both tools
```

## Project relationship

AICX and AegisQR are separate projects with a loose contract-based integration.

- **AICX** creates deterministic, inspectable, adaptive-compressed archives and sidecar metadata.
- **AegisQR** wraps payloads, including `.aicx` archives, into secure capsules, signed retail QR links, and QR packet transports.
- **Enterprise scenario tests** prove the two tools work together using real CLI binaries.

AegisQR must not compile against or directly depend on `aicx-core`. Integration happens through files, CLI contracts, sidecars, digests, and schema validation.

## Core architecture decision

Use the following integration contract:

```bash
aicx pack ./fixtures/retail_catalog \
  --profile retail-knowledge-pack \
  --out ./tmp/catalog.aicx \
  --sidecar ./tmp/catalog.sidecar.json

aegisqr pack ./tmp/catalog.aicx \
  --aicx-sidecar ./tmp/catalog.sidecar.json \
  --out ./tmp/catalog.aqr \
  --aicx-strict
```

## Security defaults

The system must be secure by default:

- No QR scan may execute code.
- No decrypt operation may execute code.
- No restore/stage operation may execute code.
- Auto-execute must remain disabled by default.
- Unknown signers fail in strict/enterprise mode.
- Digest mismatches fail closed in strict mode.
- Retail QR payloads must be signed if treated as trusted.
- Customer-facing QR codes must be HTTPS universal links, not raw JSON/CBOR.

## Retail QR decision

Customer shelf-label QR codes must use signed HTTPS universal links:

```text
https://aegisqr.app/qr/product?p=<base64url_signed_payload>
```

The payload is:

```text
p = base64url(cbor(SignedRetailPayload))
```

The signed payload contains minimal non-sensitive routing context only. Full product knowledge, videos, documents, prompts, and AegisAI context belong in backend services, app cache, or AICX knowledge packs.

## Tooling installed in the environment

The development environment is expected to have:

- Google Antigravity launched at the root workspace.
- Codex CLI installed and configured.
- GitHub Copilot CLI installed and configured.
- Local Llama-family models available through Ollama.
- Rust toolchain available for both repos.
- Python/pytest available for the enterprise scenario harness.

## Orchestration principle

Use Antigravity as the main fleet/orchestration layer.

Use Codex CLI, Copilot CLI, and Ollama as specialized workers:

- Codex CLI: targeted implementation, refactoring, patch generation, test writing.
- Copilot CLI: GitHub-native help, issue/PR summaries, CI failure explanation, code review suggestions.
- Ollama: private/local summarization, large-context notes, offline reasoning, task decomposition.

Do not let multiple agents freely edit the same branch at the same time. Use isolated tasks, branches, and handoff files.
