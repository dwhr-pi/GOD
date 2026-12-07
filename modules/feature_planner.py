#!/usr/bin/env python3
"""SOURCE BUILD: Produce a read-only GOD feature and package plan."""
import argparse
import json
from pathlib import Path

from .module_manager import DependencyError, resolve_module_dependencies


CATALOG = Path(__file__).with_name("feature_catalog.json")
TARGET_DISTROS = ("debian", "dietpi", "ubuntu")
TARGET_ARCHES = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}


def plan_features(catalog, profile, distro, architecture, additions=(), offline_packages=None):
    """Resolve declarations only. Missing evidence is reported as a blocker."""
    features = catalog["features"]
    registry = {
        name: {"metadata": {"DEPENDENCIES": entry["dependencies"]}}
        for name, entry in features.items()
    }
    blockers = []
    order = []
    visited = set()
    for name in (*catalog["profiles"][profile], *additions):
        try:
            resolved = resolve_module_dependencies(registry, name, visited.copy())
        except DependencyError as error:
            blockers.append(str(error))
        else:
            order.extend(resolved)
            visited.update(resolved)

    if distro not in TARGET_DISTROS:
        blockers.append(f"No package source policy for distribution '{distro}'.")
    arch = TARGET_ARCHES.get(architecture)
    if arch is None:
        blockers.append(f"No package source policy for architecture '{architecture}'.")

    conflicts = {
        tuple(sorted((name, other)))
        for name in order
        for other in features[name].get("conflicts", ())
        if other in visited
    }
    for left, right in sorted(conflicts):
        blockers.append(f"Conflicting features: '{left}' and '{right}'.")

    packages = sorted({pkg for name in order for pkg in features[name]["packages"]})
    if offline_packages is not None:
        for missing in sorted(set(packages) - set(offline_packages)):
            blockers.append(f"Offline inventory is missing package '{missing}'.")

    return {
        "schema_version": 1,
        "profile": profile,
        "target": {"distribution": distro, "architecture": arch or architecture},
        "status": "BLOCKED" if blockers else "PLANNED",
        "features": [{"id": name, **features[name]} for name in order],
        "packages": {
            "manager": "apt" if distro in TARGET_DISTROS else None,
            "provenance": "DISTRIBUTION PACKAGE",
            "required": packages,
            "availability": "inventory_only" if offline_packages is not None else "unverified",
        },
        "blockers": blockers,
    }


def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=catalog["profiles"])
    parser.add_argument("--distribution", required=True, type=str.lower)
    parser.add_argument("--architecture", required=True, type=str.lower)
    parser.add_argument("--feature", action="append", default=[], help="Request an additional feature by ID")
    parser.add_argument("--offline-inventory", type=Path, help="JSON array of locally available package names")
    args = parser.parse_args()
    inventory = None
    if args.offline_inventory is not None:
        try:
            inventory = json.loads(args.offline_inventory.read_text(encoding="utf-8"))
            if not isinstance(inventory, list) or not all(isinstance(item, str) and item for item in inventory):
                raise ValueError("expected an array of nonempty package names")
        except (OSError, ValueError) as error:
            parser.error(f"invalid offline inventory: {error}")

    plan = plan_features(
        catalog, args.profile, args.distribution, args.architecture, args.feature, inventory,
    )
    print(json.dumps(plan, indent=2))
    return int(bool(plan["blockers"]))


if __name__ == "__main__":
    raise SystemExit(main())
