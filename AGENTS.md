# Repository Guidelines

## Scope
This file applies to the repository root. Check `aicx/AGENTS.md` for the Python package and `AegisQR/AGENTS.md` for the planning docs before editing files in those trees.

## Project Structure
- `aicx/` contains the Python package, packaging metadata, and tests.
- `AegisQR/` contains proposal and design documentation only.
- `.github/` contains workflow and automation metadata.
- Keep root-level edits limited to cross-cutting files such as repo guidance and CI config.

## Token Exhaustion Handoff Rule

If Antigravity is near token exhaustion or loses context, it must stop editing and create a handoff package:

- `AGENT_HANDOFF.md`
- `AGENT_HANDOFF.diff`
- latest test output under `reports/`
- branch pushed as `agent-handoff/<issue-or-task-name>`

The next agent should be GitHub Copilot Coding Agent when the task is GitHub issue/PR friendly. The next agent should be Codex CLI when the task requires local terminal debugging or cross-repo scenario execution.
## Commands
- Create a local environment for the Python package with `cd aicx && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[test]"`.
- Run the package test suite with `cd aicx && python3 -m pytest`.
- Try the CLI with `cd aicx && aicx pack --output sample.aicx <paths...>` and `cd aicx && aicx unpack sample.aicx --target ./restored`.
- Use `cd aicx && aicx digest archive.aicx` or the Python `digest` / `digest_toon` helpers when an agent only needs deterministic manifest and sidecar hashes.
- Build distribution artifacts, if needed, with `cd aicx && python -m build` after installing `build`.

## Core Directives & Architectural Goals

### 1. Sibling Integration Contract
- **Decoupled Architecture:** AegisQR and AICX must communicate strictly via command-line execution and metadata sidecars. No Cargo-level crate dependencies are permitted between them.
- **Fail-Closed Verification:** Metadata checks must be strict. Missing, malformed, or mismatching digests must fail-closed immediately (hard quarantine) under strict modes like `--aicx-strict`.

### 2. Retail Deep-Linking & Custom Domains
- **Universal Link Baseline:** Standard retail deep links must default to the brand-agnostic domain `https://aegisqr.app/qr/product?p=<signed_payload>` to allow offline scanners to degrade gracefully to generic shelf-label fallback pages.
- **Dynamic Query Appending:** Enterprise customers configure custom base URLs via `--base-url`. Agents must ensure that query variables are appended dynamically:
  - If a query parameter already exists in the base URL, append using `&p=`.
  - If no query parameter exists, append using `?p=`.
- **Associate Gating:** Universal links pointing to `role: "associate"` must be treated as routes, not credentials. The scanning app must gate access behind active associate login/SSO sessions.

### 3. Local CI/CD Runner Requirements (`aegis-local`)
- **Self-Hosted Runner Target:** The GitHub Actions workflow is wired to the local self-hosted runner labeled `aegis-local`.
- **PEP 668 & Homebrew Pip Bypassing:** When compiling or running scripts in the local host shell:
  - Work within an active virtual environment `.venv`.
  - In global CI steps, pass the `--break-system-packages` flag.
  - Avoid running `pip install --upgrade pip` against Homebrew-based python, to prevent `uninstall-no-record-file` errors.
  - Ensure `patchelf` is installed so Maturin can successfully rewrite RPATH bindings for native wheels.
- **Rust Thread Isolation:** Enforce sequential test execution using `RUST_TEST_THREADS: 1` in CI and local test harnesses to eliminate directory-overwriting race conditions.

### 4. Style & Security
- Use concise, repository-specific guidance that matches the existing files.
- Prefer small, surgical changes over broad rewrites.
- Keep YAML and Markdown formatting stable.
- Treat archive extraction and any file restoration path as untrusted input.
- Keep auto-execution strictly disabled and policy-gated by default.

### 5. Repository Hygiene
- Do not commit local python virtual environments (`.venv/`), temporary caches (`__pycache__/`, `.pytest_cache/`), generated archives/capsules (`*.aicx`, `*.aqr`), or build outputs (`dist/`, `build/`, `target/`). Keep `.gitignore` rules fully hardened.
- Do not overwrite another agent’s work; preserve unrelated edits in the tree.
