#!/usr/bin/env python3
"""SOURCE BUILD: Report CPU architecture, vendor, cores and features as JSON."""
import argparse
import json
import os
import platform
from pathlib import Path


def parse_cpuinfo(cpuinfo_path):
    """Parse /proc/cpuinfo or a compatible fixture."""
    info = {
        "vendor": "unknown",
        "model_name": "unknown",
        "flags": set(),
        "cores_logical": 0,
        "physical_cores_hint": None,
    }
    content = cpuinfo_path.read_text(encoding="utf-8", errors="replace")
    blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
    if not blocks:
        # Fallback if content has single lines without double newlines
        blocks = [content]

    for block in blocks:
        for line in block.splitlines():
            if ":" not in line:
                continue
            key, val = [p.strip() for p in line.split(":", 1)]
            key_lower = key.lower()
            if key_lower in ("processor",):
                info["cores_logical"] += 1
            elif key_lower in ("vendor_id", "cpu implementer"):
                if info["vendor"] == "unknown":
                    info["vendor"] = val
            elif key_lower in ("model name", "processor", "hardware"):
                if info["model_name"] == "unknown" and key_lower != "processor":
                    info["model_name"] = val
                elif info["model_name"] == "unknown" and "ARM" in val:
                    info["model_name"] = val
            elif key_lower in ("flags", "features"):
                info["flags"].update(val.split())
            elif key_lower in ("cpu cores",):
                try:
                    info["physical_cores_hint"] = int(val)
                except ValueError:
                    pass

    return info


def scan_cpu(cpuinfo_path=None, sysfs_cpu_path=None, sysfs_node_path=None):
    errors = []
    cpu_data = {
        "status": "unknown",
        "architecture": platform.machine() or "unknown",
        "vendor": "unknown",
        "model_name": "unknown",
        "cores_physical": 1,
        "cores_logical": os.cpu_count() or 1,
        "features": [],
        "virtualization": "none",
        "numa_nodes": 1,
        "errors": errors,
    }

    used_cpuinfo = False
    if cpuinfo_path is not None and cpuinfo_path.is_file():
        try:
            parsed = parse_cpuinfo(cpuinfo_path)
            used_cpuinfo = True
            if parsed["vendor"] != "unknown":
                cpu_data["vendor"] = parsed["vendor"]
            if parsed["model_name"] != "unknown":
                cpu_data["model_name"] = parsed["model_name"]
            if parsed["cores_logical"] > 0:
                cpu_data["cores_logical"] = parsed["cores_logical"]
            if parsed["physical_cores_hint"] is not None:
                cpu_data["cores_physical"] = parsed["physical_cores_hint"]
            cpu_data["features"] = sorted(parsed["flags"])
        except OSError as err:
            errors.append(f"cpuinfo: {err}")
    elif cpuinfo_path is not None and not cpuinfo_path.exists():
        errors.append(f"cpuinfo not found: {cpuinfo_path}")

    # Inspect sysfs topology if available
    if sysfs_cpu_path is not None and sysfs_cpu_path.is_dir():
        try:
            core_ids = set()
            cpu_dirs = [d for d in sysfs_cpu_path.iterdir() if d.is_dir() and d.name.startswith("cpu") and d.name[3:].isdigit()]
            if cpu_dirs:
                cpu_data["cores_logical"] = len(cpu_dirs)
                for cpu_dir in cpu_dirs:
                    topo = cpu_dir / "topology"
                    core_file = topo / "core_id"
                    pkg_file = topo / "physical_package_id"
                    if core_file.is_file() and pkg_file.is_file():
                        try:
                            cid = core_file.read_text(encoding="ascii").strip()
                            pid = pkg_file.read_text(encoding="ascii").strip()
                            core_ids.add((pid, cid))
                        except (OSError, ValueError):
                            pass
                if core_ids:
                    cpu_data["cores_physical"] = len(core_ids)
        except OSError as err:
            errors.append(f"sysfs_cpu: {err}")

    # Inspect NUMA topology if available
    if sysfs_node_path is not None and sysfs_node_path.is_dir():
        try:
            nodes = [d for d in sysfs_node_path.iterdir() if d.is_dir() and d.name.startswith("node") and d.name[4:].isdigit()]
            if nodes:
                cpu_data["numa_nodes"] = len(nodes)
        except OSError as err:
            errors.append(f"sysfs_node: {err}")

    # Fallback to platform module if neither cpuinfo nor sysfs provided vendor/model
    if cpu_data["vendor"] == "unknown":
        proc_str = platform.processor() or ""
        if "AMD" in proc_str or "AuthenticAMD" in proc_str:
            cpu_data["vendor"] = "AuthenticAMD"
        elif "Intel" in proc_str or "GenuineIntel" in proc_str:
            cpu_data["vendor"] = "GenuineIntel"
        elif "ARM" in proc_str:
            cpu_data["vendor"] = "ARM"
        if proc_str:
            cpu_data["model_name"] = proc_str

    if cpu_data["cores_physical"] is None or cpu_data["cores_physical"] <= 0:
        cpu_data["cores_physical"] = cpu_data["cores_logical"]

    # Detect virtualization flags
    features_set = set(cpu_data["features"])
    if "vmx" in features_set:
        cpu_data["virtualization"] = "vmx"
    elif "svm" in features_set:
        cpu_data["virtualization"] = "svm"
    elif any(f in features_set for f in ("hyp", "arm_el2")):
        cpu_data["virtualization"] = "arm_el2"

    if errors:
        cpu_data["status"] = "partial" if (used_cpuinfo or cpu_data["vendor"] != "unknown") else "unreadable"
    else:
        cpu_data["status"] = "detected"

    return cpu_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpuinfo", type=Path, help="Path to /proc/cpuinfo or a fixture")
    parser.add_argument("--sysfs-cpu", type=Path, help="Path to sysfs cpu root")
    parser.add_argument("--sysfs-node", type=Path, help="Path to sysfs NUMA root")
    args = parser.parse_args()

    cpuinfo = args.cpuinfo
    sysfs_cpu = args.sysfs_cpu
    sysfs_node = args.sysfs_node
    # Explicit cpuinfo inputs must not be mixed with host topology.
    if cpuinfo is None:
        default_cpuinfo = Path("/proc/cpuinfo")
        if default_cpuinfo.is_file():
            cpuinfo = default_cpuinfo
        default_cpu = Path("/sys/devices/system/cpu")
        default_node = Path("/sys/devices/system/node")
        if sysfs_cpu is None and default_cpu.is_dir():
            sysfs_cpu = default_cpu
        if sysfs_node is None and default_node.is_dir():
            sysfs_node = default_node

    result = scan_cpu(cpuinfo, sysfs_cpu, sysfs_node)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
