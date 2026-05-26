# Licensing and Seat Tracking Plan

## Goal

Create the simplest licensing system that supports adoption, small business usage, and enterprise sales without delaying product launch.

## Recommended starting model

Use an honor-system trial/community mode plus offline signed license files.

Do not start with online activation, hard device locking, heavy telemetry, or strict DRM.

## Tiers

### Community / Trial

Free or honor-system 30-day trial reminder. Core functionality remains usable. Community support only.

### Small Business

Low annual fee, 1-25 seats, basic support, signed license.

### Business / Pro

26-250 seats, priority support, deployment docs, release advisories.

### Enterprise

250+ seats, SLA, compliance package, SBOM, signed releases, custom deployment support, offline trust-store setup, security review support.

## License file format

Use `.aqlic`, a signed offline JSON license.

```json
{
  "schema": "aqlic-v1",
  "license_id": "AQ-ENT-2026-000001",
  "customer": {
    "organization": "Example Retail Co",
    "domain": "example.com",
    "contact_email": "it@example.com"
  },
  "plan": {
    "tier": "enterprise",
    "seats": 500,
    "usage": ["aegisqr", "aicx", "aegisqr-suite"],
    "support_level": "enterprise"
  },
  "validity": {
    "issued_at": "2026-05-25T00:00:00Z",
    "expires_at": "2027-05-25T00:00:00Z",
    "grace_days": 30
  },
  "features": {
    "commercial_use": true,
    "offline_use": true,
    "enterprise_strict_mode": true,
    "scenario_reports": true
  },
  "signature": {
    "alg": "Ed25519",
    "kid": "license-root-2026",
    "sig": "base64url-signature"
  }
}
```

## License commands

```bash
aegisqr license status
aegisqr license install ./customer.aqlic
aegisqr license show --json

aicx license status
aicx license install ./customer.aqlic
aicx license show --json
```

Optional suite wrapper later:

```bash
aqsuite license status
aqsuite license install ./customer.aqlic
aqsuite license report
```

## Seat tracking MVP

Start with self-declared seat count in license file. Add a local seat report command:

```bash
aqsuite license report --format json --out seat-report.json
```

Do not collect or transmit telemetry automatically in Stage 2. Do not phone home by default. Do not store sensitive file names or payload content in license reports.

## Internal customer registry

Start with:

```text
licenses/customer_registry.csv
```

Columns:

```text
license_id,organization,domain,contact_name,contact_email,tier,seats,issued_at,expires_at,status,notes
```

This can later become Airtable, SQLite admin tool, Stripe sync, HubSpot/CRM, or a license portal.

## License generator

Owner-only script:

```bash
scripts/generate_license.py   --organization "Example Retail Co"   --domain example.com   --tier enterprise   --seats 500   --expires 2027-05-25   --out licenses/generated/example-retail.aqlic
```

## Key Verification & Root Trust (Decision 1)

To ensure maximum security and ease of maintenance, the `license-root-2026` public key is hardcoded directly inside both the `aegisqr-cli` and `aicx-cli` source code. 
Additionally, to support seamless enterprise key rotation, both CLI engines will scan a secondary trust directory located at `/etc/aegisqr/trusted_keys.d/` for supplementary public key certificates.

## Standardized JSON Outputs (Decision 2)

To ensure stable child-process parsing compatibility for enterprise integrations (such as Python `subprocess` or Node `child_process` wrappers), all query and check commands—including `inspect`, `verify-retail`, and `license status`—must mandate a `--json` output flag. The returned JSON structure will be strictly version-locked.

## Grace Period & Reminder Behavior (Decision 3)

* **During Active Grace Days:** The tool will execute successfully but print a clear warning warning to `stderr` on every execution session:
  `WARNING: License expired. Running in grace period: X days remaining.`
* **Post Grace Period Expiration:** The tool will automatically transition to an unlicensed trial mode. To keep adoption low-friction, this mode will **never block core functionalities** but will print a witty, humorous reminder once a week (e.g., requesting coffee donations or showing a friendly developer message) alongside a donation link.

## Definition of done

```text
License schema documented.
Sample trial and enterprise licenses included.
License install/status/show commands work.
Hardcoded root key + /etc/aegisqr/trusted_keys.d/ rotation path active.
Key CLI commands output stable version-locked --json schemas.
Expired license status is clear.
Unknown signer fails verification.
Seat count is displayed.
Grace period prints warning to stderr.
Post-grace trial outputs weekly silly reminder + donation link (never blocks core).
Internal customer registry template exists.
Owner-only license generator exists.
No telemetry or phone-home is required.
```
