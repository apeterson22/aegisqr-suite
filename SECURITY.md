# Security Policy: AegisQR Suite

This document outlines the security policies, threat models, and vulnerability disclosure standards for the **AegisQR Suite** as a whole.

---

## 🔒 Security Commitments

The AegisQR Suite is engineered under strict zero-trust parameters to guarantee data confidentiality, absolute package integrity, and complete runtime isolation:

| Security Domain | Commitment | Enforced Mechanism |
|---|---|---|
| **Confidentiality** | In-transit data remains completely private. | AEAD XChaCha20-Poly1305 encryption with Argon2id Key Derivation. |
| **Integrity** | Tampered packages are quarantined immediately. | Complete Ed25519 digital signatures over all headers, chunk tables, and indexes. |
| **Safety Defaults** | Restoring files never triggers execution. | Strict quarantine folders for all executable types; `auto_execute_default` is immutably `false`. |
| **Offline Privacy** | Zero data leakages or mandatory cloud networks. | Offline licensing checks (`.aqlic`) and local rotatable trust key directories (/etc/aegisqr/). |
| **Exploit Prevention** | Complete system isolation during restore. | Strict blocking of symlinks, hardlinks, and directory traversals (`..` injections). |

---

## 🛡️ Threat Model & Assumptions

We operate under the assumption that the transport medium and receiving hosts are **partially untrusted or adversarial**:
1. **Adversarial Ingestion:** Attackers may intercept, alter, or insert hostile commands/payloads inside scannable QR packets or archived `.aicx` contexts.
2. **Offline Environments:** Edges may be entirely air-gapped, requiring local trust stores and offline cryptographic authorization without telemetry checks.
3. **Automated AI Operators:** AI agents consuming archives must be shielded from executing hostile code via path-escape or symbolic redirections.

---

## 📦 Software Bill of Materials (SBOM) & Supply Chain

* All releases must bundle a Software Bill of Materials (SBOM) and complete cryptographic checksums (`SHA256SUMS`).
* Release bundles must be cryptographically signed, allowing clients to verify the distribution’s absolute supply-chain integrity before staging or executing installation.

---

## 🐛 Vulnerability Disclosure Process

If you discover a security vulnerability in any repository of the AegisQR Suite (including core crates, bindings, CLIs, or packaging scripts):

1. **Do Not Open a Public Issue:** To protect users of the suite, please report the vulnerability privately.
2. **Contact Maintainers:** Submit a private report directly to the repository administrator or leverage GitHub's Private Vulnerability Reporting mechanism.
3. **Required Information:** Please include:
   - Detailed steps to reproduce the vulnerability (including proof-of-concept scripts or capsules).
   - The impact of the exploit.
   - Version details (including output of `aegisqr --version` and `aicx --version`).
4. **Coordination:** We commit to acknowledging your report within 48 hours and coordinating a patch and advisory timeline.
