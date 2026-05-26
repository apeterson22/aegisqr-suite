#!/usr/bin/env bash
# ==============================================================================
#                 🛡️ AegisQR + AICX Suite Uninstaller Script 📦
# ==============================================================================
set -euo pipefail

# ANSI color codes
BOLD="\033[1m"
GREEN="\033[32m"
YELLOW="\033[33m"
RESET="\033[0m"

echo -e "${BOLD}--- AegisQR & AICX Unified Suite Uninstaller ---${RESET}"

# Determine target directories
PATHS=(
    "/usr/local/bin/aegisqr"
    "/usr/local/bin/aicx"
    "$HOME/.local/bin/aegisqr"
    "$HOME/.local/bin/aicx"
)

for file in "${PATHS[@]}"; do
    if [ -f "$file" ]; then
        if rm "$file" 2>/dev/null; then
            echo -e "${GREEN}✔ Removed $file${RESET}"
        else
            echo -e "${YELLOW}ℹ Failed to remove $file directly (requires sudo?)${RESET}"
        fi
    fi
done

echo -e "\n${BOLD}${GREEN}🎉 AegisQR Suite uninstallation completed!${RESET}"
