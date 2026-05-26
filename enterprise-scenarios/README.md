# Cross-Repository Integration Scenario Test Harness

This directory contains the black-box cross-repository integration suite for **AICX** and **AegisQR**.

## Purpose

The harness validates 12 enterprise retail and security scenarios against the compiled release binaries of both projects without internal mocks.

## Fixture and report layout

```text
enterprise-scenarios/
  fixtures/
    retail_catalog/
    store_0452/
    scoutai_prompts/
    planograms/
  reports/
```

`run_all.sh` recreates the Python virtual environment when needed and writes build/test artifacts under `enterprise-scenarios/reports/`.

## Scenario list

1. Customer retail QR scan
2. Associate retail QR scan
3. AICX retail knowledge pack
4. AICX wrapped by AegisQR
5. QR packet export/import
6. Tamper detection
7. Offline store knowledge pack
8. Auto-execute denied by default
9. Standard QR scanner compatibility
10. AICX sidecar discovery
11. Retail key rotation / unknown key
12. Large-file streaming and bounded memory

## Execution

Run the full suite from this directory:

```bash
./run_all.sh
```

The script:

1. Rebuilds `aicx-cli` and `aegisqr-cli` in release mode.
2. Recreates `.venv/` if the local interpreter is stale or unusable.
3. Runs the Python `pytest` scenarios.
4. Writes logs and JUnit output to `reports/`.

## Report output

- `reports/aicx-build.log`
- `reports/aegisqr-build.log`
- `reports/pytest.log`
- `reports/pytest-junit.xml`
- `reports/scenario_report_YYYYMMDD_HHMMSS.txt` — timestamped full test output
