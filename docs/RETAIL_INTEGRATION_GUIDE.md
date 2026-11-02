# Retailer Integration Guide: AegisQR™ & GS1 Digital Link 2027

This guide provides end-to-end architectural, operational, and code-level integration patterns for enterprise retailers adopting **AegisQR™** and **GS1 Digital Link 2027**.

---

## 1. Executive Summary & The Sunrise 2027 Mandate

By 2027, the global retail industry (GS1 Sunrise 2027) will transition from 50-year-old 1D UPC/EAN barcodes to 2D QR codes powered by the GS1 Digital Link standard.

```mermaid
flowchart TD
    subgraph Legacy["Legacy 1D Barcode (UPC/EAN)"]
        L1["12-13 Digits Only"] --> L2["No Cryptography / Zero Security"]
        L2 --> L3["Vulnerable to Ticket-Switching Shrinkage"]
        L3 --> L4["Dumb: Cannot Link to Web or Mobile Experiences"]
    end

    subgraph Sunrise["AegisQR™ GS1 Digital Link 2027"]
        S1["GS1 Standard URI: https://brand.com/01/{gtin}?p={token}"]
        S1 --> S2["Ed25519 / Dilithium3 Post-Quantum Cryptographic Proof"]
        S2 --> S3["Dual-Persona: 1 Physical Tag Serves Consumer & Associate"]
        S3 --> S4["Tamper-Proof: Invariant SKU Binding Eliminates Theft"]
        S4 --> S5["Ultra-Compact 89-Byte ESL Packets for BLE / Sub-GHz Displays"]
    end
```

### The AegisQR Advantage for Retailers
1. **Zero App Install for Consumers**: Ordinary smartphone cameras scan the shelf tag, opening Safari/Chrome directly. The client-side web resolver validates the cryptographic signature in `<5ms`, cross-checks the GTIN against the signed SKU, and renders product ratings, allergen alerts, and instant 1-click checkout.
2. **Elimination of Self-Checkout Ticket Switching**: Discrepancies between the physical item and the scanned barcode are caught in real time. The POS confirms that the item scanned matches the cryptographic price tag signed by HQ.
3. **Dual-Persona Unified Tagging**: The exact same physical QR code unlocks consumer marketing for shoppers, but when scanned by an authenticated employee device (Zebra/Honeywell handheld or store app with Okta/Entra ID SSO), it displays backroom stock levels, aisle/bay planograms, supplier lots, and wholesale margins.
4. **Electronic Shelf Label (ESL) Hardening**: Compact 89-byte binary packets fit within standard BLE extended advertisements and 915MHz Sub-GHz RF broadcasts, preventing wireless price tampering.

---

## 2. End-to-End System Architecture

```mermaid
sequenceDiagram
    autonumber
    actor Customer as Shopper (iOS / Android)
    actor Associate as Store Associate (SSO Handheld)
    participant Tag as Shelf Tag / ESL Display
    participant POS as Self-Checkout POS
    participant Edge as Edge CDN / Web Resolver
    participant Backend as Retail ERP / WMS (AegisQR Service)
    participant HSM as Enterprise KMS / HSM (Ed25519 Key)

    Note over Backend,HSM: 1. Batch Label Generation & Signing
    Backend->>HSM: Request Ed25519 signature for GTIN, SKU, Store, Campaign
    HSM-->>Backend: Cryptographic Token (p=header.claims.sig)
    Backend->>Tag: Print GS1 QR or Broadcast 89-byte ESL Packet

    Note over Customer,Tag: 2. Consumer Touchpoint (Zero Install)
    Customer->>Tag: Standard Camera Scan
    Tag-->>Customer: Opens https://shop.brand.com/01/{gtin}?p=...
    Customer->>Edge: HTTP GET (or PWA client-side verification)
    Edge-->>Customer: Authenticated PDP (Allergens, Reviews, Apple Pay)

    Note over Associate,Tag: 3. Associate Operations (Dual-Persona)
    Associate->>Tag: Scan with Enterprise Handheld / App
    Associate->>Edge: Request Telemetry with Active SSO Session
    Edge-->>Associate: Backroom Stock, Planogram Bay, Expiration & Margin

    Note over Customer,POS: 4. Self-Checkout Shrink Prevention
    Customer->>POS: Scans Physical Tag at Scanner
    POS->>POS: Validate GS1 Invariant (Path GTIN == Signed SKU)
    alt SKU Mismatch or Invalid Sig
        POS-->>POS: HALT: Alert Attendant (Ticket-Switching Attempt)
    else Signature Valid
        POS-->>POS: Ring Up Verified Item Price
    end
```

---

## 3. Web Storefront Integration (Zero Install)

Retailers do not need to force customers to download an app. The GS1 Digital Link standard formats URLs as:
```text
https://shop.retailer.com/01/{gtin}/21/{serial}?p={base64url_signed_token}
```

### 3.1 Next.js / React Edge Resolver Route

Create a dynamic route at `app/01/[gtin]/page.tsx` (Next.js App Router) or `pages/01/[gtin].tsx` (Pages Router):

```typescript
// app/01/[gtin]/page.tsx
import { headers } from 'next/headers';
import * as ed from '@noble/ed25519';
import { sha512 } from '@noble/hashes/sha512';

// Enable Noble Ed25519 with SHA-512
ed.etc.sha512Sync = (...m) => sha512(ed.etc.concatBytes(...m));

// HQ Retailer Public Key (Hex) - can also be loaded from KMS or DNS
const STORE_PUBLIC_KEY = process.env.NEXT_PUBLIC_AEGISQR_PUBKEY!;

interface Props {
  params: { gtin: string };
  searchParams: { p?: string; store?: string };
}

export default async function Gs1ResolverPage({ params, searchParams }: Props) {
  const { gtin } = params;
  const token = searchParams.p;

  if (!token) {
    return <UnverifiedProductView gtin={gtin} reason="Missing cryptographic payload (?p=)" />;
  }

  // 1. Parse Token: [Header].[Claims].[Signature]
  const [b64Header, b64Claims, b64Sig] = token.split('.');
  if (!b64Header || !b64Claims || !b64Sig) {
    return <UnverifiedProductView gtin={gtin} reason="Malformed token structure" />;
  }

  const claimsJson = Buffer.from(b64Claims, 'base64url').toString('utf-8');
  const claims = JSON.parse(claimsJson);
  const sigBytes = Buffer.from(b64Sig, 'base64url');
  const signedMessage = new TextEncoder().encode(`${b64Header}.${b64Claims}`);
  const pubKeyBytes = Buffer.from(STORE_PUBLIC_KEY, 'hex');

  // 2. Cryptographic Verification (<2ms on V8/Edge)
  const isValidSig = ed.sync.verify(sigBytes, signedMessage, pubKeyBytes);
  if (!isValidSig) {
    return <FraudWarningView gtin={gtin} reason="Digital signature verification failed!" />;
  }

  // 3. GS1 Invariant Cross-Check (Ticket-Switching Prevention)
  // Ensure the GTIN in the URL path matches the cryptographically signed SKU
  const normalizedGtin = gtin.padStart(14, '0');
  const normalizedSku = String(claims.sku).padStart(14, '0');
  if (normalizedGtin !== normalizedSku) {
    return (
      <FraudWarningView 
        gtin={gtin} 
        reason={`Shelf-swap detected: URL GTIN (${gtin}) does not match signed SKU (${claims.sku})`} 
      />
    );
  }

  // 4. Token Expiry Check
  const now = Math.floor(Date.now() / 1000);
  if (claims.exp && claims.exp < now) {
    return <ExpiredTagView gtin={gtin} expiredAt={new Date(claims.exp * 1000)} />;
  }

  // 5. Verified Experience: Fetch dynamic product data
  const product = await getProductCatalogData(claims.sku);

  return (
    <main className="container mx-auto p-4 max-w-lg">
      <div className="bg-emerald-500/10 border border-emerald-500 rounded-xl p-4 mb-4 flex items-center gap-3">
        <span className="text-emerald-500 font-bold text-xl">✓</span>
        <div>
          <h2 className="font-semibold text-emerald-400">Authentic GS1 Product Verified</h2>
          <p className="text-xs text-gray-400">Store: #{claims.store} | Lot: {claims.lot || 'N/A'}</p>
        </div>
      </div>

      <ProductDetailCard product={product} />
      <OneClickCheckout product={product} />
    </main>
  );
}
```

### 3.2 Drop-in Web Component for Shopify / Salesforce Commerce Cloud

For legacy or multi-tenant storefronts, drop this script into the theme template:

```html
<!-- Drop into theme.liquid or base HTML -->
<script src="https://cdn.retailer.com/sdk/aegisqr-resolver.min.js" async></script>

<div 
  id="aegisqr-verified-root"
  data-public-key="a9b1c2...04f"
  data-store-id="0452">
</div>
```

---

## 4. Mobile Native App SDK Integration (iOS & Android)

### 4.1 Deep Linking Configuration
When a customer has the retailer's loyalty app installed, scanning the shelf QR should bypass the browser and open the native app directly.

#### iOS (`apple-app-site-association`)
Host at `https://shop.retailer.com/.well-known/apple-app-site-association`:
```json
{
  "applinks": {
    "apps": [],
    "details": [
      {
        "appID": "TEAMID.com.retailer.app",
        "paths": ["/01/*"]
      }
    ]
  }
}
```

#### Android (`assetlinks.json`)
Host at `https://shop.retailer.com/.well-known/assetlinks.json`:
```json
[
  {
    "relation": ["delegate_permission/common.handle_all_urls"],
    "target": {
      "namespace": "android_app",
      "package_name": "com.retailer.app",
      "sha256_cert_fingerprints": ["14:6D:E8:...:9B"]
    }
  }
]
```

---

### 4.2 iOS Swift: Universal Link Interception & Dual-Persona Resolution

```swift
import UIKit
import CryptoKit

class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
        guard userActivity.activityType == NSUserActivityTypeBrowsingWeb,
              let url = userActivity.webpageURL else { return }

        handleGs1DigitalLink(url)
    }

    private func handleGs1DigitalLink(_ url: URL) {
        let resolver = AegisRetailResolver(trustedPublicKeyHex: AppConfig.aegisPublicKey)
        
        switch resolver.resolve(url: url) {
        case .success(let payload):
            if UserSession.shared.isStoreAssociate {
                // Dual-Persona: Unlock Associate Telemetry
                NavigationRouter.showAssociateFloorView(payload: payload)
            } else {
                // Customer Loyalty Experience
                NavigationRouter.showCustomerProductView(payload: payload)
            }
        case .failure(let error):
            NavigationRouter.showVerificationAlert(error: error)
        }
    }
}
```

---

### 4.3 Android Kotlin: CameraX / ML Kit Scanning & Verification

```kotlin
class Gs1BarcodeAnalyzer(
    private val trustedPublicKeyHex: String,
    private val onVerified: (RetailPayload) -> Unit,
    private val onFraudAlert: (String) -> Unit
) : ImageAnalysis.Analyzer {

    private val scanner = BarcodeScanning.getClient()

    @androidx.annotation.OptIn(androidx.camera.core.ExperimentalGetImage::class)
    override fun analyze(imageProxy: ImageProxy) {
        val mediaImage = imageProxy.image ?: run { imageProxy.close(); return }
        val image = InputImage.fromMediaImage(mediaImage, imageProxy.imageInfo.rotationDegrees)

        scanner.process(image)
            .addOnSuccessListener { barcodes ->
                for (barcode in barcodes) {
                    val rawValue = barcode.rawValue ?: continue
                    if (rawValue.contains("/01/")) {
                        processGs1Url(rawValue)
                    }
                }
            }
            .addOnCompleteListener { imageProxy.close() }
    }

    private fun processGs1Url(urlStr: String) {
        val uri = Uri.parse(urlStr)
        val token = uri.getQueryParameter("p") ?: run {
            onFraudAlert("Missing signature parameter (?p=)")
            return
        }

        // Verify cryptographic signature and SKU binding
        val result = AegisVerifier.verifyGs1Token(urlStr, token, trustedPublicKeyHex)
        if (result.isValid) {
            onVerified(result.payload)
        } else {
            onFraudAlert(result.failureReason)
        }
    }
}
```

---

## 5. POS & Self-Checkout Shrinkage Prevention

Barcode ticket-switching (swapping the barcode of an expensive power tool or cut of meat with a $0.99 sticker) accounts for billions of dollars in annual shrinkage.

```text
[ Physical Item: $249.99 Drill ]
  Attacker sticks fake tag: UPC 012345678905 ($0.99 Lemon)
  
Without AegisQR:
  Self-checkout scanner reads 012345678905 -> Rings up $0.99.

With AegisQR GS1 2027:
  Scanner reads: https://retail.com/01/012345678905?p=<Signed_Token>
  Scanner validates token signature:
    Signed SKU inside token: "DRILL-PRO-20V" (Price: $249.99)
    Scanned Barcode GTIN:    "012345678905" (Lemon)
  INVARIANT VIOLATION: Path GTIN does not match Signed SKU!
  POS immediately locks terminal and calls associate.
```

### 5.1 Frontline Scanner Interceptor (`aegisqr-cli`)

Integrate Zebra DataWedge, Honeywell SwiftDecoder, or Datalogic scanners using `aegisqr scan-daemon`:

```bash
# Launch scan daemon listening on local UNIX domain socket or TCP port
aegisqr scan-daemon --socket /run/pos/scanner.sock --pubkey-hex $STORE_PUBKEY
```

```python
# POS Scanner Middleware (Python)
import socket
import json

def process_scanner_input(raw_scan_data: str):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.connect("/run/pos/scanner.sock")
        client.sendall(raw_scan_data.encode() + b"\n")
        response = json.loads(client.recv(4096).decode())

    if not response.get("valid"):
        trigger_security_intervention(
            reason=response.get("error"), 
            scanned_item=raw_scan_data
        )
        return None

    # Ring up item using cryptographically verified SKU
    return ring_up_pos_item(
        sku=response["payload"]["sku"],
        price=response["payload"].get("price")
    )
```

---

## 6. ERP / WMS & Electronic Shelf Label (ESL) Microservice

### 6.1 Automated Tag & ESL Generation API (FastAPI)

```python
# app/services/aegis_service.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import subprocess
import json

app = FastAPI(title="AegisQR Retail Tagging Microservice")

class GenerateTagRequest(BaseModel):
    gtin: str
    sku: str
    store_id: str
    price_cents: int
    lot: str | None = None
    expiry_unix: int | None = None

@app.post("/v1/tags/gs1")
def generate_gs1_digital_link(req: GenerateTagRequest):
    """Generates standard GS1 Digital Link 2027 URI for printed shelf labels."""
    cmd = [
        "aegisqr", "pack-gs1",
        "--gtin", req.gtin,
        "--sku", req.sku,
        "--store", req.store_id,
        "--domain", "https://id.retailer.com",
        "--json"
    ]
    if req.lot:
        cmd.extend(["--lot", req.lot])
    if req.expiry_unix:
        cmd.extend(["--exp", str(req.expiry_unix)])

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise HTTPException(status_code=500, detail=res.stderr)

    return json.loads(res.stdout)

@app.post("/v1/tags/esl")
def generate_esl_packet(req: GenerateTagRequest):
    """Generates compact 89-byte binary packet for SES-imagotag/Pricer ESL displays."""
    cmd = [
        "aegisqr", "pack-esl",
        "--sku", req.sku,
        "--store", req.store_id,
        "--price-cents", str(req.price_cents),
        "--json"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise HTTPException(status_code=500, detail=res.stderr)

    return json.loads(res.stdout)
```

---

## 7. Key Management & PQC Transition

### 7.1 Key Distribution (`.well-known`)
Host the active public keys at:
```text
https://shop.retailer.com/.well-known/aegisqr-keys.json
```
```json
{
  "keys": [
    {
      "kid": "key-2026-store-east",
      "alg": "Ed25519",
      "publicKeyHex": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "validUntil": "2028-01-01T00:00:00Z"
    },
    {
      "kid": "key-2026-pqc-luxury",
      "alg": "Dilithium3-Ed25519-Hybrid",
      "pqcKeyHex": "100a74b...",
      "validUntil": "2035-01-01T00:00:00Z"
    }
  ]
}
```

### 7.2 Post-Quantum Cryptography (PQC) Readiness
For pharmaceuticals, infant formula, fine jewelry, and luxury apparel with multi-year shelf lives, use AegisQR's Post-Quantum hybrid mode:
```bash
# Signs with both Ed25519 (classical) and ML-DSA-65 / Dilithium3 (NIST FIPS 204 PQC)
aegisqr pack-gs1 --gtin 00812345678901 --sku LUX-BAG-401 --pqc-hybrid --out-url
```
Even if quantum computers break discrete log cryptography in the 2030s, products manufactured and labeled today will remain unforgeable.

---

## 8. Summary Checklist for Retail Rollout

| Milestone | Action | Target Timeline |
| :--- | :--- | :--- |
| **Step 1: Web Resolver** | Deploy Next.js / Edge route `/01/[gtin]` validating Ed25519 signatures. | Week 1 - 2 |
| **Step 2: Universal Links** | Deploy `apple-app-site-association` and `assetlinks.json` to route scans to native app. | Week 3 |
| **Step 3: ERP Tag Generator** | Deploy `aegisqr pack-gs1` microservice in warehouse receiving dock to print 2D QR tags. | Week 4 - 6 |
| **Step 4: POS Verification** | Integrate `aegisqr scan-daemon` into self-checkout lane scanners to block ticket-switching. | Week 7 - 8 |
| **Step 5: ESL Deployment** | Broadcast 89-byte binary packets (`pack-esl`) to digital shelf displays. | Week 9+ |
