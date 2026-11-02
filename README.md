# AegisQR Suite: Universal Physical-to-Digital Infrastructure & Secure AI Exchange

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Rust](https://img.shields.io/badge/Rust-1.82+-orange.svg)](https://www.rust-lang.org/)
[![Scenarios](https://img.shields.io/badge/Scenarios-22%2F22%20Passing-brightgreen.svg)](enterprise-scenarios/)
[![GS1 2027](https://img.shields.io/badge/GS1%20Sunrise-2027%20Compliant-00f0ff.svg)](docs/RETAIL_INTEGRATION_GUIDE.md)
[![MCP](https://img.shields.io/badge/MCP-15%20Swarm%20Tools-purple.svg)](AegisQR/crates/aegisqr-mcp/)
[![PQC](https://img.shields.io/badge/Post--Quantum-ML--DSA--65%20%7C%20Dilithium3-gold.svg)](AegisQR/crates/aegisqr-crypto/)

**AegisQR Suite** is the production-hardened, offline-first security infrastructure unifying **AegisQR** (cryptographic GS1 Digital Link 2027, ESL radio packets, encrypted capsules, and optical air-gap transport) with **AICX** (adaptive intelligent compression and deterministic AI knowledge packaging).

It transitions the physical-to-digital world from dumb, insecure 1D barcodes into tamper-evident, dual-persona cryptographic 2D interfaces—ready for major brick-and-mortar + online retailers, autonomous logistics swarms, and third-party AI agent harnesses.

---

## 📖 Table of Contents

1. [Executive Summary & Core Paradigm Shift](#executive-summary--core-paradigm-shift)
2. [Repository Architecture](#repository-architecture)
3. [Zero-Trust Security & Cryptographic Model](#zero-trust-security--cryptographic-model)
4. [Installation & Setup](#installation--setup)
5. [Quick Start](#quick-start)
6. [CLI Command Reference](#cli-command-reference)
7. [Omnichannel Retailer Deployment Guide](#omnichannel-retailer-deployment-guide)
8. [Third-Party Agent Harness & Multi-Agent Swarm Support](#third-party-agent-harness--multi-agent-swarm-support)
9. [Autonomous Logistics & Custody Transfer (A2A)](#autonomous-logistics--custody-transfer-a2a)
10. [Enterprise Licensing & Seat Management](#enterprise-licensing--seat-management)
11. [Verification & Scenario Test Suite (22/22 Pass)](#verification--scenario-test-suite-2222-pass)
12. [Troubleshooting & Support](#troubleshooting--support)

---

## 1. Executive Summary & Core Paradigm Shift

By **2027 (GS1 Sunrise 2027)**, the global retail sector will replace 1D UPC/EAN barcodes with 2D QR codes powered by the GS1 Digital Link standard.

```mermaid
flowchart LR
    subgraph Legacy["Legacy 1D Barcodes"]
        L1["12-13 Raw Digits"] --> L2["No Signatures / Zero Encryption"]
        L2 --> L3["Ticket-Switching Shrinkage"]
        L3 --> L4["Dumb: No Digital Integration"]
    end

    subgraph AegisQR["AegisQR GS1 2027 Infrastructure"]
        A1["GS1 Standard URI: /01/{gtin}?p={token}"] --> A2["Ed25519 + PQC Dilithium3 Proof"]
        A2 --> A3["Dual-Persona: 1 Tag Serves Shopper & Staff"]
        A3 --> A4["Invariant GTIN=SKU Prevents Theft"]
        A4 --> A5["89-Byte ESL Packets for E-Ink Displays"]
    end
```

### Key Innovations
* **Zero App Install for Consumers**: Scanning a shelf tag opens Safari/Chrome. The client-side resolver validates the cryptographic proof in `<2ms`, cross-checks the GTIN against the signed SKU, and renders product reviews, allergens, and 1-click checkout.
* **Shrinkage & Ticket-Switching Defense**: Cashier and self-checkout scanners verify the **GS1 Invariant** in real time (`Path GTIN == Signed SKU`), immediately freezing fraudulent scans if someone swaps a $0.99 sticker onto a $249 tool.
* **Dual-Persona Unified Tagging**: The exact same physical tag renders customer marketing for shoppers, but when scanned by an authenticated employee device (Zebra/Honeywell handheld or mobile app with Okta/Entra ID SSO), it displays backroom inventory, planograms, wholesale margins, and supplier lots.
* **Hardware Electronic Shelf Labels (ESL)**: Compact 89-byte binary packets (`pack-esl`) broadcast over BLE extended advertisements and Sub-GHz (915MHz/868MHz) radios to e-ink displays, preventing RF price hijacking.
* **Third-Party Agent Harness Ready**: 15 tools exposed over the Model Context Protocol (MCP) JSON-RPC standard enable autonomous inventory, reordering, and auditing swarms across Claude Desktop, Cursor, Antigravity, LangChain, AutoGen, and CrewAI.

---

## 2. Repository Architecture

```
aegisqr-suite/
├── AegisQR/                           # AegisQR Rust Workspace (14 Crates)
│   ├── crates/
│   │   ├── aegisqr-core/              # GS1 2027, ESL, A2A custody, capsule engine
│   │   ├── aegisqr-cli/               # Production CLI binary (pack-gs1, scan-daemon, etc.)
│   │   ├── aegisqr-mcp/               # Model Context Protocol stdio server (15 tools)
│   │   ├── aegisqr-crypto/            # Ed25519, XChaCha20-Poly1305, Argon2id, PQC
│   │   ├── aegisqr-qr/                # High-density QR generation & scanning
│   │   ├── aegisqr-recovery/          # Reed-Solomon erasure error correction
│   │   └── ...
│   └── Cargo.toml                     # Workspace root
│
├── aicx/                              # AICX — Adaptive Intelligent Compression eXchange
│   ├── crates/
│   │   ├── aicx-core/                 # Deterministic packaging, BLAKE3 chunking, TOON
│   │   └── aicx-cli/                  # AICX CLI binary
│   └── Cargo.toml
│
├── web-resolver/                      # Zero-Install E-Commerce & PWA Resolver
│   └── index.html                     # Client-side Ed25519 + GS1 invariant validator
│
├── docs/                              # Production Integration Manuals
│   ├── RETAIL_INTEGRATION_GUIDE.md    # End-to-end omnichannel retail architecture
│   └── stage2/                        # Productization & licensing documentation
│
├── enterprise-scenarios/              # 22 Production Black-Box Integration Tests
│   ├── scenario_tests.py              # Automated pytest scenario test harness
│   └── run_all.sh                     # Automated runner script
│
├── scripts/
│   ├── install.sh                     # Unified Linux / macOS installer
│   └── verify-install.sh              # Post-installation verification
│
├── LICENSE                            # Apache 2.0
└── README.md                          # This file
```

---

## 3. Zero-Trust Security & Cryptographic Model

AegisQR operates on strict zero-trust invariants:
1. **Scan ≠ Exec**: Reading or parsing a QR code or capsule never executes shell commands.
2. **Decrypt ≠ Exec**: Decrypting payloads stages files to disk; it never invokes `exec`.
3. **Mandatory Executable Quarantining**: Executable formats (`.sh`, `.exe`, `.bat`, `.py`, `.elf`, `.so`, `.wasm`) are quarantined into an isolated `quarantine/` folder on restore.
4. **Path Traversal & Symlinks Blocked**: Absolute paths, directory escapes (`../`), and symlink attacks are rejected on pack and restore.
5. **Zero Telemetry & Offline-First**: 100% of signature checks, license validation, and data packaging occur completely offline.

| Operation | Algorithm | Security Level / Standard |
| :--- | :--- | :--- |
| **Payload Encryption** | XChaCha20-Poly1305 | 256-bit AEAD with 192-bit extended nonces |
| **Key Derivation** | Argon2id | Memory-hard password hashing (RFC 9106) |
| **Digital Signatures** | Ed25519 (EdDSA) | High-speed Edwards-curve signatures (RFC 8032) |
| **Post-Quantum Hybrid (PQC)** | ML-DSA-65 (Dilithium3) | NIST FIPS 204 Post-Quantum Digital Signature Standard |
| **Cryptographic Hashing** | BLAKE3 | 256-bit tree hashing with SIMD acceleration |
| **Error Correction** | Reed-Solomon | Configurable erasure coding for physical tags |

---

## 4. Installation & Setup

### Prerequisites
* Rust 1.82+ (`curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`)
* Python 3.10+ (for scenario testing)
* C toolchain (`build-essential` on Ubuntu/Debian, `Xcode CLI` on macOS)

### Build Everything
```bash
# Clone repository
git clone https://github.com/apeterson22/aegisqr-suite.git
cd aegisqr-suite

# Run automated installer
./scripts/install.sh

# Verify CLI binaries are installed
aegisqr-cli --version
aicx-cli --version
```

---

## 5. Quick Start

### 1. Generate a GS1 Digital Link 2027 Shelf Tag
```bash
aegisqr pack-gs1 \
  --gtin 00812345678901 \
  --sku SKU-POWER-DRILL \
  --store 0452 \
  --domain https://shop.brand.com \
  --out-url
```

### 2. Verify Scanned Tag & Invariant
```bash
aegisqr verify-gs1 \
  --url "https://shop.brand.com/01/00812345678901?p=eyJhbGciOiJFZDI1NTE5In0..." \
  --pubkey <PUBLIC_KEY_HEX> \
  --json
```

### 3. Broadcast 89-Byte Electronic Shelf Label (ESL) Packet
```bash
aegisqr pack-esl \
  --sku SKU-POWER-DRILL \
  --store 0452 \
  --price-cents 24999 \
  --out-bytes
```

---

## 6. CLI Command Reference

### GS1 Digital Link 2027 & Retail Commands
```bash
# Generate signed GS1 Digital Link 2027 URI
aegisqr pack-gs1 --gtin <14_DIGIT_GTIN> --sku <SKU> --store <STORE_ID> \
  [--lot <LOT>] [--exp <UNIX_TS>] [--serial <SERIAL>] [--domain <DOMAIN>] [--json]

# Verify GS1 Digital Link 2027 URI
aegisqr verify-gs1 --url "<SCANNED_URI>" --pubkey <PUBKEY_HEX> [--json]

# Generate compact 89-byte Electronic Shelf Label (ESL) packet
aegisqr pack-esl --sku <SKU> --store <STORE_ID> --price-cents <CENTS> [--json]

# Verify 89-byte Electronic Shelf Label (ESL) packet
aegisqr verify-esl --packet-hex <HEX_STRING> --pubkey <PUBKEY_HEX> [--json]

# Run high-speed POS / Handheld scanner daemon
aegisqr scan-daemon --socket /run/pos/scanner.sock --pubkey-hex <PUBKEY_HEX>
```

### Core Capsule Packaging & Air-Gap Transport
```bash
# Pack file or directory into encrypted capsule
aegisqr pack <input_path> --out <output.aqr> --passphrase <passphrase>

# Inspect capsule public header (no passphrase needed)
aegisqr inspect <capsule.aqr>

# Decrypt and unpack capsule (automatically quarantines executables)
aegisqr unpack <capsule.aqr> --out <destination_dir> --passphrase <passphrase>

# Export capsule to sequential optical QR packets
aegisqr export qr <capsule.aqr> --out <qr_dir> --packet-size 512 [--png]

# Reassemble capsule from optical QR packets
aegisqr import qr <qr_dir> --out <restored.aqr>
```

---

## 7. Omnichannel Retailer Deployment Guide

Major brick-and-mortar retailers with e-commerce storefronts and mobile apps deploy AegisQR across four touchpoints:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   Omnichannel Retail Infrastructure                    │
│                                                                        │
│  [Physical Shelf]       [E-Commerce Web]        [Mobile App SDK]       │
│  • Printed GS1 2D QR    • Next.js App Router    • iOS Swift / Vision   │
│  • 89-Byte E-Ink ESL    • Cloudflare Edge       • Android Kotlin / ML  │
│  • Aisle / Bay Plan     • <2ms Verification     • Associate SSO Gate   │
│                                                                        │
│  [Receiving Dock WMS]   [Checkout Registers]    [Autonomous Swarms]    │
│  • Batch Tag Generator  • Zebra / Honeywell     • MCP Restocking Bots  │
│  • Sub-GHz ESL Gateway  • scan-daemon Socket    • AGV Custody Receipts │
│  • SAP / NetSuite ERP   • Ticket-Switch Defense • Air-Gap Model Sync   │
└────────────────────────────────────────────────────────────────────────┘
```

### 7.1 Web Storefront (Zero-Install Resolver)
When an iPhone or Android camera scans a shelf tag, it opens:
`https://shop.retailer.com/01/{gtin}/21/{serial}?p={token}`

Add a dynamic route at `app/01/[gtin]/page.tsx` (Next.js App Router):
```typescript
import * as ed from '@noble/ed25519';

export default async function Gs1Resolver({ params, searchParams }: Props) {
  const { gtin } = params;
  const token = searchParams.p;
  if (!token) return <UnverifiedView gtin={gtin} />;

  const [header, claimsB64, sigB64] = token.split('.');
  const claims = JSON.parse(Buffer.from(claimsB64, 'base64url').toString('utf-8'));
  const sig = Buffer.from(sigB64, 'base64url');
  const signedData = new TextEncoder().encode(`${header}.${claimsB64}`);

  // 1. Verify Ed25519 signature in <2ms
  const isValid = ed.sync.verify(sig, signedData, Buffer.from(STORE_PUBKEY, 'hex'));
  if (!isValid) return <CounterfeitAlertView />;

  // 2. Enforce GS1 Invariant (Blocks barcode ticket-switching)
  if (gtin.padStart(14, '0') !== String(claims.sku).padStart(14, '0')) {
    return <FraudAlertView reason="GTIN does not match cryptographically signed SKU" />;
  }

  // 3. Render verified Digital Product Passport & 1-Click Pay
  const product = await catalogService.get(claims.sku);
  return <VerifiedProductView product={product} claims={claims} />;
}
```

### 7.2 Native Mobile App SDK (iOS & Android)
* Configure Universal Links (`apple-app-site-association`) and Android App Links (`assetlinks.json`) for path `/01/*`.
* **Dual-Persona Experience**:
  * **Shopper Mode**: Displays user reviews, dietary alerts, loyalty points, and self-scan checkout.
  * **Store Associate Mode (Authenticated with Okta / Entra ID SSO)**: Displays backroom stock count, shelf coordinates (*Aisle 4, Bay B, Shelf 2*), supplier lot number, and internal wholesale margins.

### 7.3 POS & Self-Checkout Shrinkage Prevention
Ticket-switching (swapping high-value item barcodes with $0.99 items) is eliminated:
* The bi-optic checkout scanner pipes scanned URIs into `aegisqr scan-daemon` over a local UNIX socket.
* If a customer attempts to scan a $250 power drill with a swapped $0.99 lemon tag, the signature check and SKU invariant fail immediately, freezing the transaction and alerting store associates.

*For complete implementation code (Swift, Kotlin, Python POS drivers, and ESL gateways), consult [`docs/RETAIL_INTEGRATION_GUIDE.md`](docs/RETAIL_INTEGRATION_GUIDE.md).*

---

## 8. Third-Party Agent Harness & Multi-Agent Swarm Support

AegisQR is **100% vendor-neutral, harness-agnostic, and agent-agnostic**. Any third-party AI harness, multi-agent framework, or autonomous robotics stack can integrate via three primary channels:

### 1. Model Context Protocol (MCP) JSON-RPC 2.0 stdio Server
Run `aegisqr-mcp` as a subprocess to give AI agents safe, fail-closed access to cryptographic operations.

#### Compatible Harnesses & Environments:
* **Claude Desktop** (`claude_desktop_config.json`)
* **Antigravity & Cursor** (`mcpServers` configuration)
* **LangChain / LangGraph** (via Python `mcp` client package)
* **LlamaIndex** (via MCP ToolSpec)
* **AutoGen & CrewAI** (via custom tool adapter)
* **Custom Enterprise Test Harnesses** (direct JSON-RPC over stdin/stdout)

### Exposed MCP Tools (15 Autonomous Tools)

| Tool Name | Category | Description |
| :--- | :--- | :--- |
| `inspect_capsule` | Security | Inspect `.aqr` header and metadata without decrypting |
| `verify_capsule` | Security | Validate Ed25519 signature & BLAKE3 chunk hashes against trust store |
| `unpack_capsule` | Security | Decrypt container with automated executable quarantining |
| `pack_capsule` | Security | Seal files/directories into encrypted `.aqr` capsules |
| `pack_gs1_digital_link` | Retail | Generate signed GS1 Digital Link 2027 URI for shelf labels |
| `verify_gs1_digital_link` | Retail | Verify GS1 URI, Luhn check digit, and GTIN-to-SKU binding |
| `pack_esl_packet` | Retail | Generate compact 89-byte binary packet for e-ink displays |
| `verify_esl_packet` | Retail | Cryptographically verify 89-byte ESL display packet |
| `verify_retail_url` | Retail | Verify legacy retail deep-link with dual-persona SSO check |
| `pack_retail_url` | Retail | Generate signed retail deep-link URL |
| `sign_custody_transfer` | Logistics | Sign non-repudiable autonomous custody manifest |
| `verify_custody_receipt` | Logistics | Verify cryptographic receipt from recipient agent / AGV |
| `export_qr_packets` | Air-Gap | Slice capsule into sequential optical QR packets |
| `import_qr_packets` | Air-Gap | Reassemble capsule from optical QR packet sequence |
| `license_status` | Enterprise | Inspect offline `.aqlic` license and seat count |

### Python Harness Integration Example (LangChain / FastMCP)
```python
import subprocess
import json

class AegisQRMCPClient:
    def __init__(self, binary_path="aegisqr-mcp"):
        self.proc = subprocess.Popen(
            [binary_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True
        )

    def call_tool(self, tool_name: str, arguments: dict):
        req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments}
        }
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        res = json.loads(self.proc.stdout.readline())
        return res.get("result")

# Third-party agent verifies shelf tag autonomously
client = AegisQRMCPClient()
result = client.call_tool("verify_gs1_digital_link", {
    "url": "https://shop.brand.com/01/00812345678901?p=...",
    "public_key_hex": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
})
print("Agent Verification Result:", result)
```

---

## 9. Autonomous Logistics & Custody Transfer (A2A)

For warehouse robotics, Automated Guided Vehicles (AGVs), and drone swarms operating without continuous Wi-Fi:
* **Custody Manifests**: Agent A generates a cryptographically signed [`CustodyTransferManifest`](AegisQR/crates/aegisqr-core/src/a2a.rs).
* **Optical Hand-off**: The manifest is displayed on an e-ink or optical screen and scanned by Agent B's onboard camera.
* **Non-Repudiation Receipt**: Agent B cryptographically signs a [`CustodyTransferReceipt`](AegisQR/crates/aegisqr-core/src/a2a.rs) confirming physical possession.

---

## 10. Enterprise Licensing & Seat Management

AegisQR Suite features an **offline-first cryptographic licensing model**:
* Licenses are signed `.aqlic` files distributed to edge systems.
* Zero phone-home telemetry.
* Enforces expiry dates, grace periods, seat counts, and feature flags offline.
* **Fail-Safe Invariant**: Core decryption and data recovery operations are **never blocked** even if a license expires, preventing data hostage scenarios.

```bash
# Install commercial license
aegisqr license install /path/to/enterprise.aqlic

# Check status programmatically (JSON)
aegisqr license status --json
```

---

## 11. Verification & Scenario Test Suite (22/22 Pass)

The suite includes 22 automated end-to-end black-box integration tests exercising all retail, cryptographic, ESL, daemon, and licensing capabilities:

```bash
cd enterprise-scenarios
./run_all.sh
```

| Scenario ID | Test Name | Verified Invariant |
| :--- | :--- | :--- |
| **S01** | `test_scenario_1_customer_scan` | Consumer URL parsing & signature validation |
| **S02** | `test_scenario_2_associate_scan` | Associate SSO role-gating & telemetry unlock |
| **S03** | `test_scenario_3_retail_knowledge_pack` | AICX retail catalog packaging & verification |
| **S04** | `test_scenario_4_wrapped_capsule` | Capsule packaging with embedded AICX archive |
| **S05** | `test_scenario_5_qr_export_import` | Chunked QR packet export, reassembly & unpack |
| **S06** | `test_scenario_6_tamper_detection` | Fail-closed quarantine on bit modification |
| **S07** | `test_scenario_7_offline_resolution` | 100% offline verification without internet |
| **S08** | `test_scenario_8_auto_execute_denied` | `auto_execute_default: false` & executable quarantine |
| **S09** | `test_scenario_9_standard_scanner_compatibility` | Standard barcode scan-gun URL decoding |
| **S10** | `test_scenario_10_sidecar_discovery` | Strict AICX sidecar binding & validation |
| **S11** | `test_scenario_11_key_rotation` | Key ID (`kid`) rotation & multiple public keys |
| **S12** | `test_scenario_12_large_file_streaming` | High-throughput streaming without memory leaks |
| **S13** | `test_scenario_13_installer` | Scripted distribution & directory setup |
| **S14** | `test_scenario_14_trial_mode` | Unlicensed execution with polite reminder |
| **S15** | `test_scenario_15_commercial_license` | Cryptographic `.aqlic` signature & seat check |
| **S16** | `test_scenario_16_license_failures` | Rejection of forged, expired, or malformed licenses |
| **S17** | `test_scenario_17_standardized_json_flag` | Consistent machine-readable JSON schema output |
| **S18** | `test_scenario_18_gs1_digital_link_2027` | GS1 2027 URL, Luhn check digit, and SKU invariant |
| **S19** | `test_scenario_19_scan_daemon_continuous_stream` | POS daemon sub-millisecond continuous stream |
| **S20** | `test_scenario_20_esl_binary_packet` | Compact 89-byte ESL display binary packet |
| **S21** | `test_scenario_21_autonomous_custody_transfer` | Non-repudiable Agent-to-Agent custody hand-off |
| **S22** | `test_scenario_22_pqc_hybrid_envelope` | Post-quantum ML-DSA-65 / Dilithium3 hybrid signing |

---

## 12. Troubleshooting & Support

### Common Issues & Resolutions

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| `INVALID_SIGNATURE` | Payload modified or incorrect public key | Check key ID (`--kid`) and verify public key hex |
| `SHELF_SWAP_DETECTED` | URL GTIN doesn't match signed SKU | Potential barcode theft attempt; alert attendant |
| `EXECUTABLE_QUARANTINED` | File has executable extension (.sh, .py, etc.) | By design. Inspect files in `quarantine/` before manual run |
| `DAEMON_SOCKET_BUSY` | Previous daemon instance still running | Remove `/run/pos/scanner.sock` or specify new path |

For technical inquiries, enterprise deployments, and hardware scanner certifications, open an issue on GitHub or consult [`docs/RETAIL_INTEGRATION_GUIDE.md`](docs/RETAIL_INTEGRATION_GUIDE.md).
