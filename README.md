# AegisQR Suite: Unified Enterprise Security & AI Data Exchange

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Rust](https://img.shields.io/badge/Rust-1.82+-orange.svg)](https://www.rust-lang.org/)
[![Tests](https://img.shields.io/badge/tests-43%20passing-green.svg)](.)

AegisQR Suite is the productized distribution package that unifies **AegisQR** (offline-first signed QR deep-linking and encrypted capsule format) and **AICX** (adaptive intelligent compression and deterministic AI knowledge packaging).

This suite provides a comprehensive, CLI-first, air-gapped cryptographic trust anchor for securely packaging, verifying, transferring, and auditing AI model artifacts, agent sessions, configurations, and autonomous AI agent tasks.

---

## 📖 Table of Contents

1. [What Is AegisQR Suite?](#what-is-aegisqr-suite)
2. [Repository Architecture](#repository-architecture)
3. [Core Security Model](#core-security-model)
4. [Installation](#installation)
5. [Quick Start](#quick-start)
6. [CLI Reference](#cli-reference)
7. [Use Cases](#use-cases)
8. [Integration with Enterprise AI Gateways & Agent Swarms](#integration-with-enterprise-ai-gateways--agent-swarms)
9. [Enterprise Licensing](#enterprise-licensing)
10. [Development](#development)
11. [Troubleshooting](#troubleshooting)

---

## What Is AegisQR Suite?

AegisQR Suite is an **offline-first, zero-trust security platform** for the AI age. It provides mathematically auditable data integrity, encrypted transport, and cryptographic role-based access control — all without any network connectivity or phone-home telemetry.

### The Three Layers

| Layer | Project | Language | Purpose |
|-------|---------|----------|---------|
| **Capsule Security** | AegisQR | Rust | Encrypted (XChaCha20-Poly1305), signed (Ed25519), compressed (.aqr capsules) |
| **Compression & Packaging** | AICX | Rust + Python | Deterministic archives with BLAKE3 manifests and AegisAI sidecars |
| **Unified Distribution** | aegisqr-suite | Shell + CBOR | Installer, licensing, integration tests, QR transport |

### Core Capabilities

- **Encrypted Capsules** — XChaCha20-Poly1305 AEAD with Argon2id key derivation
- **Digital Signatures** — Ed25519 covering header, policy, payload hash, chunk table
- **Deterministic Archives** — BLAKE3-verifiable AICX packaging with compression
- **QR Air-Gap Transport** — Split capsules into scannable QR packet streams
- **AegisAI Sidecar Autodiscovery** — Risk classification before decryption (fail-closed)
- **Cross-Platform** — Linux (x86_64, ARM64), macOS, Windows via WSL
- **Zero Telemetry** — 100% offline operation, no phone-home, no tracking

---

## Repository Architecture

```
aegisqr-suite/
├── aicx/                          # AICX — Adaptive Intelligent Compression eXchange
│   ├── crates/
│   │   ├── aicx-core/             # Archive engine: pack, unpack, verify, digest
│   │   └── aicx-cli/              # Rust CLI binary
│   ├── bindings/
│   │   └── python/                # PyO3 native bindings (maturin)
│   └── aicx/                      # Python compatibility shim
│
├── AegisQR/                       # AegisQR — Encrypted Capsule Format
│   ├── crates/
│   │   ├── aegisqr-core/          # Core: encrypt, sign, pack, verify, QR
│   │   ├── aegisqr-crypto/        # Cryptographic primitives
│   │   ├── aegisqr-cli/           # Rust CLI binary
│   │   ├── aegisqr-agent/         # AegisAI sidecar + provenance
│   │   ├── aegisqr-audit/         # Audit trail + approval tokens
│   │   ├── aegisqr-policy/        # Enterprise policy enforcement
│   │   ├── aegisqr-qr/            # QR packet encoding/decoding
│   │   ├── aegisqr-recovery/      # Reed-Solomon recovery
│   │   └── aegisqr-encoding/      # CBOR serialization
│   └── tests/                     # Integration + property tests
│
├── scripts/
│   ├── install.sh                 # Unified installer
│   ├── verify-install.sh          # Post-install sanity check
│   └── uninstall.sh               # Clean removal
│
├── docs/
│   ├── integration/               # Enterprise integration guides
│   └── stage2/                    # Productization guides
│
├── enterprise-scenarios/          # Black-box integration tests
├── LICENSE                        # Apache 2.0
└── README.md                      # This file
```

---

## Core Security Model

### Cryptographic Primitives

| Operation | Algorithm | Purpose |
|-----------|-----------|---------|
| Encryption | XChaCha20-Poly1305 | Authenticated encryption of capsule payloads |
| Key Derivation | Argon2id | Passphrase → encryption key (memory-hard) |
| Signing | Ed25519 | Capsule integrity + sender authentication |
| Hashing | BLAKE3 | Content addressing, manifest digests |
| Compression | zstd (levels 1-9) | Configurable compression before encryption |

### Fail-Closed Defaults

Every AegisQR capsule enforces these defaults immutably:

- `auto_execute_default: false` — Payloads are NEVER auto-executed
- `requires_signature: true` — Every capsule must be signed
- `requires_policy: true` — Every capsule carries an embedded policy block
- `quarantine_executables: true` — `.sh`, `.py`, `.exe`, `.dll`, etc. are quarantined on restore
- Path traversal and symlink attacks are blocked at restore time
- `native_execution_allowed: false` — Requires sandbox/container for execution

### Capsule Format (AQR1)

```
┌─────────────────────────────────────────────┐
│  Public Header (plaintext, inspectable)     │
│  magic: "AQR1" | version | bundle_id        │
│  payload_type | chunk_count | encrypted     │
│  auto_execute_default: false                │
├─────────────────────────────────────────────┤
│  Section Table (encrypted sections map)     │
├─────────────────────────────────────────────┤
│  Policy Block (ClientPolicy)                │
│  trusted_signers | allowed_runtimes         │
│  max_risk_level | quarantine_executables    │
├─────────────────────────────────────────────┤
│  Agent Index (AegisAI sidecar metadata)     │
│  risk_level | entrypoint_candidate          │
│  aicx_sidecar | query_hints                 │
├─────────────────────────────────────────────┤
│  Payload Section (encrypted + compressed)   │
│  salt | nonce | ciphertext                  │
│  kdf: argon2id | cipher: xchacha20poly1305  │
├─────────────────────────────────────────────┤
│  Signature Block (Ed25519)                  │
│  signer_id | public_key | signature         │
├─────────────────────────────────────────────┤
│  Chunk Table (per-chunk integrity hashes)   │
├─────────────────────────────────────────────┤
│  Audit Log (append-only)                    │
│  Approval Tokens (signed endorsements)      │
└─────────────────────────────────────────────┘
```

---

## Installation

### Prerequisites

- **Rust** 1.82+ (for building from source): `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`
- **Python** 3.10+ (for AICX Python bindings)
- **maturin** (for Python extension): `pip install maturin`

### Option 1: Unified Installer (Recommended)

```bash
# Clone the suite
git clone https://github.com/apeterson22/aegisqr-suite.git
cd aegisqr-suite

# Run the unified installer (auto-detects permissions)
./scripts/install.sh

# Verify installation
./scripts/verify-install.sh
```

The installer places binaries in `~/.local/bin/` (or `/usr/local/bin/` with root):

```bash
which aicx-cli    # → ~/.local/bin/aicx-cli
which aegisqr-cli # → ~/.local/bin/aegisqr-cli
```

### Option 2: Build from Source

```bash
# Build AICX CLI
cd aicx && cargo install --path crates/aicx-cli

# Build AegisQR CLI
cd AegisQR && cargo install --path crates/aegisqr-cli

# Build Python bindings (optional)
cd aicx/bindings/python && maturin develop
```

### Option 3: Docker

```bash
docker build -t aegisqr-suite -f Dockerfile .
docker run --rm aegisqr-suite aicx-cli --help
docker run --rm aegisqr-suite aegisqr-cli --help
```

### Uninstall

```bash
cd aegisqr-suite && ./scripts/uninstall.sh
```

---

## Quick Start

### Scenario 1: Secure File Packaging

```bash
# Create a test file
echo "Sensitive configuration data" > config.txt

# Package with AICX (deterministic archive)
aicx pack config.txt --out config.aicx --hash blake3
aicx inspect config.aicx

# Seal with AegisQR (encrypted + signed capsule)
echo "my-secure-passphrase" | aegisqr pack config.txt \
  --out config.aqr \
  --passphrase-stdin

# Inspect the capsule (no passphrase needed for public header)
aegisqr inspect config.aqr

# Verify signature and integrity
aegisqr verify config.aqr

# Decrypt and restore
aegisqr unpack config.aqr --out restored/ --passphrase "my-secure-passphrase"
cat restored/config.txt
```

### Scenario 2: AICX + AegisQR Interop (AI Knowledge Pack)

```bash
# 1. Package a directory into deterministic AICX archive
aicx pack ./my_catalog_directory \
  --profile retail-knowledge-pack \
  --out catalog.aicx \
  --hash blake3

# 2. Inspect the archive metadata and AegisAI sidecar
aicx inspect catalog.aicx

# 3. Seal inside an AegisQR encrypted capsule
echo "catalog-passphrase" | aegisqr pack catalog.aicx \
  --out catalog.aqr \
  --passphrase-stdin \
  --aicx

# 4. Transfer the capsule (file copy, USB, QR codes, etc.)

# 5. On the receiving end: verify and restore
aegisqr verify catalog.aqr
aegisqr unpack catalog.aqr --out received/ --passphrase "catalog-passphrase"
```

### Scenario 3: Air-Gapped QR Transfer

```bash
# 1. Split capsule into QR-scannable packets
aegisqr export qr catalog.aqr \
  --out qr_packets/ \
  --packet-size 512 \
  --png

# 2. Print or display QR packets
ls qr_packets/
# → packet-0000.png, packet-0001.png, ... packet-0009.png

# 3. On receiving end: scan/stream QR codes and reassemble
aegisqr import qr qr_packets/ --out rebuilt.aqr

# 4. Verify bit-for-bit integrity
sha256sum catalog.aqr rebuilt.aqr
# → d8a67e62...  catalog.aqr
# → d8a67e62...  rebuilt.aqr  ← MATCH

# 5. Decrypt and use
aegisqr unpack rebuilt.aqr --out final/ --passphrase "catalog-passphrase"
```

### Scenario 4: Signed Retail URL (Shelf-Label Trust)

```bash
# Create a signed shelf URL for a product SKU
aegisqr pack-retail \
  --retailer-id "aegisqr" \
  --sku "1002345" \
  --store-id "store-0452" \
  --role "associate" \
  --privkey "0707070707070707070707070707070707070707070707070707070707070707" \
  --kid "key-1" \
  --out associate_url.txt

# Verify without associate credentials → Access Denied (fail-closed)
aegisqr verify-retail --url-file associate_url.txt --pubkey <PUBKEY> --kid key-1

# Verify with associate authentication → Success
aegisqr verify-retail --url-file associate_url.txt --pubkey <PUBKEY> --kid key-1 --authenticated-associate
```

---

## CLI Reference

### AICX CLI

```bash
# Pack files into deterministic archive
aicx pack <paths...> --out <archive.aicx> [--profile <profile>] [--hash blake3]

# Inspect archive metadata and sidecar
aicx inspect <archive.aicx>

# Verify archive integrity
aicx verify <archive.aicx>

# Extract archive contents
aicx unpack <archive.aicx> --out <directory> [--no-overwrite]

# Get deterministic digest (hash-only, no extraction)
aicx digest <archive.aicx>

# Generate compliance report
aicx report <archive.aicx>
```

### AegisQR CLI

```bash
# Pack a file into encrypted capsule
aegisqr pack <input> --out <capsule.aqr> --passphrase <phrase>
aegisqr pack <input> --out <capsule.aqr> --passphrase-stdin  # read from stdin

# Pack with AICX sidecar autodiscovery
aegisqr pack <input.aicx> --out <capsule.aqr> --passphrase-stdin --aicx

# Inspect capsule public header (no passphrase needed)
aegisqr inspect <capsule.aqr>

# Verify capsule signature and integrity
aegisqr verify <capsule.aqr>

# Decrypt and unpack capsule
aegisqr unpack <capsule.aqr> --out <directory> --passphrase <phrase>

# Export to QR packets
aegisqr export qr <capsule.aqr> --out <directory> --packet-size 512 [--png]

# Import from QR packets
aegisqr import qr <directory> --out <capsule.aqr>

# Sign a retail URL
aegisqr pack-retail --retailer-id <id> --sku <sku> --store-id <store> \
  --role <role> --privkey <key> --kid <kid> --out <file>

# Verify a retail URL
aegisqr verify-retail --url-file <file> --pubkey <key> --kid <kid> [--authenticated-associate]

# License management
aegisqr license install <license.aqlic>
aegisqr license status --json
aegisqr license show --json
```

---

## Use Cases

### When to Use AegisQR Suite

| Use Case | Solution | Commands |
|----------|----------|----------|
| **AI Model Distribution** | Pack model artifacts into signed, encrypted capsules for edge deployment | `aicx pack` → `aegisqr pack` → `aegisqr verify` → `aegisqr unpack` |
| **Air-Gapped Data Transfer** | Split capsules into QR packets for camera-scan transport | `aegisqr export qr` → scan → `aegisqr import qr` |
| **Session Backup/Restore** | Encrypt and sign agent session state for cross-provider portability | `aicx pack` → `aegisqr pack` → transfer → `aegisqr unpack` |
| **Compliance Audit Trail** | Package audit logs with Ed25519 signatures for tamper evidence | `aegisqr pack` with audit sidecar |
| **Secure Config Delivery** | Encrypt configuration files for specific recipient roles | `aegisqr pack` with role-gated policy |
| **Dataset Integrity** | Deterministic BLAKE3-verifiable packaging for RAG pipelines | `aicx pack` → `aicx verify` → `aicx digest` |
| **Shelf-Label Security** | Signed QR URLs that gate associate-only content behind SSO | `aegisqr pack-retail` → `aegisqr verify-retail` |
| **Firmware Updates** | Encrypted, signed firmware capsules for offline devices | `aegisqr pack` → QR export → scan → `aegisqr unpack` |

### When NOT to Use AegisQR Suite

- Real-time or streaming data (AegisQR is a batch capsule format)
- Situations requiring automatic payload execution (auto-execute is always disabled)
- Simple file compression without security requirements (use `aicx` alone)
- Network-connected environments where TLS is sufficient (use HTTPS + mTLS)

---

## Integration with Enterprise AI Gateways & Agent Swarms

AegisQR Suite provides enterprise-grade cryptographic security, offline data transport, and tamper-evident packaging for autonomous AI agent gateways and multi-agent swarms.

### Integration Points

| Capability | AI Gateway Component | AegisQR Role |
|------------|---------------------|--------------|
| **Model Artifact Distribution** | Model Weights & LoRA Adapters | Pack, sign, and verify model weights for edge deployment |
| **Context Compression** | Agent Memory Archiver | AICX deterministic compression for session transcripts & trajectories |
| **Cross-Provider Session Backup** | Multi-Provider Session Memory | Encrypted capsule backup/restore across provider switches |
| **Air-Gapped Agent Updates** | Disconnected Node Synchronization | QR packet stream delivery to offline/air-gapped environments |
| **Audit Trail & Provenance** | Immutable Audit Engine | Signed, tamper-evident audit log packaging and approval tokens |
| **Model Context Protocol (MCP)** | JSON-RPC 2.0 stdio Server | 15 autonomous tools for verification, packing, and custody transfer |

### Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│               Enterprise AI Agent Gateway               │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Memory & RAG │  │ Cross-Provider│  │ Tool Quota   │  │
│  │ Extensions   │  │ Session Store│  │ & Policy Mgr │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         │                  │                  │         │
│         └──────────────────┼──────────────────┘         │
│                            │                            │
│                   ┌────────┴────────┐                   │
│                   │  AegisQR / MCP  │                   │
│                   │  Integration    │                   │
│                   │  Layer          │                   │
│                   └────────┬────────┘                   │
│                            │                            │
│              ┌─────────────┼─────────────┐              │
│              │             │             │              │
│              v             v             v              │
│       ┌──────────┐  ┌──────────┐  ┌──────────┐        │
│       │ aegisqr  │  │  aicx    │  │ audit    │        │
│       │ CLI      │  │  CLI     │  │ packager │        │
│       └──────────┘  └──────────┘  └──────────┘        │
│              │             │             │              │
│              v             v             v              │
│       .aqr capsules   .aicx archives  Audit logs       │
│       QR packets      Compressed mem  Approval tokens  │
└─────────────────────────────────────────────────────────┘
              │                    │
              v                    v
       Edge Devices          Local Storage
       (Jetson Orin,         (~/.aegisqr/vault/)
        Air-gapped)
```

### Installation for Enterprise Gateways

```bash
# 1. Install AegisQR Suite binaries
cd /path/to/aegisqr-suite && ./scripts/install.sh

# 2. Verify
aegisqr-cli --help
aicx-cli --help

# 3. Configure Model Context Protocol (MCP) in your agent environment
# Add to your agent configuration:
# "aegisqr": {
#   "command": "aegisqr-mcp"
# }
```

---

## Enterprise Licensing

AegisQR Suite operates on an **offline-first cryptographic licensing model** (`.aqlic` signed JSON) — no phone-home, no telemetry.

### License Management

```bash
# Install a license (verified before copy)
aegisqr license install ./my_license.aqlic

# Check validity
aegisqr license status --json

# View full details
aegisqr license show --json
```

### Config Directories

| Path | Purpose |
|------|---------|
| `/etc/aegisqr/license.aqlic` | Global license |
| `~/.config/aegisqr/license.aqlic` | User license (portable) |
| `/etc/aegisqr/trusted_keys.d/` | Rotated public keys |

---

## Development

### Build & Test

```bash
# Build everything
cd aicx && cargo build --workspace
cd AegisQR && cargo build --workspace

# Run all tests
cd aicx && cargo test --workspace        # 43 tests
cd AegisQR && cargo test --workspace     # integration tests

# Build Python bindings
cd aicx/bindings/python && maturin develop

# Run Python tests
cd aicx && python -m pytest
```

### Project Structure

- **`aicx/crates/aicx-core/`** — Archive engine (pack, unpack, verify, digest, sidecar)
- **`aicx/crates/aicx-cli/`** — Rust CLI binary
- **`aicx/bindings/python/`** — PyO3 native bindings
- **`AegisQR/crates/aegisqr-core/`** — Core capsule format (encrypt, sign, QR)
- **`AegisQR/crates/aegisqr-cli/`** — Rust CLI binary
- **`AegisQR/crates/aegisqr-agent/`** — AegisAI sidecar + provenance tracking
- **`AegisQR/crates/aegisqr-audit/`** — Audit trail + approval tokens
- **`AegisQR/crates/aegisqr-policy/`** — Enterprise policy enforcement

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes with tests
4. Run `cargo test --workspace` and `cargo clippy --workspace`
5. Submit a pull request

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `command not found: aicx-cli` | Run `./scripts/install.sh` or add `~/.local/bin` to PATH |
| `command not found: aegisqr-cli` | Same as above |
| `argon2 failure` | Check passphrase length (min 8 chars recommended) |
| `decryption failure` | Wrong passphrase or corrupted capsule |
| `signature verification failed` | Capsule was tampered with or wrong public key |
| `AICX sidecar manifest_hash mismatch` | Archive was modified after sidecar generation |
| QR packets fail to reassemble | Missing packets — check packet count matches total |

### Getting Help

```bash
# CLI help
aicx-cli --help
aegisqr-cli --help

# Verbose output
aegisqr pack --verbose input.txt --out capsule.aqr --passphrase "test"

# Debug mode
RUST_LOG=debug aegisqr verify capsule.aqr
```

---

## License

Apache 2.0 — See [LICENSE](LICENSE) for details.

## Mission Statement

In the AI age, the primary consumers of data are no longer human eyes — they are autonomous AI agents, ML models, and automated pipelines processing trillions of records across untrusted network nodes. AegisQR Suite establishes **absolute cryptographic certainty and zero-trust boundaries** for secure information sharing:

1. **Total Operational Privacy** — 100% offline verification, no telemetry
2. **Immutable Traceability** — BLAKE3 catalogs + AegisAI sidecars for audit
3. **Fail-Closed Default** — Role-gating, executable quarantine, mathematical enforcement
