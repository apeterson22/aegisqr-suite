# Secure Comm: Engineering Memory & Lessons Learned

This document serves as the persistent memory for developers and AI agents working on the **AegisQR** and **AICX** integration workspaces. It details architectural decisions, critical bugs resolved, and operational insights gained.

---

## 1. Sibling Integration Contract Architecture

- **No Cargo Direct Dependencies:** AegisQR and AICX operate strictly as decoupled binaries. They interoperate through command execution (`aegisqr-cli` and `aicx-cli`) and structured metadata sidecars (`.aicx.sidecar.json`).
- **Autodiscovery Priority:** Autodiscovery for AICX sidecars when packing is done in the following strict order next to `<payload>.aicx`:
  1. `<payload>.aicx.sidecar.json`
  2. `<payload>.sidecar.json`
  3. `<payload>.aicx.json`
  4. `<payload>.aicx.sidecar.cbor`
  5. `<payload>.sidecar.cbor`
- **Fail-Closed Strictness:** Missing, malformed, or mismatching digests are hard-quarantined under `--aicx-strict`. Immediate packing aborts are triggered to prevent security degradation.

---

## 2. Signed Retail Deep-Linking & Enterprise Customization

- **Universal Deep-Link Base Format:** Retail QR labels compile into standard universal HTTPS deep links (defaulting to the brand-agnostic `https://aegisqr.app/qr/product?p=<signed_payload>`) to ensure standard camera scanners degrade gracefully to helpful landing pages when the native AegisQR app is absent.
- **Custom Prefix Injection:** Support customized routing using `--base-url <URL>`.
- **Dynamic Query Separator Handling:** Always check if the user's custom base URL already has query parameters:
  - If present, append with `&p=`.
  - If absent, append with `?p=`.
- **Offline Cryptographic Validation:** Verification functions (9-step cryptographic and payload boundaries verification, including Ed25519 signers mapping via `kid`, expiration validation, and location scope checks) must be independent of the domain prefix and dynamically extract the `p` parameter by splitting on both `?p=` and `&p=`.
- **Associate Access Controls:** Access roles indicating `role: "associate"` are routes, not cryptographic proofs. Scanning apps must gate associate-level operations behind active associate SSO/authentication session tokens to prevent customer-facing privilege escalations on retail floors.

---

## 3. Operational & CI/CD Lessons Learned

### A. Python PEP 668 & Homebrew Pip RECORD Issues
- **PEP 668 Environments:** Modern Linux distributions (such as Ubuntu 25.10) enforce PEP 668, marking the global Python environment as "externally managed". For local shell scenarios, this is solved by working inside a Python virtual environment (`.venv`).
- **CI/CD Bypassing:** Inside GitHub Actions workflows running on self-hosted runners, install system packages safely by passing the `--break-system-packages` flag.
- **Homebrew RECORD File Failures:** If `pip install --upgrade pip` is run against a Python interpreter installed via Homebrew, it will fail with `uninstall-no-record-file` because Homebrew doesn't emit RECORD files for its bundled pip.
  - **Mitigation:** Avoid self-upgrading pip in Homebrew environments; only install necessary tools (e.g. `pip install maturin patchelf --break-system-packages`).

### B. Maturin RPATH & Patchelf Requirements
- **Patchelf Dependency:** When Maturin compiles binary Rust-Python wheels on Linux, it requires the `patchelf` utility to rewrite the `RPATH` of dynamic shared libraries (such as `liblzma.so`) bundled inside the wheel. If absent, the wheel build fails.
  - **Mitigation:** Install the `patchelf` package directly via `pip` or system packages during the CI setup step (`pip install maturin patchelf --break-system-packages`).

### C. Multi-threaded Rust Concurrency Races
- **Process CWD Collisions:** Running `cargo test --workspace` concurrently in multiple threads can cause collisions when tests write temporary archives to the same working directories.
  - **Mitigation:** Enforce single-threaded sequential execution in the test workflow by specifying the `RUST_TEST_THREADS: 1` environment variable.

---

## 4. Integration Verification & Testing (11 Required Production Scenarios)

The compiled scenario test harness (`enterprise-scenarios/run_all.sh`) compiles release binaries and executes `scenario_tests.py` to assert **100% success on all 11 required scenarios**:
1. **Scenario 1 (Customer Scan):** Successfully verified signed retail URLs, query formats, and expiration bounds.
2. **Scenario 2 (Associate Scan):** Verified that associate routes are blocked by default and safely allowed under simulated authentication sessions.
3. **Scenario 3 (Knowledge Pack):** Successfully packed and inspected semantic sidecar catalogs via AICX.
4. **Scenario 4 (Wrapped Capsule):** Wrapped `.aicx` archives with full `AgentIndex` sidecar extraction, and verified bit-for-bit equivalence after decrypting/unpacking.
5. **Scenario 5 (QR Export/Import):** Sliced capsules into QR packets and successfully reassembled them with perfect hash integrity.
6. **Scenario 6 (Tamper Detection):** Verified that any tampered bytes inside URLs, QR packets, or archives fail closed safely.
7. **Scenario 7 (Offline Resolution):** Verified local trust store resolution and offline extraction of knowledge packs.
8. **Scenario 8 (Auto-Execution Denied):** Verified that requested auto-execution is strictly disabled and quarantined by default policy.
9. **Scenario 9 (Standard Scanner):** Confirmed camera/standard decoder compatibility without requiring app installation. Covers custom `--base-url` injection, dynamic query parameters, and offline verification.
10. **Scenario 10 (Sidecar Discovery):** Confirmed dynamic autodiscovery order and strict fail-closed triggers.
11. **Scenario 11 (Key Rotation):** Verified rotation, key revocation, and unknown signature rejections.

---

## 5. GitHub Administrative & Repository Hygiene Procedures

- **Branch Rule Compliance:** The `main` branch of `AegisQR` requires pull requests and peer review approvals. All final work must be merged via pull requests (`gh pr create`).
- **Issue Closures:** Keep issues tightly coupled to completed scenario tests. Use `gh issue close <id>` with a comment specifying the release tag version (e.g. `v0.1.1`).
- **Obsolete PR Cleanup:** Promptly close obsolete review PRs (like early workspace refactors) to avoid code divergence.
- **GitIgnore Safety Hardening:** Ensure that python virtual environments (`.venv/`), pytest cache directories (`.pytest_cache/`), temporary python caches (`__pycache__/`, `*.pyc`, `*.pyo`), generated capsules/archives (`*.aqr`, `*.aicx`), and build outputs (`dist/`, `build/`) are strictly ignored in `.gitignore` and never committed to Git.
