#!/usr/bin/env python3
"""Mini-GOD Build Engine: verifies source archives, generates SBOM, and builds runtime bundles."""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

MINI_GOD_DIR = Path(__file__).resolve().parent
REPO_ROOT = MINI_GOD_DIR.parent
OFFLINE_REPO = MINI_GOD_DIR / "offline-repo"
DIST_DIR = REPO_ROOT / "dist"

MODULES = (
    ("cpu-detect", "cpu_detect.py"),
    ("memory-detect", "memory_detect.py"),
    ("storage-detect", "storage_detect.py"),
    ("os-detect", "os_detect.py"),
    ("network-detect", "network_detect.py"),
    ("gpu-detect", "gpu_detect.py"),
    ("firmware-detect", "firmware_detect.py"),
    ("tpm-detect", "tpm_detect.py"),
)


def compute_sha256(path):
    """Compute hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(65536):
            h.update(chunk)
    return h.hexdigest()


def verify_checksums(offline_dir=None, sums_file=None):
    """Verify all archives in offline_dir against sums_file."""
    offline_dir = Path(offline_dir or OFFLINE_REPO)
    sums_file = Path(sums_file or (offline_dir / "sha256sums.txt"))

    if not sums_file.is_file():
        return False, [f"Checksums file not found: {sums_file}"]

    expected = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            h, fname = parts[0].strip(), parts[1].strip().lstrip("*")
            expected[fname] = h.lower()

    errors = []
    verified = []
    for mod, _ in MODULES:
        fname = f"{mod}.tar.gz"
        archive_path = offline_dir / fname
        if not archive_path.is_file():
            errors.append(f"Archive missing: {fname}")
            continue
        actual_hash = compute_sha256(archive_path)
        exp_hash = expected.get(fname)
        if not exp_hash:
            errors.append(f"No checksum recorded for: {fname}")
        elif actual_hash != exp_hash:
            errors.append(f"Checksum mismatch for {fname}: expected {exp_hash}, got {actual_hash}")
        else:
            verified.append(fname)

    return len(errors) == 0, errors


def generate_sbom(output_path, verified_checksums):
    """Generate SPDX 2.3 JSON Software Bill of Materials."""
    sbom = {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": "Mini-GOD-Runtime-SBOM",
        "documentNamespace": "https://github.com/dwhr-pi/GOD/sbom/mini-god-runtime-0.1.0",
        "creationInfo": {
            "created": datetime.now(timezone.utc).isoformat(),
            "creators": ["Tool: Mini-GOD Build Engine 0.1.0"],
        },
        "packages": [],
    }

    for mod, script in MODULES:
        fname = f"{mod}.tar.gz"
        sha = verified_checksums.get(fname, "unknown")
        pkg = {
            "name": mod,
            "SPDXID": f"SPDXRef-Package-{mod}",
            "versionInfo": "0.1.0",
            "packageFileName": fname,
            "originator": "Organization: GOD Development Team",
            "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False,
            "licenseConcluded": "GPL-3.0-only",
            "licenseDeclared": "GPL-3.0-only",
            "copyrightText": "Copyright 2026 GOD Development Team",
            "checksums": [{"algorithm": "SHA256", "checksumValue": sha}],
            "description": f"Mini-GOD Hardware Detection component {mod}",
        }
        sbom["packages"].append(pkg)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(sbom, indent=2), encoding="utf-8")
    return sbom


RUNNER_SCRIPT_CONTENT = """#!/usr/bin/env python3
\"\"\"Mini-GOD Runtime Orchestrator: runs all 8 detection modules and generates hardware-profile.yaml.\"\"\"
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODULES_DIR = BASE_DIR / "modules"

MODULE_SCRIPTS = [
    ("cpu", "cpu-detect", "cpu_detect.py"),
    ("memory", "memory-detect", "memory_detect.py"),
    ("storage", "storage-detect", "storage_detect.py"),
    ("os", "os-detect", "os_detect.py"),
    ("network", "network-detect", "network_detect.py"),
    ("gpu", "gpu-detect", "gpu_detect.py"),
    ("firmware", "firmware-detect", "firmware_detect.py"),
    ("tpm", "tpm-detect", "tpm_detect.py"),
]


def run_detector(mod_name, script_name):
    script_path = MODULES_DIR / mod_name / script_name
    if not script_path.is_file():
        return {"status": "unreadable", "error": f"Script not found: {script_path}"}
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.stdout.strip():
            return json.loads(proc.stdout)
        return {"status": "unreadable", "error": proc.stderr.strip() or "Empty output"}
    except Exception as err:
        return {"status": "unreadable", "error": str(err)}


def main():
    profile = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generator": "Mini-GOD Runtime Orchestrator 0.1.0",
        "provenance": "SOURCE BUILD (GPL-3.0)",
    }
    for key, mod_name, script_name in MODULE_SCRIPTS:
        print(f"Running detector: {key} ({mod_name})...", flush=True)
        profile[key] = run_detector(mod_name, script_name)

    out_file = BASE_DIR / "hardware-profile.yaml"
    # Simple JSON/YAML output
    try:
        import yaml
        out_file.write_text(yaml.dump(profile, sort_keys=False), encoding="utf-8")
    except ImportError:
        out_file.write_text(json.dumps(profile, indent=2), encoding="utf-8")

    print(f"Hardware profile generated at: {out_file}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
"""


QEMU_LAUNCHER_SH = """#!/usr/bin/env bash
# Mini-GOD Test VM Launcher (QEMU x86_64)
# Run Mini-GOD runtime test in an isolated QEMU virtual machine.
set -euo pipefail

RUNTIME_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/mini-god-runtime" && pwd)"
echo "Starting Mini-GOD QEMU Test VM with runtime share: ${RUNTIME_DIR}"

if ! command -v qemu-system-x86_64 &>/dev/null; then
    echo "Notice: qemu-system-x86_64 not found in PATH."
    echo "To test in VM, install QEMU or run in VirtualBox with Shared Folder pointing to:"
    echo "  ${RUNTIME_DIR}"
    exit 0
fi

# Example invocation for kernel + 9p virtio filesystem share
# qemu-system-x86_64 -m 2048 -enable-kvm -kernel ... -append ... \
#   -virtfs local,path="${RUNTIME_DIR}",mount_tag=minigod,security_model=none
"""


def build_runtime_bundle(offline_dir=None, dist_dir=None):
    """Assemble the unpacked runtime directory and .tar.gz bundle."""
    offline_dir = Path(offline_dir or OFFLINE_REPO)
    dist_dir = Path(dist_dir or DIST_DIR)
    dist_dir.mkdir(parents=True, exist_ok=True)

    runtime_dir = dist_dir / "mini-god-runtime"
    if runtime_dir.exists():
        shutil.rmtree(runtime_dir)
    runtime_dir.mkdir(parents=True)
    modules_dir = runtime_dir / "modules"
    modules_dir.mkdir()

    # Unpack all 8 modules into modules_dir
    checksum_map = {}
    for mod, script in MODULES:
        archive_path = offline_dir / f"{mod}.tar.gz"
        if archive_path.is_file():
            checksum_map[f"{mod}.tar.gz"] = compute_sha256(archive_path)
            with tarfile.open(archive_path, "r:gz") as tar:
                tar.extractall(path=modules_dir)

    # Write orchestrator runner
    runner_file = runtime_dir / "mini_god_runner.py"
    runner_file.write_text(RUNNER_SCRIPT_CONTENT, encoding="utf-8")

    # Write QEMU launcher
    launcher_file = dist_dir / "launch_qemu_test.sh"
    launcher_file.write_text(QEMU_LAUNCHER_SH, encoding="utf-8")

    # Generate SBOM
    sbom_path = dist_dir / "mini-god-sbom.json"
    generate_sbom(sbom_path, checksum_map)

    # Package runtime directory into tar.gz bundle
    bundle_tar = dist_dir / "mini-god-runtime.tar.gz"
    with tarfile.open(bundle_tar, "w:gz") as tar:
        tar.add(runtime_dir, arcname="mini-god-runtime")

    return {
        "runtime_dir": runtime_dir,
        "bundle_tar": bundle_tar,
        "sbom_path": sbom_path,
        "launcher_sh": launcher_file,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline-dir", type=Path, default=OFFLINE_REPO, help="Path to offline-repo")
    parser.add_argument("--dist-dir", type=Path, default=DIST_DIR, help="Path to dist output directory")
    args = parser.parse_args()

    print("Mini-GOD Build Engine 0.1.0 starting...", flush=True)

    # Step 1: Verify checksums
    print(f"Step 1: Verifying source archive checksums in {args.offline_dir}...", flush=True)
    ok, errors = verify_checksums(args.offline_dir)
    if not ok:
        print("Checksum verification FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("All 8 archive checksums verified PASS.", flush=True)

    # Step 2: Build runtime bundle, SBOM and VM launcher
    print(f"Step 2: Assembling runtime bundle and SBOM in {args.dist_dir}...", flush=True)
    artifacts = build_runtime_bundle(args.offline_dir, args.dist_dir)
    print(f"  - Runtime unpacked : {artifacts['runtime_dir']}")
    print(f"  - Bundle archive   : {artifacts['bundle_tar']} ({artifacts['bundle_tar'].stat().st_size} bytes)")
    print(f"  - SBOM (SPDX 2.3)  : {artifacts['sbom_path']}")
    print(f"  - VM Test Launcher : {artifacts['launcher_sh']}")

    print("Mini-GOD Build Engine completed successfully (PASS).", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
