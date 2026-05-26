# Packaging and Distribution Plan

## Goal

Create a third repository that packages AegisQR and AICX together without merging their core codebases.

## Recommended repository

```text
apeterson22/aegisqr-suite
```

## Why a third repo

Use a third repo because AegisQR and AICX remain clean independent products, packaging logic does not pollute either core repo, the suite can have its own release cadence, and enterprise docs/licenses/demos can live in one place.

## Release model

```text
AegisQR repo publishes aegisqr binaries.
aicx repo publishes aicx binaries.
aegisqr-suite pulls both sets of binaries.
aegisqr-suite verifies checksums.
aegisqr-suite bundles them with docs, licenses, examples, and scenario demos.
aegisqr-suite publishes combined release artifacts.
```

## Minimum package contents

```text
bin/
  aegisqr
  aicx

docs/
  README_QUICKSTART.md
  CLIENT_INTEGRATION_GUIDE.md
  LICENSE_MODEL.md
  SECURITY.md
  ENTERPRISE_DEPLOYMENT.md

examples/
  retail-signed-url/
  aicx-knowledge-pack/
  aegisqr-wrap-aicx/
  offline-store-demo/

licenses/
  COMMUNITY_LICENSE.txt
  COMMERCIAL_LICENSE_TEMPLATE.txt
  sample-trial.license.json
  sample-enterprise.license.json

scripts/
  install.sh
  uninstall.sh
  verify-install.sh
  install.ps1
  uninstall.ps1

release/
  SHA256SUMS
  SBOM.json
  VERSION.json
```

## Initial release artifacts

```text
aegisqr-suite-linux-x86_64.tar.gz
aegisqr-suite-windows-x86_64.zip
SHA256SUMS
SBOM.json
```

Later add `.deb`, `.rpm`, `.msi`, `.pkg`, Homebrew, Docker, winget, and Chocolatey.

## Install script behavior

`install.sh` should detect OS/architecture, verify checksums, copy binaries, optionally symlink to `/usr/local/bin`, install sample config, create license directory, run version checks, run license status, and print next steps.

## VERSION.json

```json
{
  "suite_version": "0.2.0-beta.1",
  "release_channel": "beta",
  "aegisqr_version": "0.1.0-featured",
  "aicx_version": "0.1.0-featured",
  "build_date": "YYYY-MM-DD",
  "license_schema": "aqlic-v1"
}
```

## GitHub Releases versus GitHub Packages

Use GitHub Releases first for downloadable release assets. Add GitHub Packages later for Docker images and SDK wrappers.

## Enterprise client call pattern

Stage 2 should prioritize CLI subprocess integration:

```bash
aicx pack ./catalog --profile retail-knowledge-pack --out catalog.aicx
aegisqr pack catalog.aicx --aicx-sidecar catalog.sidecar.json --aicx-strict --out catalog.aqr
```

Applications can call this using Python `subprocess`, Node `child_process`, Java `ProcessBuilder`, .NET `Process`, shell scripts, or CI/CD jobs.

## Definition of done

```text
Suite repo exists.
Linux and Windows packages build.
Install scripts work.
Binaries run from PATH.
Package includes docs, samples, licenses, checksums, and VERSION.json.
Smoke tests pass after install.
Release notes describe exact AegisQR and AICX versions included.
```
