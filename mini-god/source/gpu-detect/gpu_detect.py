#!/usr/bin/env python3
"""SOURCE BUILD: Report Linux PCI display controllers as JSON."""
import argparse
import json
from pathlib import Path


def scan_pci_devices(root):
    devices = []
    errors = []
    try:
        entries = sorted(root.iterdir())
    except OSError as error:
        return {"status": "unreadable", "devices": devices, "errors": [str(error)]}

    for entry in entries:
        try:
            pci_class = (entry / "class").read_text(encoding="ascii").strip()
            if int(pci_class, 16) >> 16 != 0x03:
                continue
            vendor_id = (entry / "vendor").read_text(encoding="ascii").strip()
            device_id = (entry / "device").read_text(encoding="ascii").strip()
            devices.append({
                "address": entry.name,
                "class": pci_class,
                "vendor_id": vendor_id,
                "device_id": device_id,
            })
        except (OSError, ValueError) as error:
            errors.append(f"{entry.name}: {error}")

    if errors:
        status = "partial" if devices else "unreadable"
    else:
        status = "detected" if devices else "none"
    return {"status": status, "devices": devices, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pci-root", type=Path, default=Path("/sys/bus/pci/devices"))
    outcome = scan_pci_devices(parser.parse_args().pci_root)
    print(json.dumps(outcome))
    return int(bool(outcome["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
