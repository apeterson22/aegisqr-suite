# AegisQR Suite: Unified Enterprise Security & AI Data Exchange

AegisQR Suite is the productized distribution package that unifies **AegisQR** (offline-first signed QR deep-linking and encrypted capsule format) and **AICX** (adaptive intelligent compression and deterministic AI knowledge packaging). 

This suite provides a comprehensive, CLI-first, air-gapped cryptographic trust anchor for securely packaging, verifying, transferring, and auditing local store catalogs, configurations, planograms, and autonomous AI agent tasks.

---

## 🌟 The Core Solutions We Provide

| Solution Area | Problem Solved | AegisQR Suite Integration |
|---|---|---|
| **Shelf-Label Trust** | In-store physical shelf-labels are vulnerable to barcode/QR hijacking or static URL spoofing. | **AegisQR signed retail URLs** allow universal link degradation for customers while cryptographically gating restricted store associate details behind active SSO sessions. |
| **Tamper-Evident Packaging** | Datasets, RAG guides, and script configurations suffer from potential tampering or silent context drift in transit. | **AICX reproducible manifest catalogs** compile all folder contents into bit-for-bit verifiable archives, completely insulated from directory-traversal injections. |
| **Secure Air-Gapped Transport** | Critical system updates or planograms must be moved into air-gapped store locations without network connectivity. | **Sequential QR packet streams** split secure capsules into visual scannable streams that can be camera-scanned and reassembled with absolute cryptographic fidelity. |
| **Zero-Trust AI Ingestion** | AI agents ingest files automatically, creating vector injection risks or unauthenticated local actions. | **ScoutAI sidecar autodiscovery** classifies capsule risk parameters and query hints *before* decryption or staging, enforcing a default fail-closed model. |

---

## 📦 Repository Components

AegisQR Suite unifies the outputs of two highly decoupled sibling products:
* **AegisQR:** Core Rust security, CBOR formatting, Ed25519 payload signing, and XChaCha20-Poly1305 encrypted capsules.
* **AICX:** Blake3 manifest generation, adaptive compression, and Python-binding extensions for AI agent pipeline integration.
* **aegisqr-suite (Root):** Holds the unified packaging pipeline, platform-specific shell installer scripts, cryptographic licensing fixtures, and end-to-end black-box integration scenario tests.

---

## 🚀 Installation & Verification

The suite includes a lightweight Linux installer script that detects permission levels, installs both `aegisqr` and `aicx` into your `PATH`, and automatically falls back to your home folder (`~/.local/bin`) if root privileges are unavailable.

```bash
# 1. Run the unified installer
./scripts/install.sh

# 2. Run the verification sanity-check
./scripts/verify-install.sh
```

To remove the suite from your system:
```bash
./scripts/uninstall.sh
```

---

## 💡 When & How to Use the Suite

Use the AegisQR Suite whenever your store operations, logistics, or AI development pipelines require **mathematically auditable data integrity, physical air-gapped transport, or cryptographic role-based access control**.

### Core Use Case 1: Secure In-Store Signed QR Shelf-Labels
Create a signed shelf URL pointing to a planogram SKU. The link behaves as a universal deep-link that fallbacks safely for customers, but gates sensitive associate backroom counts securely:

```bash
# 1. Pack an associate-gated retail signed URL
aegisqr pack-retail \
  --retailer-id "aegisqr" \
  --sku "1002345" \
  --store-id "store-0452" \
  --role "associate" \
  --privkey "0707070707070707070707070707070707070707070707070707070707070707" \
  --kid "key-1" \
  --out associate_url.txt

# 2. Scanning without active associate credentials fails closed securely (Access Denied)
aegisqr verify-retail --url-file associate_url.txt --pubkey <PUBKEY> --kid key-1

# 3. Scanning with simulated associate authentication session succeeds!
aegisqr verify-retail --url-file associate_url.txt --pubkey <PUBKEY> --kid key-1 --authenticated-associate
```

### Core Use Case 2: Deterministic AI Knowledge Pack Packaging & Inspection
Package a local catalog directory into a deterministic `.aicx` archive and inspect its ScoutAI sidecar:

```bash
# 1. Deterministically package a local catalog
aicx pack ./my_catalog_directory --profile retail-knowledge-pack --out catalog.aicx

# 2. Inspect the metadata manifest and sidecar structure
aicx inspect catalog.aicx
```

### Core Use Case 3: AegisQR Encapsulation & AI Sidecar Autodiscovery
Seal the `.aicx` package inside an AegisQR secure, passphrase-protected `.aqr` capsule while dynamically loading risk hints and entrypoints from its companion sidecar:

```bash
# 1. Pack with --aicx triggers autodiscovery of companion sidecar files
echo "my-secure-passphrase" | aegisqr pack catalog.aicx --out catalog.aqr --aicx --passphrase-stdin

# 2. Inspect the encrypted capsule's public header and dynamically compiled agent index
aegisqr inspect catalog.aqr
```

### Core Use Case 4: Low-Bandwidth Air-Gapped QR Transfer
Transfer the secure capsule across an air-gap using scannable QR packets:

```bash
# 1. Split the secure capsule into sequential visual packet chunks
aegisqr export qr catalog.aqr --out qr_packets --packet-size 512

# 2. Reassemble the packets back into the secure capsule at the receiving station
aegisqr import qr qr_packets --out rebuilt.aqr

# 3. Verify absolute cryptographic bit-for-bit integrity
sha256sum catalog.aqr rebuilt.aqr
```

---

## 🏢 Enterprise Licensing & Administration

AegisQR Suite operates entirely on an **offline-first cryptographic licensing model** (`.aqlic` signed JSON) to preserve enterprise privacy and protect corporate networks from external connections or phone-home trackers.

### Config Directories
License files and public verification keys are dynamically queried from:
* Global config: `/etc/aegisqr/license.aqlic`
* Portable configuration fallback: `~/.config/aegisqr/license.aqlic`
* Dynamic rotated public keys directory: `/etc/aegisqr/trusted_keys.d/`

### Licensing Subcommands
Both `aegisqr` and `aicx` share the exact same licensing CLI:
```bash
# Install a license (verified before copied)
aegisqr license install ./my_license.aqlic

# Check validity status (supports mandated --json output)
aegisqr license status --json

# View full license details
aegisqr license show --json
```

---

## 🛡️ Mission Statement: Zero-Trust Security in the AI Age

We are living through a profound technological transition. In the AI age, the primary consumers of data are no longer human eyes—they are autonomous AI agents, machine-learning models, and automated pipeline scripts processing trillions of records across untrusted network nodes. 

This paradigm shift shatters traditional network boundaries, exposing enterprise operations to unique vector injection attacks, unauthenticated automated operations, and severe data leakages through mandatory tracking servers.

### Our Cryptographic Promise

The mission of **AegisQR Suite** is to establish **absolute cryptographic certainty and zero-trust boundaries** for secure information sharing in this new intelligence era:
1. **Total Operational Privacy:** Verification, signature checks, and licensing run 100% offline. We do not collect telemetry. Your operational catalog schemas, plans, and network locations remain exclusively yours.
2. **Immutable Traceability:** Sibling integration contracts ensure that data packages carry deterministic Blake3 catalogs and secure ScoutAI query sidecars, letting systems audit, classify, and trust datasets before ingestion.
3. **Fail-Closed Default Quarantine:** Active role-gating, expired link validation, and automatic executable quarantines are enforced by mathematical limits, preventing hostile injections from ever executing unchecked.

By combining self-describing metadata packaging with robust Ed25519 signature enforcement and standard, version-locked child-process APIs, AegisQR Suite provides the ultimate cryptographic trust anchor, enabling humanity and autonomous AI agents to collaborate, exchange knowledge, and synchronize store operations safely, privately, and securely in the AI age.
