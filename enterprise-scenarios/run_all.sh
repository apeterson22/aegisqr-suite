#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
REPORTS_DIR="$SCRIPT_DIR/reports"
VENV_DIR="$SCRIPT_DIR/.venv"
PYTHON_BIN="$VENV_DIR/bin/python3"
PYTEST_RUNNER="python3"

mkdir -p "$REPORTS_DIR"

echo "=== Compiling sibling repositories in release mode ==="

echo "Building aicx..."
cd "$REPO_ROOT/aicx"
"$HOME/.cargo/bin/cargo" build --release 2>&1 | tee "$REPORTS_DIR/aicx-build.log"

echo "Building AegisQR..."
cd "$REPO_ROOT/AegisQR"
"$HOME/.cargo/bin/cargo" build --release 2>&1 | tee "$REPORTS_DIR/aegisqr-build.log"

cd "$SCRIPT_DIR"

echo "=== Installing python scenario dependencies ==="
if [ -d "$VENV_DIR" ] && { [ ! -x "$PYTHON_BIN" ] || [ ! -f "$VENV_DIR/bin/activate" ]; }; then
    rm -rf "$VENV_DIR"
fi
if [ -d "$VENV_DIR" ] && ! "$PYTHON_BIN" -m pip --version >/dev/null 2>&1; then
    rm -rf "$VENV_DIR"
fi
if [ ! -d "$VENV_DIR" ]; then
    if python3 -m venv "$VENV_DIR" >/dev/null 2>&1; then
        source "$VENV_DIR/bin/activate"
        python3 -m pip install pytest --quiet
        PYTEST_RUNNER="python3"
    else
        rm -rf "$VENV_DIR"
        if ! python3 -m pytest --version >/dev/null 2>&1; then
            python3 -m pip install pytest --quiet --break-system-packages
        fi
    fi
else
    source "$VENV_DIR/bin/activate"
    python3 -m pip install pytest --quiet
fi

echo "=== Executing scenario test suite ==="
REPORT_FILE="$REPORTS_DIR/scenario_report_$(date +%Y%m%d_%H%M%S).txt"
"$PYTEST_RUNNER" -m pytest -v scenario_tests.py --junitxml "$REPORTS_DIR/pytest-junit.xml" 2>&1 | tee "$REPORT_FILE"
cp "$REPORT_FILE" "$REPORTS_DIR/pytest.log"

echo ""
echo "=== Report written to $REPORT_FILE ==="
