#!/usr/bin/env bash
# ==============================================================================
#           🛡️ AegisQR & AICX Cross-Repository Enterprise Runbook 📦
# ==============================================================================
# This file is a self-documenting executable runbook for demonstrating the full
# capabilities of AegisQR and AICX sibling integration.
#
# Usage:
#   chmod +x demo_runbook.sh
#   ./demo_runbook.sh
# ==============================================================================

set -euo pipefail

# ANSI color codes for premium terminal formatting
BOLD="\033[1m"
GREEN="\033[38;2;40;167;69m"
BLUE="\033[38;2;23;162;184m"
YELLOW="\033[38;2;255;193;7m"
RED="\033[38;2;220;53;69m"
CYAN="\033[38;2;23;162;184m"
RESET="\033[0m"

# Path definitions
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AICX_DIR="$REPO_ROOT/aicx"
AEGISQR_DIR="$REPO_ROOT/AegisQR"
DEMO_SCRATCH="$REPO_ROOT/demo_scratch"

AICX_BIN="$AICX_DIR/target/release/aicx-cli"
AEGISQR_BIN="$AEGISQR_DIR/target/release/aegisqr-cli"

# Setup cryptographic keys (matching the integration test-harness)
KEY1_PRIV="0707070707070707070707070707070707070707070707070707070707070707"
KEY1_PUB="ea4a6c63e29c520abef5507b132ec5f9954776aebebe7b92421eea691446d22c"

KEY2_PRIV="0808080808080808080808080808080808080808080808080808080808080808"
KEY2_PUB="1398f62c6d1a457c51ba6a4b5f3dbd2f69fca93216218dc8997e416bd17d93ca"

UNKNOWN_PUB="43a72e714401762df66b68c26dfbdf2682aaec9f2474eca4613e424a0fbafd3c"

print_header() {
    local title="$1"
    echo -e "\n${BOLD}${BLUE}================================================================================${RESET}"
    echo -e "${BOLD}${BLUE}  ▶  ${title}${RESET}"
    echo -e "${BOLD}${BLUE}================================================================================${RESET}"
}

print_subheader() {
    local subtitle="$1"
    echo -e "\n${BOLD}${CYAN}--- ${subtitle} ---${RESET}"
}

print_success() {
    echo -e "${GREEN}✔ SUCCESS: $1${RESET}"
}

print_error() {
    echo -e "${RED}✖ ERROR: $1${RESET}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${RESET}"
}

prompt_next() {
    local step_title="$1"
    echo -e "\n${BOLD}${YELLOW}👉 Press [ENTER] to execute: ${step_title}...${RESET}"
    read -r _
}

# Ensure scratch directory exists and is empty
rm -rf "$DEMO_SCRATCH"
mkdir -p "$DEMO_SCRATCH"

# ------------------------------------------------------------------------------
# SETUP: Compilation & Readiness Check
# ------------------------------------------------------------------------------
print_header "SETUP: Compilation & Readiness Check"

if [ ! -f "$AICX_BIN" ] || [ ! -f "$AEGISQR_BIN" ]; then
    print_info "One or both binaries are not compiled. Building in release mode now..."
    
    print_info "Building AICX..."
    cd "$AICX_DIR" && cargo build --release
    
    print_info "Building AegisQR..."
    cd "$AEGISQR_DIR" && cargo build --release
    
    cd "$REPO_ROOT"
    print_success "Sibling release binaries compiled successfully."
else
    print_success "Release binaries already exist. Ready to start."
fi

# ------------------------------------------------------------------------------
# STAGE 1: Cryptographic Retail QR Deep-Linking & Universal Fallbacks
# ------------------------------------------------------------------------------
print_header "STAGE 1: Cryptographic Retail QR Deep-Linking & Universal Fallbacks"
echo -e "This stage demonstrates packing signed QR deep-links for retail labels."
echo -e "These URLs degrade gracefully to shelf fallbacks for standard scanners,"
echo -e "but validate cryptographically on enterprise scanners."

# Action 1.1: Pack standard brand-agnostic client URL
prompt_next "Generate Signed Brand-Agnostic URL"
echo -e "${BOLD}Running:${RESET} aegisqr-cli pack-retail --retailer-id aegisqr --sku 1002345 --store-id store-0452 --privkey ... --kid key-1 --out customer_url.txt"

"$AEGISQR_BIN" pack-retail \
  --retailer-id "aegisqr" \
  --sku "1002345" \
  --store-id "store-0452" \
  --privkey "$KEY1_PRIV" \
  --kid "key-1" \
  --out "$DEMO_SCRATCH/customer_url.txt"

echo -e "\n${BOLD}Generated URL Content:${RESET}"
cat "$DEMO_SCRATCH/customer_url.txt"
echo ""

# Action 1.2: Pack with Custom Enterprise URL
prompt_next "Generate Custom Enterprise URL with Dynamic Query Parameter Appending"
echo -e "${BOLD}Running:${RESET} aegisqr-cli pack-retail --base-url \"https://my-enterprise.com/product/info?v=2\" --privkey ... --out custom_url.txt"

"$AEGISQR_BIN" pack-retail \
  --retailer-id "aegisqr" \
  --sku "1002345" \
  --store-id "store-0452" \
  --base-url "https://my-enterprise.com/product/info?v=2" \
  --privkey "$KEY1_PRIV" \
  --kid "key-1" \
  --out "$DEMO_SCRATCH/custom_url.txt"

echo -e "\n${BOLD}Generated Custom Enterprise URL Content:${RESET}"
cat "$DEMO_SCRATCH/custom_url.txt"
echo ""

# Action 1.3: Cryptographic Offline Verification
prompt_next "Perform Cryptographic Offline Verification"
echo -e "${BOLD}Running:${RESET} aegisqr-cli verify-retail --url-file custom_url.txt --pubkey ... --kid key-1"

if "$AEGISQR_BIN" verify-retail \
  --url-file "$DEMO_SCRATCH/custom_url.txt" \
  --pubkey "$KEY1_PUB" \
  --kid "key-1"; then
    print_success "Cryptographic offline validation succeeded!"
else
    print_error "Validation failed."
fi

# ------------------------------------------------------------------------------
# STAGE 2: Active Associate Gating & Key Rotation
# ------------------------------------------------------------------------------
print_header "STAGE 2: Active Associate Gating & Key Rotation"
echo -e "This stage shows how we restrict shelf-label information to store associates."
echo -e "Access must fail closed unless a secure associate SSO session is simulated."

# Action 2.1: Pack an Associate-Gated QR Code
prompt_next "Generate Gated Associate URL"
"$AEGISQR_BIN" pack-retail \
  --retailer-id "aegisqr" \
  --sku "1002345" \
  --store-id "store-0452" \
  --role "associate" \
  --privkey "$KEY1_PRIV" \
  --kid "key-1" \
  --out "$DEMO_SCRATCH/associate_url.txt"

echo -e "\n${BOLD}Generated Gated URL Content:${RESET}"
cat "$DEMO_SCRATCH/associate_url.txt"
echo ""

# Action 2.2: Fail-Closed Gating
prompt_next "Attempt Standard Scanning (Expected to Fail Closed)"
echo -e "${BOLD}Running:${RESET} aegisqr-cli verify-retail --url-file associate_url.txt --pubkey ... --kid key-1"

if "$AEGISQR_BIN" verify-retail \
  --url-file "$DEMO_SCRATCH/associate_url.txt" \
  --pubkey "$KEY1_PUB" \
  --kid "key-1" 2>"$DEMO_SCRATCH/gate_err.txt"; then
    print_error "Security vulnerability: Gated associate URL succeeded without SSO session!"
else
    print_success "Access Denied by default. System failed closed securely!"
    echo -e "${RED}Terminal Error Output:${RESET}"
    cat "$DEMO_SCRATCH/gate_err.txt"
fi

# Action 2.3: Authenticated Associate Scan
prompt_next "Scan with Active Associate Authentication Session"
echo -e "${BOLD}Running:${RESET} aegisqr-cli verify-retail --url-file associate_url.txt --pubkey ... --kid key-1 --authenticated-associate"

if "$AEGISQR_BIN" verify-retail \
  --url-file "$DEMO_SCRATCH/associate_url.txt" \
  --pubkey "$KEY1_PUB" \
  --kid "key-1" \
  --authenticated-associate; then
    print_success "SSO session verified. Associate access granted successfully!"
else
    print_error "Associate verification failed."
fi

# ------------------------------------------------------------------------------
# STAGE 3: AICX Retail Knowledge Packaging (`.aicx`)
# ------------------------------------------------------------------------------
print_header "STAGE 3: AICX Retail Knowledge Packaging (.aicx)"
echo -e "We package planograms, manuals, and datasets into a single,"
echo -e "highly optimized AI knowledge capsule (`.aicx`) format."

prompt_next "Generate Store Knowledge Package"
mkdir -p "$DEMO_SCRATCH/fixtures/retail_catalog"
echo "Store 0452 Dog Food Feeding Recommendations." > "$DEMO_SCRATCH/fixtures/retail_catalog/feeding_guide.txt"
echo '{"aisle": "A5", "bay": "B2", "sku": "1002345"}' > "$DEMO_SCRATCH/fixtures/retail_catalog/planogram.json"

echo -e "${BOLD}Running:${RESET} aicx-cli pack demo_scratch/fixtures/retail_catalog --out catalog.aicx --profile retail-knowledge-pack"

"$AICX_BIN" pack \
  "$DEMO_SCRATCH/fixtures/retail_catalog" \
  --out "$DEMO_SCRATCH/catalog.aicx" \
  --profile "retail-knowledge-pack"

print_success "Knowledge package catalog.aicx generated successfully."

prompt_next "Inspect Knowledge Package Manifest"
echo -e "${BOLD}Running:${RESET} aicx-cli inspect catalog.aicx"
"$AICX_BIN" inspect "$DEMO_SCRATCH/catalog.aicx"

# ------------------------------------------------------------------------------
# STAGE 4: Secure Capsule Encryption & Sidecar Autodiscovery
# ------------------------------------------------------------------------------
print_header "STAGE 4: Secure Capsule Encryption & Sidecar Autodiscovery"
echo -e "AegisQR integrates with AICX archives by performing autodiscovery of"
echo -e "security sidecars, loading risk profile indicators, and cryptographically sealing the capsule."

prompt_next "Encrypt Capsule with Automated Sidecar Discovery"

# Create a companion sidecar file alongside the catalog.aicx archive
cat <<EOF > "$DEMO_SCRATCH/catalog.aicx.sidecar.json"
{
  "sidecar": {
    "file_summaries": [],
    "risk_hints": ["Contains private corporate inventory maps"],
    "entrypoint_candidates": ["planogram.json"],
    "query_hints": ["planogram"]
  },
  "manifest_digest": "5f95b583f7b9f3458ef8a8cd7a8d0f02",
  "sidecar_digest": "a98dfb9183dfd8ee911ce28f8ac23ce1",
  "archive_digest": "ab43cf718fcd0e34b9d0349ef83cdab1"
}
EOF

echo -e "${BOLD}Running:${RESET} aegisqr-cli pack catalog.aicx --out catalog.aqr --aicx --passphrase-stdin"
echo "demo-passphrase" | "$AEGISQR_BIN" pack \
  "$DEMO_SCRATCH/catalog.aicx" \
  --out "$DEMO_SCRATCH/catalog.aqr" \
  --aicx \
  --passphrase-stdin

print_success "Capsule catalog.aqr encrypted and written."

prompt_next "Inspect Capsule Security Profile & Risk Level"
echo -e "${BOLD}Running:${RESET} aegisqr-cli inspect catalog.aqr"
"$AEGISQR_BIN" inspect "$DEMO_SCRATCH/catalog.aqr"

# ------------------------------------------------------------------------------
# STAGE 5: Low-Bandwidth Air-Gapped Transport via Sequential QR Packets
# ------------------------------------------------------------------------------
print_header "STAGE 5: Low-Bandwidth Air-Gapped Transport via Sequential QR Packets"
echo -e "This stage splits the secure capsule into scannable chunks for physical"
echo -e "camera transport, and subsequently reassembles them with perfect bit-for-bit fidelity."

prompt_next "Export Secure Capsule to QR Packets"
mkdir -p "$DEMO_SCRATCH/qr_packets"
echo -e "${BOLD}Running:${RESET} aegisqr-cli export qr catalog.aqr --out qr_packets --packet-size 512"

"$AEGISQR_BIN" export qr \
  "$DEMO_SCRATCH/catalog.aqr" \
  --out "$DEMO_SCRATCH/qr_packets" \
  --packet-size "512"

echo -e "\n${BOLD}Generated QR Packet Chunks:${RESET}"
ls -lh "$DEMO_SCRATCH/qr_packets"

prompt_next "Reassemble Capsule from Scanned QR Packets"
echo -e "${BOLD}Running:${RESET} aegisqr-cli import qr qr_packets --out rebuilt.aqr"

"$AEGISQR_BIN" import qr \
  "$DEMO_SCRATCH/qr_packets" \
  --out "$DEMO_SCRATCH/rebuilt.aqr"

print_success "Capsule successfully reassembled."

prompt_next "Verify Cryptographic Integrity of Reassembled Capsule"
SHA_ORIG=$(sha256sum "$DEMO_SCRATCH/catalog.aqr" | awk '{print $1}')
SHA_REBUILT=$(sha256sum "$DEMO_SCRATCH/rebuilt.aqr" | awk '{print $1}')

echo -e "Original Capsule Hash:  ${BOLD}${SHA_ORIG}${RESET}"
echo -e "Reassembled Capsule Hash: ${BOLD}${SHA_REBUILT}${RESET}"

if [ "$SHA_ORIG" = "$SHA_REBUILT" ]; then
    print_success "Bit-for-bit validation complete! Both hashes match perfectly."
else
    print_error "Hash mismatch detected! Data corruption occurred."
fi

# ------------------------------------------------------------------------------
# CLEANUP
# ------------------------------------------------------------------------------
print_header "CLEANUP: Restoring Environment"
prompt_next "Clean Up Generated Scratch Files"
rm -rf "$DEMO_SCRATCH"
print_success "Scratch files removed. Demo runbook execution successfully completed!"
echo -e "================================================================================\n"
