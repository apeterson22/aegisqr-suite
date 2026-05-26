#!/usr/bin/env bash
set -euo pipefail

BOLD="\033[1m"
GREEN="\033[32m"
RED="\033[31m"
RESET="\033[0m"

echo -e "${BOLD}--- Verification: Checking Installed Commands ---${RESET}"

# Update path to search /usr/local/bin and local user local bin
export PATH="/usr/local/bin:$HOME/.local/bin:$PATH"

FAILED=false

if command -v aegisqr >/dev/null; then
    echo -e "${GREEN}✔ aegisqr is available at $(command -v aegisqr)${RESET}"
    aegisqr --version
else
    echo -e "${RED}✖ aegisqr is NOT found in PATH${RESET}"
    FAILED=true
fi

if command -v aicx >/dev/null; then
    echo -e "${GREEN}✔ aicx is available at $(command -v aicx)${RESET}"
    aicx --version
else
    echo -e "${RED}✖ aicx is NOT found in PATH${RESET}"
    FAILED=true
fi

if [ "$FAILED" = true ]; then
    echo -e "${RED}✖ Verification failed! One or both commands are missing.${RESET}"
    exit 1
else
    echo -e "${GREEN}✔ Verification succeeded! Suite is fully functional.${RESET}"
    exit 0
fi
