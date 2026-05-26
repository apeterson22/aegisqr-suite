# AegisQR & AICX Integration Goals

This document outlines the overarching architectural, security, operational, and future roadmap goals for the **AegisQR** (Secure transport capsules) and **AICX** (deterministic adaptive compression) ecosystems. It serves as the ultimate source of truth for repository direction and standard practices.

---

## 1. Architectural Core Goals

### Sibling Decoupling (Strict Interface Contracts)
- **Zero Cargo-level Crate Dependencies:** Sibling repositories `AegisQR` and `aicx` must remain completely decoupled. They must communicate exclusively via standardized CLI commands, exit codes, and JSON/CBOR metadata sidecar files.
- **Sidecar Handoffs:** AegisQR wraps `.aicx` archives as opaque encrypted payloads and ingests companion `.sidecar.json` metadata files to dynamically build high-level `AgentIndex` headers.
- **API Stability:** Sibling CLI contracts must maintain strict backwards compatibility to allow seamless independent upgrades of individual binaries.

### Deterministic Replication
- **Bit-for-Bit Identity:** Decompression and packaging are deterministic. Archiving the same folder twice must output identical hashes under identical compression profiles.
- **Cross-Platform Reproducibility:** Ensure generated archives, manifest digests, and capsules are fully reproducible across Linux, macOS, and Windows.

---

## 2. Security & Policy Goals

### Fail-Closed Default Isolation
- **Zero Auto-Execution:** Restoring, scanning, or decrypting capsules does not trigger automatic code execution. Auto-execution is strictly gated behind cryptographic signature trust checks and sandboxed opt-in enterprise policy bounds.
- **Quarantining & Path Validation:** Path traversal (`../`) and intermediate symlink injections are strictly checked and aborted upon detection.

### Stdin Passphrase Isolation
- **No Command-Line Secrets:** Cryptographic passphrases must never be accepted via command-line arguments or environment variables to prevent leakages in process monitors, logs, and shell histories.
- **Automation Pipeline Support:** Support secure stdin streaming prompts (`--passphrase-stdin`) limited to exactly `4096` bytes to prevent memory exhaustion side channels.

### Signed Retail Deep-Linking & Access Routing
- **Standard Scanner Compatibility:** Retail QR labels compile into standard universal HTTPS deep links (defaulting to the brand-agnostic `https://aegisqr.app/qr/product?p=<signed_payload>`) to ensure default phone cameras open fallback web pages if the AegisQR app is absent.
- **Enterprise-Customizable Base URLs:** Provide the `--base-url <URL>` packaging parameter so custom enterprise routing prefixes can be dynamically generated, keeping query strings intact.
- **Dynamic Query Appending:** Seamlessly detect pre-existing query parameters in custom base URLs to append tokens using `&p=` or `?p=`.
- **Associate Gating & Session Authorization:** Deep links requesting `role: "associate"` are strictly routes, not proofs. The scanning app must gate access behind active associate authentication/SSO session tokens to prevent customer-facing privilege escalations on retail floor labels.

---

## 3. Operational & CI/CD Goals

### Self-Hosted Runner Pipelines (`aegis-local`)
- **Host-Local Resource Optimization:** All Linux-based GitHub Actions workflows run on the local self-hosted runner labeled `aegis-local`.
- **Environment Stability:** Ensure jobs are fully compatible with modern system compilers (e.g., Ubuntu 25.10 with Python 3.14 Homebrew environments) by including necessary packaging utilities like `patchelf` and using `--break-system-packages` isolation.
- **Strict Concurrency Ordering:** To prevent file access locks and concurrency test collisions, set `RUST_TEST_THREADS: 1` env configuration for parallel Rust test suites.

### Continuous Lints and Formatting Checks
- **Zero Clippy Warnings:** All workspace crates must build warning-free under `#![deny(warnings)]`.
- **100% Code Format Compliance:** All formatting must check green under `cargo fmt --all -- --check`.

### Clean Tree Hygiene
- **No Artifact Leakage:** All build directories, virtual environments, local scenario caches, and generated key files must be safely ignored under `.gitignore` to prevent secret commits or bloated repositories.

---

## 4. Integration Verification & Testing

Any changes or refactoring in either repository must keep the **11 core production scenarios** 100% functional and green in `enterprise-scenarios/run_all.sh`:
- **Scenario 1:** Customer Scan (signed retail payload, expiration checks)
- **Scenario 2:** Associate Scan (SSO/session authorization gating)
- **Scenario 3:** Knowledge Pack (semantic catalogs compression via AICX)
- **Scenario 4:** Wrapped Capsule (full sidecar parsing to `AgentIndex` headers)
- **Scenario 5:** QR Export/Import (capsule slicing and reassembly)
- **Scenario 6:** Tamper Detection (tampered byte fail-closed behavior)
- **Scenario 7:** Offline Resolution (offline trust validation via public keys)
- **Scenario 8:** Auto-Execution Denied (strict quarantine of auto-execution triggers)
- **Scenario 9:** Standard Scanner (dynamic custom `--base-url` compatibility)
- **Scenario 10:** Sidecar Discovery (strict discovery priority and strict error checks)
- **Scenario 11:** Key Rotation (trust store key update and revocation)
