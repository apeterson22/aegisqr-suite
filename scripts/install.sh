#!/usr/bin/env bash
# ==============================================================================
#                 🛡️ AegisQR + AICX Suite Installer Script 📦
# ==============================================================================
set -euo pipefail

# ANSI color codes
BOLD="\033[1m"
GREEN="\033[32m"
YELLOW="\033[33m"
RED="\033[31m"
RESET="\033[0m"

echo -e "${BOLD}--- AegisQR & AICX Unified Suite Installer ---${RESET}"

# Determine paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Define binary sources
AEGISQR_SRC="$REPO_ROOT/AegisQR/target/release/aegisqr-cli"
AICX_SRC="$REPO_ROOT/aicx/target/release/aicx-cli"

# Confirm binaries exist
if [ ! -f "$AEGISQR_SRC" ] || [ ! -f "$AICX_SRC" ]; then
    echo -e "${RED}✖ Error: Core binaries not found. Please compile both repositories in release mode first!${RESET}"
    exit 1
fi

# Determine target directory
TARGET_DIR="/usr/local/bin"
USE_SUDO=false

if [ "$EUID" -ne 0 ]; then
    # Try writing to /usr/local/bin
    if [ -w "$TARGET_DIR" ]; then
        echo -e "${YELLOW}ℹ Installing to /usr/local/bin without root...${RESET}"
    else
        # Fallback to local user bin
        TARGET_DIR="$HOME/.local/bin"
        echo -e "${YELLOW}ℹ Installing to user local bin ($TARGET_DIR) due to permissions...${RESET}"
        mkdir -p "$TARGET_DIR"
    fi
else
    echo -e "${GREEN}✔ Installing globally to /usr/local/bin...${RESET}"
fi

# Copy binaries
cp "$AEGISQR_SRC" "$TARGET_DIR/aegisqr"
cp "$AICX_SRC" "$TARGET_DIR/aicx"
chmod +x "$TARGET_DIR/aegisqr" "$TARGET_DIR/aicx"

echo -e "${GREEN}✔ Binaries copied and marked executable at $TARGET_DIR.${RESET}"

# Verify installation
echo -e "\n${BOLD}Verifying installation...${RESET}"
export PATH="$TARGET_DIR:$PATH"

if command -v aegisqr >/dev/null && command -v aicx >/dev/null; then
    AEGISQR_VER=$(aegisqr --version)
    AICX_VER=$(aicx --version)
    echo -e "${GREEN}✔ aegisqr installed: $AEGISQR_VER${RESET}"
    echo -e "${GREEN}✔ aicx installed: $AICX_VER${RESET}"
    echo -e "\n${BOLD}${GREEN}🎉 Unified AegisQR Suite installation successfully completed!${RESET}"
else
    echo -e "${RED}✖ Verification failed. Please ensure $TARGET_DIR is in your PATH environment variable.${RESET}"
    exit 1
fi
