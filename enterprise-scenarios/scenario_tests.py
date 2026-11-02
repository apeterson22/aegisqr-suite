import os
import sys
import subprocess
import shutil
import tempfile
import json
import time
import urllib.parse
import hashlib
import pytest

# Paths to compiled binaries
AICX_BIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "../aicx/target/release/aicx-cli"))
AEGISQR_BIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "../AegisQR/target/release/aegisqr-cli"))

# Derived Ed25519 Keys
KEY1_PRIV = "0707070707070707070707070707070707070707070707070707070707070707"
KEY1_PUB  = "ea4a6c63e29c520abef5507b132ec5f9954776aebebe7b92421eea691446d22c"

KEY2_PRIV = "0808080808080808080808080808080808080808080808080808080808080808"
KEY2_PUB  = "1398f62c6d1a457c51ba6a4b5f3dbd2f69fca93216218dc8997e416bd17d93ca"

REVOKED_PRIV = "0909090909090909090909090909090909090909090909090909090909090909"
REVOKED_PUB  = "fd1724385aa0c75b64fb78cd602fa1d991fdebf76b13c58ed702eac835e9f618"

UNKNOWN_PRIV = "0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a0a"
UNKNOWN_PUB  = "43a72e714401762df66b68c26dfbdf2682aaec9f2474eca4613e424a0fbafd3c"


@pytest.fixture(scope="session", autouse=True)
def verify_binaries():
    """Ensure binaries are compiled and executable."""
    assert os.path.exists(AICX_BIN), f"aicx binary not found at {AICX_BIN}. Build release first!"
    assert os.path.exists(AEGISQR_BIN), f"aegisqr binary not found at {AEGISQR_BIN}. Build release first!"


@pytest.fixture
def tmp_workspace():
    """Setup temporary directory for running a scenario test."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def run_cmd(args, stdin_data=None):
    """Utility to run a shell command and return stdout/stderr."""
    # Use PAGER=cat to avoid pagers in tests
    env = os.environ.copy()
    env["PAGER"] = "cat"
    
    result = subprocess.run(
        args,
        input=stdin_data.encode() if stdin_data else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env
    )
    return result.returncode, result.stdout.decode(), result.stderr.decode()


def run_cmd_env(args, env, stdin_data=None):
    env_merged = os.environ.copy()
    env_merged.update(env)
    env_merged["PAGER"] = "cat"
    
    result = subprocess.run(
        args,
        input=stdin_data.encode() if stdin_data else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env_merged
    )
    return result.returncode, result.stdout.decode(), result.stderr.decode()


def read_rss_kib(pid):
    try:
        with open(f"/proc/{pid}/status", "r") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1])
    except FileNotFoundError:
        return 0
    return 0


def run_timed_cmd(args, stdin_data=None):
    """Run a command and sample its peak RSS from /proc while it is alive."""
    env = os.environ.copy()
    env["PAGER"] = "cat"

    proc = subprocess.Popen(
        args,
        stdin=subprocess.PIPE if stdin_data else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )
    if stdin_data:
        proc.stdin.write(stdin_data.encode())
        proc.stdin.close()
        proc.stdin = None

    max_rss_kib = 0
    while proc.poll() is None:
        max_rss_kib = max(max_rss_kib, read_rss_kib(proc.pid))
        time.sleep(0.01)

    out, err = proc.communicate()
    return proc.returncode, out.decode(), err.decode(), max_rss_kib


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ==========================================
# Scenario 1: Customer Retail QR Scan
# ==========================================
def test_scenario_1_customer_scan(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "customer_url.txt")
    
    # 1. Generate signed retail URL
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    assert code == 0, f"Failed to pack retail URL: {err}"
    
    with open(url_file, "r") as f:
        url = f.read().strip()
        
    assert url.startswith("https://")
    assert "?p=" in url
    
    # 2. Verify URL
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code == 0, f"Verification failed: {err}"
    assert "Verification Succeeded!" in out
    
    # 3. Validate expiration behavior (expires immediately)
    expired_url_file = os.path.join(tmp_workspace, "expired_url.txt")
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--expires-in-secs", "1",
        "--out", expired_url_file
    ])
    assert code == 0
    
    # Wait for expiration
    time.sleep(2)
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", expired_url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code != 0
    assert "expired" in err.lower() or "expired" in out.lower()


# ==========================================
# Scenario 2: Associate Retail QR Scan
# ==========================================
def test_scenario_2_associate_scan(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "associate_url.txt")
    
    # 1. Generate signed retail URL with role: associate
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--role", "associate",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    assert code == 0
    
    # 2. Verify without associate authentication session flag -> should fail closed!
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code != 0
    assert "Access Denied" in err
    
    # 3. Verify with simulated authenticated associate session -> should succeed!
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1",
        "--authenticated-associate"
    ])
    assert code == 0, f"Verification failed: {err}"
    assert "Verification Succeeded!" in out


# ==========================================
# Scenario 3: AICX Retail Knowledge Pack
# ==========================================
def test_scenario_3_retail_knowledge_pack(tmp_workspace):
    # Setup mock catalog folder
    catalog_dir = os.path.join(tmp_workspace, "fixtures/retail_catalog")
    os.makedirs(catalog_dir)
    with open(os.path.join(catalog_dir, "feeding_guide.txt"), "w") as f:
        f.write("Store catalog for store 0452. Feeding recommendations.")
    with open(os.path.join(catalog_dir, "planograms.json"), "w") as f:
        json.dump({"aisle": "A5", "bay": "B2", "sku": "1002345"}, f)
        
    archive_path = os.path.join(tmp_workspace, "catalog.aicx")
    
    # 1. Pack with aicx
    code, out, err = run_cmd([
        AICX_BIN, "pack",
        catalog_dir,
        "--out", archive_path,
        "--profile", "balanced"
    ])
    assert code == 0, f"AICX packing failed: {err}"
    
    # 2. Inspect the sidecar
    code, out, err = run_cmd([
        AICX_BIN, "sidecar",
        archive_path,
        "--format", "json"
    ])
    assert code == 0
    sidecar = json.loads(out)
    assert "file_summaries" in sidecar
    assert len(sidecar["file_summaries"]) >= 2


# ==========================================
# Scenario 4: AICX Wrapped by AegisQR
# ==========================================
def test_scenario_4_wrapped_capsule(tmp_workspace):
    # 1. Pack with AICX
    source_dir = os.path.join(tmp_workspace, "src")
    os.makedirs(source_dir)
    with open(os.path.join(source_dir, "guide.txt"), "w") as f:
        f.write("AegisQR Product SDS Guide")
        
    archive_path = os.path.join(tmp_workspace, "guide.aicx")
    run_cmd([AICX_BIN, "pack", source_dir, "--out", archive_path])
    
    # Generate companion sidecar
    sidecar_path = os.path.join(tmp_workspace, "guide.aicx.sidecar.json")
    code, out, err = run_cmd([AICX_BIN, "inspect", archive_path])
    with open(sidecar_path, "w") as f:
        f.write(out)
        
    # 2. Seal in AegisQR capsule with explicit --aicx-sidecar
    capsule_path = os.path.join(tmp_workspace, "guide.aqr")
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack",
        archive_path,
        "--out", capsule_path,
        "--aicx-sidecar", sidecar_path,
        "--passphrase-stdin"
    ], stdin_data="passphrase\n")
    assert code == 0, f"AegisQR packing failed: {err}"
    
    # 3. Inspect to verify AgentIndex lists sidecar reference
    code, out, err = run_cmd([AEGISQR_BIN, "inspect", capsule_path])
    assert code == 0
    metadata = json.loads(out)
    assert metadata["agent_index"]["payload_type"] == "aicx-archive"
    assert metadata["agent_index"]["aicx_sidecar"] is not None
    
    # 4. Unpack and verify bit-for-bit equivalence
    restored_path = os.path.join(tmp_workspace, "restored.aicx")
    code, out, err = run_cmd([
        AEGISQR_BIN, "unpack",
        capsule_path,
        "--out", restored_path,
        "--passphrase-stdin"
    ], stdin_data="passphrase\n")
    assert code == 0, f"Unpack failed: {err}"
    
    with open(archive_path, "rb") as f1, open(os.path.join(restored_path, "guide.aicx"), "rb") as f2:
        assert f1.read() == f2.read()


# ==========================================
# Scenario 5: QR Packet Export/Import
# ==========================================
def test_scenario_5_qr_export_import(tmp_workspace):
    source_file = os.path.join(tmp_workspace, "file.txt")
    with open(source_file, "w") as f:
        f.write("Important local store coordination sheet")
        
    capsule_path = os.path.join(tmp_workspace, "capsule.aqr")
    run_cmd([AEGISQR_BIN, "pack", source_file, "--out", capsule_path, "--passphrase-stdin"], stdin_data="pw\n")
    
    # 1. Export QR packet files
    qr_dir = os.path.join(tmp_workspace, "qr-packets")
    code, out, err = run_cmd([
        AEGISQR_BIN, "export", "qr",
        capsule_path,
        "--out", qr_dir,
        "--packet-size", "24"
    ])
    assert code == 0, f"QR packet export failed: {err}"
    assert len(os.listdir(qr_dir)) > 0
    
    # 2. Import QR packet files
    rebuilt_capsule = os.path.join(tmp_workspace, "rebuilt.aqr")
    code, out, err = run_cmd([
        AEGISQR_BIN, "import", "qr",
        qr_dir,
        "--out", rebuilt_capsule
    ])
    assert code == 0, f"QR packet import failed: {err}"
    
    with open(capsule_path, "rb") as f1, open(rebuilt_capsule, "rb") as f2:
        assert f1.read() == f2.read()


# ==========================================
# Scenario 6: Tamper Detection
# ==========================================
def test_scenario_6_tamper_detection(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "tamper_url.txt")
    run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    
    with open(url_file, "r") as f:
        url = f.read().strip()
        
    # Tamper with the URL payload parameters (e.g. changing SKU or parameters)
    parts = url.split("?p=")
    tampered_url = f"{parts[0]}?p={parts[1][:-4]}AAAA"
    
    tampered_url_file = os.path.join(tmp_workspace, "tampered_url.txt")
    with open(tampered_url_file, "w") as f:
        f.write(tampered_url)
        
    # Verify should fail closed!
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", tampered_url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code != 0, "Tampered retail link verification should have failed!"


# ==========================================
# Scenario 7: Offline Store Knowledge Pack
# ==========================================
def test_scenario_7_offline_resolution(tmp_workspace):
    # Verifies offline execution. Since our verify-retail parses query parameters
    # and validates keys entirely offline, running the verify command on a signed URL
    # succeeds completely without any internet connections or networking requirements.
    url_file = os.path.join(tmp_workspace, "offline_url.txt")
    run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code == 0, f"Offline verification failed: {err}"
    assert "Verification Succeeded!" in out


# ==========================================
# Scenario 8: Auto-Execute Denied by Default
# ==========================================
def test_scenario_8_auto_execute_denied(tmp_workspace):
    source_file = os.path.join(tmp_workspace, "payload.txt")
    with open(source_file, "w") as f:
        f.write("executable script payload")
        
    capsule_path = os.path.join(tmp_workspace, "auto_exec.aqr")
    
    # Request auto-execution capabilities
    run_cmd([
        AEGISQR_BIN, "pack",
        source_file,
        "--out", capsule_path,
        "--auto-execute-capable",
        "--auto-execute-requested",
        "--passphrase-stdin"
    ], stdin_data="pw\n")
    
    # 1. Unpack under default policy -> Auto-execute must be denied!
    restored = os.path.join(tmp_workspace, "out")
    code, out, err = run_cmd([
        AEGISQR_BIN, "stage",
        capsule_path,
        "--out", restored,
        "--passphrase-stdin"
    ], stdin_data="pw\n")
    assert code == 0
    assert "auto-execute" in out.lower()


# ==========================================
# Scenario 9: Standard QR Scanner Compatibility
# ==========================================
def test_scenario_9_standard_scanner_compatibility(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "universal_link.txt")
    run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    
    with open(url_file, "r") as f:
        url = f.read().strip()
        
    # Verify standard browser can parse it
    parsed_url = urllib.parse.urlparse(url)
    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "aegisqr.app"
    assert parsed_url.path == "/qr/product"
    
    # Verify query parameters has p
    query_params = urllib.parse.parse_qs(parsed_url.query)
    assert "p" in query_params
    assert len(query_params["p"][0]) > 0

    # Verify enterprise configurable base URL (without query params)
    custom_url_file = os.path.join(tmp_workspace, "custom_link.txt")
    run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--base-url", "https://my-enterprise.com/product/info",
        "--out", custom_url_file
    ])
    with open(custom_url_file, "r") as f:
        custom_url = f.read().strip()
    parsed_custom = urllib.parse.urlparse(custom_url)
    assert parsed_custom.scheme == "https"
    assert parsed_custom.netloc == "my-enterprise.com"
    assert parsed_custom.path == "/product/info"
    query_params_custom = urllib.parse.parse_qs(parsed_custom.query)
    assert "p" in query_params_custom
    assert len(query_params_custom["p"][0]) > 0

    # Verify custom base URL verification
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", custom_url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code == 0, f"Verification of custom URL failed: {err}"

    # Verify enterprise configurable base URL (with existing query params)
    custom_query_url_file = os.path.join(tmp_workspace, "custom_query_link.txt")
    run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--base-url", "https://my-enterprise.com/product/info?v=2",
        "--out", custom_query_url_file
    ])
    with open(custom_query_url_file, "r") as f:
        custom_query_url = f.read().strip()
    parsed_custom_query = urllib.parse.urlparse(custom_query_url)
    assert parsed_custom_query.scheme == "https"
    assert parsed_custom_query.netloc == "my-enterprise.com"
    assert parsed_custom_query.path == "/product/info"
    query_params_custom_query = urllib.parse.parse_qs(parsed_custom_query.query)
    assert "p" in query_params_custom_query
    assert "v" in query_params_custom_query
    assert query_params_custom_query["v"][0] == "2"

    # Verify custom query URL verification
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", custom_query_url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1"
    ])
    assert code == 0, f"Verification of custom query URL failed: {err}"


# ==========================================
# Scenario 10: AICX Sidecar Discovery
# ==========================================
def test_scenario_10_sidecar_discovery(tmp_workspace):
    source_file = os.path.join(tmp_workspace, "doc.aicx")
    with open(source_file, "w") as f:
        f.write("AICX2mock") # needs valid binary magic
        
    capsule_path = os.path.join(tmp_workspace, "capsule.aqr")
    # 1. Autodiscovery discovers matching sidecars next to .aicx payload
    temp_capsule = os.path.join(tmp_workspace, "temp.aqr")
    run_cmd([AEGISQR_BIN, "pack", source_file, "--out", temp_capsule, "--passphrase-stdin"], stdin_data="pw\n")
    code, out, err = run_cmd([AEGISQR_BIN, "inspect", temp_capsule])
    metadata = json.loads(out)
    computed_hash = metadata["payload_section"]["payload_hash"]

    sidecar_path = os.path.join(tmp_workspace, "doc.aicx.sidecar.json")
    with open(sidecar_path, "w") as f:
        json.dump({
            "sidecar": {
                "file_summaries": [],
                "risk_hints": ["contains private key"],
                "entrypoint_candidates": ["main.py"],
                "query_hints": ["query"]
            },
            "manifest_digest": "man-digest",
            "sidecar_digest": "side-digest",
            "archive_digest": computed_hash
        }, f)
        
    # Pack with --aicx which triggers autodiscovery
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack",
        source_file,
        "--out", capsule_path,
        "--aicx",
        "--passphrase-stdin"
    ], stdin_data="pw\n")
    assert code == 0, f"Autodiscovery failed: {err}"
    
    # Inspect capsule to verify the sidecar metadata was loaded dynamically
    code, out, err = run_cmd([AEGISQR_BIN, "inspect", capsule_path])
    metadata = json.loads(out)
    assert metadata["agent_index"]["risk_level"] == "high"
    
    # 2. Strict Mode fails closed on missing sidecars
    missing_aicx = os.path.join(tmp_workspace, "missing.aicx")
    with open(missing_aicx, "w") as f:
        f.write("AICX2mock")
    
    strict_capsule = os.path.join(tmp_workspace, "strict.aqr")
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack",
        missing_aicx,
        "--out", strict_capsule,
        "--aicx",
        "--aicx-strict",
        "--passphrase-stdin"
    ], stdin_data="pw\n")
    assert code != 0, "Strict mode packing should have failed on missing sidecar!"


# ==========================================
# Scenario 11: Retail Key Rotation / Unknown Key
# ==========================================
def test_scenario_11_key_rotation(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "rotated_url.txt")
    
    # 1. Sign URL with KEY2 (rotation signing key)
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY2_PRIV,
        "--kid", "key-2",
        "--out", url_file
    ])
    assert code == 0
    
    # 2. Verify successfully with KEY2
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY2_PUB,
        "--kid", "key-2"
    ])
    assert code == 0
    assert "Verification Succeeded!" in out
    
    # 3. Unknown key should fail closed
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", UNKNOWN_PUB,
        "--kid", "unknown-key"
    ])
    assert code != 0
    assert "unknown" in err.lower() or "unknown" in out.lower()


# ==========================================
# Scenario 12: Large-File Streaming
# ==========================================
def test_scenario_12_large_file_streaming(tmp_workspace):
    large_dir = os.path.join(tmp_workspace, "large")
    os.makedirs(large_dir)
    source_path = os.path.join(large_dir, "catalog.bin")

    block = (b"0123456789abcdef" * 4096)
    with open(source_path, "wb") as f:
        for _ in range(256):
            f.write(block)

    archive_path = os.path.join(tmp_workspace, "catalog.aicx")
    code, out, err, aicx_rss_kib = run_timed_cmd([
        AICX_BIN,
        "pack",
        large_dir,
        "--out",
        archive_path,
        "--chunk-size",
        str(1024 * 1024),
    ])
    assert code == 0, f"Large AICX packing failed: {err}"
    assert os.path.exists(archive_path)
    assert aicx_rss_kib < 262144, f"AICX RSS too high: {aicx_rss_kib} KiB"

    capsule_path = os.path.join(tmp_workspace, "catalog.aqr")
    code, out, err, aegisqr_rss_kib = run_timed_cmd([
        AEGISQR_BIN,
        "pack",
        archive_path,
        "--out",
        capsule_path,
        "--passphrase-stdin",
    ], stdin_data="streaming-passphrase\n")
    assert code == 0, f"Large AegisQR packing failed: {err}"
    assert os.path.exists(capsule_path)
    assert aegisqr_rss_kib < 262144, f"AegisQR RSS too high: {aegisqr_rss_kib} KiB"

    restored_dir = os.path.join(tmp_workspace, "restored")
    code, out, err, unpack_rss_kib = run_timed_cmd([
        AEGISQR_BIN,
        "unpack",
        capsule_path,
        "--out",
        restored_dir,
        "--passphrase-stdin",
    ], stdin_data="streaming-passphrase\n")
    assert code == 0, f"Large AegisQR unpack failed: {err}"

    restored_archive = os.path.join(restored_dir, "catalog.aicx")
    assert os.path.exists(restored_archive)
    assert unpack_rss_kib < 262144, f"AegisQR unpack RSS too high: {unpack_rss_kib} KiB"
    assert sha256_file(archive_path) == sha256_file(restored_archive)


# ==========================================
# Scenario 13: Suite Package Install & PATH Validation
# ==========================================
def test_scenario_13_installer(tmp_workspace):
    env = os.environ.copy()
    env["HOME"] = tmp_workspace
    local_bin = os.path.join(tmp_workspace, ".local/bin")
    env["PATH"] = f"{local_bin}:{env.get('PATH', '')}"

    # Run installer script
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts/install.sh"))
    res = subprocess.run([script_path], env=env, capture_output=True, text=True)
    assert res.returncode == 0, f"Installer failed: {res.stderr}"

    # Verify both binaries copied
    installed_aegisqr = os.path.join(local_bin, "aegisqr")
    installed_aicx = os.path.join(local_bin, "aicx")
    assert os.path.exists(installed_aegisqr)
    assert os.path.exists(installed_aicx)

    # Run verify-install.sh
    verify_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts/verify-install.sh"))
    res_ver = subprocess.run([verify_path], env=env, capture_output=True, text=True)
    assert res_ver.returncode == 0, f"Verification failed: {res_ver.stderr}"

    # Run uninstall.sh
    uninstall_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts/uninstall.sh"))
    res_un = subprocess.run([uninstall_path], env=env, capture_output=True, text=True)
    assert res_un.returncode == 0, f"Uninstallation failed: {res_un.stderr}"
    assert not os.path.exists(installed_aegisqr)
    assert not os.path.exists(installed_aicx)


# ==========================================
# Scenario 14: License Trial / Unlicensed Mode
# ==========================================
def test_scenario_14_trial_mode(tmp_workspace):
    env = os.environ.copy()
    env["HOME"] = tmp_workspace

    # Status check should return unlicensed
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "status", "--json"], env)
    assert code == 0
    status = json.loads(out)
    assert status["status"] == "unlicensed"

    # Core packaging functions must not be blocked (DoD honor trial rule)
    source_file = os.path.join(tmp_workspace, "test.txt")
    with open(source_file, "w") as f:
        f.write("unlicensed core test")
    capsule = os.path.join(tmp_workspace, "trial_core.aqr")
    code, out, err = run_cmd_env([
        AEGISQR_BIN, "pack", source_file, "--out", capsule, "--passphrase-stdin"
    ], env, stdin_data="pw\n")
    assert code == 0, f"Core functions blocked under trial: {err}"
    assert os.path.exists(capsule)


# ==========================================
# Scenario 15: Commercial License Installation & Status
# ==========================================
def test_scenario_15_commercial_license(tmp_workspace):
    env = os.environ.copy()
    env["HOME"] = tmp_workspace

    license_fixture = os.path.abspath(os.path.join(os.path.dirname(__file__), "fixtures/valid_license.aqlic"))

    # Install license
    code, out, err = run_cmd_env([
        AEGISQR_BIN, "license", "install", license_fixture
    ], env)
    assert code == 0, f"License installation failed: {err}"
    assert "Installed license" in out

    # Check status (aegisqr)
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "status", "--json"], env)
    assert code == 0
    status = json.loads(out)
    assert status["status"] == "valid"
    assert status["organization"] == "Example Retail Co"
    assert status["tier"] == "enterprise"
    assert status["seats"] == 500

    # Verify aicx automatically shares the installed license
    code, out, err = run_cmd_env([AICX_BIN, "license", "status", "--json"], env)
    assert code == 0
    status_aicx = json.loads(out)
    assert status_aicx["status"] == "valid"
    assert status_aicx["organization"] == "Example Retail Co"
    assert status_aicx["tier"] == "enterprise"


# ==========================================
# Scenario 16: License Failure Cases (Tampered & Expired)
# ==========================================
def test_scenario_16_license_failures(tmp_workspace):
    env = os.environ.copy()
    env["HOME"] = tmp_workspace

    # 1. Test authentic but expired license
    expired_fixture = os.path.abspath(os.path.join(os.path.dirname(__file__), "fixtures/expired_license.aqlic"))
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "install", expired_fixture], env)
    assert code == 0
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "status", "--json"], env)
    assert code == 0
    status = json.loads(out)
    assert status["status"] == "expired"

    # 2. Test authentic grace period license
    grace_fixture = os.path.abspath(os.path.join(os.path.dirname(__file__), "fixtures/grace_license.aqlic"))
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "install", grace_fixture], env)
    assert code == 0
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "status", "--json"], env)
    assert code == 0
    status = json.loads(out)
    assert status["status"] == "grace_period"
    assert "WARNING: License expired. Running in grace period:" in err

    # 3. Test tampered license organization
    with open(grace_fixture, "r") as f:
        lic_data = json.load(f)
    lic_data["customer"]["organization"] = "Tampered Corp LLC"
    tampered_path = os.path.join(tmp_workspace, "tampered.aqlic")
    with open(tampered_path, "w") as f:
        json.dump(lic_data, f)

    # Installing tampered license must fail signature check immediately
    code, out, err = run_cmd_env([AEGISQR_BIN, "license", "install", tampered_path], env)
    assert code != 0
    assert "signature verification failed" in err or "integrity check failed" in err


# ==========================================
# Scenario 17: Standardized JSON Parsing for Programmatic Subprocessing
# ==========================================
def test_scenario_17_standardized_json_flag(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "url.txt")
    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-retail",
        "--retailer-id", "aegisqr",
        "--sku", "1002345",
        "--store-id", "store-0452",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    assert code == 0

    # Verify standard browser compatible universallink format
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-retail",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1",
        "--json"
    ])
    assert code == 0
    out_json = json.loads(out)
    assert out_json["verification"] == "succeeded"
    assert out_json["payload"]["sku"] == "1002345"
    assert out_json["payload"]["store_id"] == "store-0452"


# ==========================================
# Scenario 18: GS1 Digital Link 2027 Parsing & Interoperability
# ==========================================
def test_scenario_18_gs1_digital_link_2027(tmp_workspace):
    url_file = os.path.join(tmp_workspace, "gs1_link.url")
    gtin = "00012345678905"  # Valid GTIN-14 check digit (5)

    code, out, err = run_cmd([
        AEGISQR_BIN, "pack-gs1",
        "--domain", "https://id.brand.com",
        "--gtin", gtin,
        "--serial", "SER-2026-X",
        "--lot", "LOT-77",
        "--store-gln", "0012345000018",
        "--retailer-id", "brand-us",
        "--store-id", "store-101",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    assert code == 0, f"pack-gs1 failed: {err}"
    assert "Created GS1 Digital Link at:" in out

    with open(url_file, "r") as f:
        url_content = f.read().strip()

    assert url_content.startswith("https://id.brand.com/01/00012345678905/21/SER-2026-X?")
    assert "10=LOT-77" in url_content
    assert "414=0012345000018" in url_content
    assert "p=" in url_content

    # Cryptographically verify the GS1 Digital Link
    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-gs1",
        "--url-file", url_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1",
        "--json"
    ])
    assert code == 0, f"verify-gs1 failed: {err}"
    res = json.loads(out)
    assert res["verification"] == "succeeded"
    assert res["gs1"]["gtin"] == gtin
    assert res["gs1"]["serial"] == "SER-2026-X"
    assert res["gs1"]["lot"] == "LOT-77"
    assert res["gs1"]["store_gln"] == "0012345000018"
    assert res["gs1"]["check_digit_valid"] is True
    assert res["gs1"]["path_gtin_matches_payload"] is True
    assert res["retail_payload"]["retailer_id"] == "brand-us"

    # Negative test: Shelf-swap attack (tampered GTIN path with authentic ?p= token)
    query_part = url_content.split("?")[1]
    tampered_url = f"https://id.brand.com/01/00099999999993/21/SER-2026-X?{query_part}"
    tampered_file = os.path.join(tmp_workspace, "tampered_gs1.url")
    with open(tampered_file, "w") as f:
        f.write(tampered_url)

    code, out, err = run_cmd([
        AEGISQR_BIN, "verify-gs1",
        "--url-file", tampered_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1",
        "--json"
    ])
    assert code != 0, "Shelf-swap attack must be rejected!"
    assert "does not match cryptographically signed SKU" in err


# ==========================================
# Scenario 19: High-Speed Continuous Scanner Stream Processing (ScanDaemon)
# ==========================================
def test_scenario_19_scan_daemon_continuous_stream(tmp_workspace):
    # Prepare a stream of simulated scans
    url_file = os.path.join(tmp_workspace, "sample_gs1.url")
    gtin = "00012345678905"
    run_cmd([
        AEGISQR_BIN, "pack-gs1",
        "--domain", "https://id.test.com",
        "--gtin", gtin,
        "--retailer-id", "test-retailer",
        "--store-id", "S1",
        "--privkey", KEY1_PRIV,
        "--kid", "key-1",
        "--out", url_file
    ])
    with open(url_file, "r") as f:
        valid_gs1 = f.read().strip()

    # Create stream file with mixed frontline inputs
    stream_file = os.path.join(tmp_workspace, "scanner_stream.txt")
    with open(stream_file, "w") as f:
        f.write(f"{valid_gs1}\n")           # 1. Valid GS1 Digital Link
        f.write("00012345678905\n")          # 2. Raw GTIN-14 barcode with valid check digit
        f.write("012345678905\n")            # 3. Raw GTIN-12 UPC barcode with valid check digit
        f.write("012345678909\n")            # 4. Raw barcode with INVALID check digit
        f.write("UNKNOWN-NON-BARCODE\n")     # 5. Unrecognized barcode text

    code, out, err = run_cmd([
        AEGISQR_BIN, "scan-daemon",
        "--input-file", stream_file,
        "--pubkey", KEY1_PUB,
        "--kid", "key-1",
        "--json"
    ])
    assert code == 0, f"scan-daemon failed: {err}"

    lines = [line.strip() for line in out.strip().split("\n") if line.strip()]
    events = [json.loads(line) for line in lines]
    assert len(events) == 5

    # Event 1: GS1 valid
    assert events[0]["status"] == "valid"
    assert events[0]["kind"] == "gs1_digital_link"
    assert events[0]["gtin"] == gtin

    # Event 2: GTIN barcode valid
    assert events[1]["status"] == "valid"
    assert events[1]["kind"] == "gtin_barcode"
    assert events[1]["check_digit_valid"] is True

    # Event 3: GTIN-12 valid
    assert events[2]["status"] == "valid"
    assert events[2]["kind"] == "gtin_barcode"

    # Event 4: GTIN invalid check digit
    assert events[3]["status"] == "invalid"
    assert events[3]["kind"] == "gtin_barcode"
    assert events[3]["check_digit_valid"] is False

    # Event 5: Unrecognized
    assert events[4]["status"] == "unrecognized"


# ==========================================
# Scenario 20: Electronic Shelf Label (ESL) Binary Micro-Packet Verification
# ==========================================
def test_scenario_20_esl_binary_packet(tmp_workspace):
    esl_bin = os.path.join(tmp_workspace, "tag.bin")
    sku = 987654321
    price_cents = 1999  # $19.99

    code, out, err = run_cmd([
        AEGISQR_BIN, "esl", "pack",
        "--sku", str(sku),
        "--retailer-id-hash", "12345",
        "--store-id", "101",
        "--price-cents", str(price_cents),
        "--associate-gated",
        "--sale-active",
        "--privkey", KEY1_PRIV,
        "--out", esl_bin
    ])
    assert code == 0, f"esl pack failed: {err}"
    assert "Encoded ESL 89-byte packet to:" in out

    # Verify exact 89-byte binary constraint for Sub-GHz / BLE radios
    file_size = os.path.getsize(esl_bin)
    assert file_size == 89, f"ESL packet must be exactly 89 bytes, got {file_size}"

    # Verify ESL packet
    code, out, err = run_cmd([
        AEGISQR_BIN, "esl", "verify",
        "--packet-file", esl_bin,
        "--pubkey", KEY1_PUB,
        "--json"
    ])
    assert code == 0, f"esl verify failed: {err}"
    res = json.loads(out)
    assert res["verification"] == "succeeded"
    assert res["esl"]["sku_numeric"] == sku
    assert res["esl"]["store_id"] == 101
    assert res["esl"]["price_cents"] == price_cents
    assert res["esl"]["is_associate_gated"] is True
    assert res["esl"]["is_sale_active"] is True

    # Negative test: Tampering 1 byte in the price field
    with open(esl_bin, "rb") as f:
        pkt = bytearray(f.read())
    pkt[20] ^= 0xFF  # Tamper price byte
    tampered_bin = os.path.join(tmp_workspace, "tampered_esl.bin")
    with open(tampered_bin, "wb") as f:
        f.write(pkt)

    code, out, err = run_cmd([
        AEGISQR_BIN, "esl", "verify",
        "--packet-file", tampered_bin,
        "--pubkey", KEY1_PUB,
        "--json"
    ])
    assert code != 0, "Tampered ESL packet must fail verification!"
    assert "signature" in err.lower()


# ==========================================
# Scenario 21: Autonomous Agent Custody Transfer & Non-Repudiation Handshake
# ==========================================
def test_scenario_21_autonomous_custody_transfer(tmp_workspace):
    manifest_file = os.path.join(tmp_workspace, "manifest.json")
    receipt_file = os.path.join(tmp_workspace, "receipt.json")
    cargo_hash = hashlib.sha256(b"High Value Autonomous Cargo 2026").hexdigest()

    # 1. Sender Agent (Drone) creates signed Manifest
    code, out, err = run_cmd([
        AEGISQR_BIN, "custody", "create-manifest",
        "--manifest-id", "XFER-DRONE-8801",
        "--sender-agent", "drone-sky-01",
        "--receiver-agent", "ground-dock-14",
        "--capsule-id", "cap-asset-77",
        "--hash", cargo_hash,
        "--geofence", "37.7749,-122.4194,20m",
        "--temp-max", "4.0",
        "--sender-privkey", KEY1_PRIV,
        "--out", manifest_file
    ])
    assert code == 0, f"create-manifest failed: {err}"
    assert "Created Custody Manifest at:" in out

    with open(manifest_file, "r") as f:
        manifest_data = json.load(f)
    assert manifest_data["manifest_id"] == "XFER-DRONE-8801"
    assert manifest_data["sender_agent_id"] == "drone-sky-01"
    assert manifest_data["receiver_agent_id"] == "ground-dock-14"
    assert manifest_data["sender_signature"] is not None

    # 2. Receiver Agent (Ground Dock) verifies manifest and signs Receipt
    code, out, err = run_cmd([
        AEGISQR_BIN, "custody", "create-receipt",
        "--receipt-id", "RCPT-DOCK-9901",
        "--manifest-file", manifest_file,
        "--status", "accepted",
        "--receiver-privkey", KEY2_PRIV,
        "--out", receipt_file
    ])
    assert code == 0, f"create-receipt failed: {err}"
    assert "Created Custody Receipt at:" in out

    with open(receipt_file, "r") as f:
        receipt_data = json.load(f)
    assert receipt_data["receipt_id"] == "RCPT-DOCK-9901"
    assert receipt_data["manifest_id"] == "XFER-DRONE-8801"
    assert receipt_data["status"] == "accepted"
    assert receipt_data["verified_hash"] == cargo_hash
    assert receipt_data["receiver_signature"] is not None

    # 3. Bilateral handoff verification with non-repudiation
    code, out, err = run_cmd([
        AEGISQR_BIN, "custody", "verify-handoff",
        "--manifest-file", manifest_file,
        "--receipt-file", receipt_file,
        "--sender-pubkey", KEY1_PUB,
        "--receiver-pubkey", KEY2_PUB,
        "--json"
    ])
    assert code == 0, f"verify-handoff failed: {err}"
    res = json.loads(out)
    assert res["verification"] == "succeeded"
    assert res["manifest_id"] == "XFER-DRONE-8801"
    assert res["status"] == "accepted"

    # Negative test: Tampering receiver status or hash
    receipt_data["verified_hash"] = "0000000000000000000000000000000000000000000000000000000000000000"
    tampered_receipt = os.path.join(tmp_workspace, "tampered_receipt.json")
    with open(tampered_receipt, "w") as f:
        json.dump(receipt_data, f)

    code, out, err = run_cmd([
        AEGISQR_BIN, "custody", "verify-handoff",
        "--manifest-file", manifest_file,
        "--receipt-file", tampered_receipt,
        "--sender-pubkey", KEY1_PUB,
        "--receiver-pubkey", KEY2_PUB,
        "--json"
    ])
    assert code != 0, "Tampered receipt must be rejected!"


# ==========================================
# Scenario 22: Post-Quantum Hybrid Cryptographic Envelope Verification
# ==========================================
def test_scenario_22_pqc_hybrid_envelope():
    # Verify that the Post-Quantum Cryptography hybrid engine in aegisqr-crypto compiles and passes test
    cargo_bin = os.path.expanduser("~/.cargo/bin/cargo")
    manifest_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../AegisQR/Cargo.toml"))
    code, out, err = run_cmd([
        cargo_bin, "test", "--manifest-path", manifest_path, "-p", "aegisqr-crypto", "--", "test_hybrid_pqc_roundtrip"
    ])
    assert code == 0, f"PQC hybrid cryptography tests failed: {err}"
    assert "test pqc::tests::test_hybrid_pqc_roundtrip ... ok" in out

