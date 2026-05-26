# Contributing to the AegisQR Suite

This document defines the unified coding, contribution, security, and privacy standards for the **AegisQR Suite** as a whole. All developers and autonomous AI agents contributing to this suite must adhere strictly to these standards.

---

## 🛠️ Contribution Standards

We welcome contributions from both human developers and autonomous AI coding agents. To maintain repository hygiene and release stability:

### 1. Branching & Pull Requests
* **Work Branches:** Always branch from `main` using descriptive naming conventions:
  - Features: `feat/feature-name`
  - Bug Fixes: `fix/bug-description`
  - Docs: `docs/doc-topic`
* **Pull Request Rule:** The remote `main` branches are protected. Direct pushes to remote `main` branches are blocked by GitHub repository rules. All changes must be submitted via a **Pull Request (PR)**.
* **PR Approvals:** All PRs require review and approval from at least one repository maintainer (other than the last pusher) before merging.

### 2. Context Preservation & Agent Handover
If an AI coding agent is near its token exhaustion limits or is transitioning work to another agent:
* **Handoff Package:** The agent must halt editing and generate:
  - `AGENT_HANDOFF.md` outlining current goals, completed tasks, and commands run.
  - `AGENT_HANDOFF.diff` capturing unstaged work.
  - Latest scenario test reports under `reports/`.
* **Handoff Branch:** Push the current progress to a branch named `agent-handoff/<issue-or-task-name>`.

---

## 💻 Coding & Architectural Standards

### 1. Sibling Integration Contract (Decoupled Sibling Rule)
The sibling repositories `AegisQR` and `aicx` **must remain strictly decoupled**:
* **No Direct Cargo Crate Dependencies:** Do not introduce Cargo-level dependencies between `AegisQR` and `aicx` crates.
* **Metadata Communication:** They must communicate strictly via command-line execution (subprocesses) and standardized metadata sidecars (`.sidecar.json` or `.sidecar.cbor`).
* **Fail-Closed Verification:** Metadata validations must be strict. Any missing, malformed, or mismatching digests or schema versions must immediately fail-closed under enterprise strict modes (e.g., `--aicx-strict`).

### 2. Code Quality & Formatting
* **Rust:** Code must be formatted using `rustfmt` (`cargo fmt`). Run `cargo clippy` and address all warnings prior to submitting PRs.
* **Python:** Maintain active virtual environments (`.venv/`) for Python packages. Format scripts cleanly and ensure path-traversal safeguards are preserved.
* **Homebrew & Pip Bypassing:** When running scripts in local host shells, avoid running `pip install --upgrade pip` on Homebrew-based Python to prevent `uninstall-no-record-file` errors. In global environments (CI/CD), pass the `--break-system-packages` flag.

### 3. Local CI/CD & Sequential Testing
* **Sequential Test Isolation:** Always enforce sequential Rust test execution in all integration suites and local harnesses by configuring `RUST_TEST_THREADS=1`. This eliminates directory-overwriting race conditions.
* **Runner Targeting:** The GitHub Actions workflows are wired to the local self-hosted runner labeled `aegis-local`.
* **Patchelf:** Ensure `patchelf` is installed locally so Maturin can correctly rewrite RPATH bindings for native Python wheels.

---

## 🔒 Security Standards

Security is the core foundation of the AegisQR Suite. We operate under a strict **Zero-Trust Security Model**:

### 1. Zero Auto-Execution Default
* **No Auto-Run:** Scanning or decrypting a capsule must **never** automatically execute code or unpack executable binaries into active directories.
* **Quarantine Enforcement:** Restored executable file extensions (`.sh`, `.py`, `.ps1`, `.bat`, `.cmd`, `.exe`, `.dll`, `.so`, `.dylib`, `.jar`, `.wasm`) must be placed in a `quarantine/` subdirectory instead of their nominal paths.

### 2. Path Traversal & Integrity Safeguards
* **Absolute Block:** Path-traversal injections (such as `..` or filesystem roots) in tar archives or original filenames must be rejected immediately at the core library level.
* **Symlink Restriction:** Symlinks and hard links are strictly prohibited inside packed capsules and archives to prevent host redirection exploits.

---

## 🛡️ Privacy Standards (Offline-First Commitment)

The AegisQR Suite is committed to **absolute user privacy** in the intelligence era:

### 1. Total Offline Operation
* **Zero Telemetry:** The suite operates 100% offline. Neither `aegisqr` nor `aicx` contains telemetry trackers, analytics scripts, or phone-home activation code.
* **Local Cryptographic Licensing:** License checks (using signed `.aqlic` structures) run entirely offline against local verification keys. Expiration grace periods and trialing modes write warning indicators to `stderr` but never leak user metadata or block core restoration features.

### 2. Local Trust Stores
* **No Cloud Dependency:** Rotating trust keys must rely exclusively on local file systems, reading from `/etc/aegisqr/trusted_keys.d/` or `~/.config/aegisqr/trusted_keys.d/`.

---

## 📂 Repository Hygiene

* Do not commit local Python virtual environments (`.venv/`), temporary caches (`__pycache__/`, `.pytest_cache/`), generated capsules (`*.aicx`, `*.aqr`), or build folders (`dist/`, `build/`, `target/`).
* Harden all `.gitignore` rules across all three repositories to prevent accidental leakages.
