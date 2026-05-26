# Client Integration Guide

## Goal

Help enterprise clients integrate AegisQR and AICX without requiring a separate AegisQR phone app.

Preferred model:

```text
AegisQR and AICX run as CLI tools on enterprise systems.
Retail QR codes open the client's existing app or web endpoint.
AegisQR functionality is embedded through documented payload verification and CLI workflows.
```

## Model 1: CLI subprocess

Recommended first path.

```bash
aicx pack ./catalog --profile retail-knowledge-pack --out catalog.aicx
aegisqr pack catalog.aicx --aicx-sidecar catalog.sidecar.json --aicx-strict --out catalog.aqr
aegisqr pack-retail --sku 123 --store 0452 --base-url https://client.com/qr/product --out-url
```

## Model 2: Retail app universal link

Customer scans:

```text
https://client.com/qr/product?p=<base64url_signed_payload>
```

The client app/web endpoint parses `p`, validates signature, checks expiration, checks SKU/store/campaign, and routes to product/ScoutAI experience.

## Model 3: Offline store workflow

Store device has local trust store, local AICX knowledge pack, and client retail app/internal UI. It verifies signed QR offline and resolves SKU to local product context.

## No AegisQR app required for customer retail QR

Customer-facing shelf labels should decode to standard HTTPS URLs. AegisQR-native scanner is only required for encrypted capsules, multi-packet QR transfer, offline secure restore, and enterprise agent capsules.

## Example Python integration

```python
import subprocess

def run(cmd):
    result = subprocess.run(cmd, text=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout

run(["aicx", "pack", "./catalog", "--profile", "retail-knowledge-pack", "--out", "catalog.aicx"])
run(["aegisqr", "pack", "catalog.aicx", "--aicx-sidecar", "catalog.sidecar.json", "--aicx-strict", "--out", "catalog.aqr"])
url = run(["aegisqr", "pack-retail", "--sku", "123", "--store", "0452", "--base-url", "https://client.com/qr/product", "--out-url"])
print(url)
```

## Security expectations

Clients must keep signing keys secure, verify signatures before trusting payloads, verify expiration, treat QR role as route request not proof of identity, require authenticated associate login for associate screens, and avoid putting secrets in QR payloads.
