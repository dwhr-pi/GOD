#!/usr/bin/env python3
"""SOURCE BUILD: GOD Module Manager Runtime (Phase 5).

Implements the .godmodule specification, dependency resolution (topological sort),
state transitions (AVAILABLE, INSTALLABLE, INSTALLED, ENABLED, DISABLED, BROKEN),
and residue-free uninstallation.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

MODULES_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULES_DIR.parent

# Mandatory fields per .godmodule specification
REQUIRED_FIELDS = (
    "MODULE-ID",
    "VERSION",
    "DESCRIPTION",
    "LICENSE",
    "SOURCECODE",
    "DEPENDENCIES",
    "ARCHITECTURE",
    "HARDWARE_REQUIREMENTS",
    "OS_REQUIREMENTS",
    "INSTALL_LOGIC",
    "DEINSTALL_LOGIC",
    "UPDATE_LOGIC",
    "TESTS",
    "SECURITY_INFO",
)

VALID_STATES = ("AVAILABLE", "INSTALLABLE", "INSTALLED", "ENABLED", "DISABLED", "BROKEN")


class ModuleManagerError(Exception):
    """Base exception for module operations."""


class DependencyError(ModuleManagerError):
    """Raised on missing or cyclic dependencies."""


def parse_module_metadata(meta_text_or_dict):
    """Parse key-value YAML/JSON text or dictionary into validated metadata."""
    if isinstance(meta_text_or_dict, dict):
        raw = meta_text_or_dict
    else:
        # Simple YAML/JSON key-value parser for .godmodule
        raw = {}
        for line in meta_text_or_dict.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            # Parse list if brackets
            if v.startswith("[") and v.endswith("]"):
                items = [i.strip().strip("'\"") for i in v[1:-1].split(",") if i.strip()]
                raw[k] = items
            else:
                raw[k] = v.strip("'\"")

    missing = [f for f in REQUIRED_FIELDS if f not in raw]
    if missing:
        raise ModuleManagerError(f"Invalid .godmodule metadata: missing required fields: {missing}")

    if not isinstance(raw.get("DEPENDENCIES"), list):
        deps = raw.get("DEPENDENCIES", "")
        raw["DEPENDENCIES"] = [d.strip() for d in deps.split(",") if d.strip()] if deps else []

    return raw


def resolve_module_dependencies(registry, module_id, visited=None, stack=None):
    """Topological sort resolving dependencies, detects circular references."""
    if visited is None:
        visited = set()
    if stack is None:
        stack = set()

    if module_id not in registry:
        raise DependencyError(f"Module '{module_id}' not found in registry.")

    if module_id in stack:
        raise DependencyError(f"Circular dependency detected involving module '{module_id}'.")

    if module_id in visited:
        return []

    stack.add(module_id)
    order = []

    deps = registry[module_id]["metadata"].get("DEPENDENCIES", [])
    for dep in deps:
        order.extend(resolve_module_dependencies(registry, dep, visited, stack))

    stack.remove(module_id)
    visited.add(module_id)
    order.append(module_id)
    return order



class ModuleManager:
    def __init__(self, registry_file=None, install_root=None):
        self.install_root = Path(install_root) if install_root else (REPO_ROOT / "dist" / "god-modules")
        self.registry_file = Path(registry_file) if registry_file else (self.install_root / "registry.json")
        self.install_root.mkdir(parents=True, exist_ok=True)
        self.registry = self._load_registry()

    def _load_registry(self):
        if self.registry_file.is_file():
            try:
                return json.loads(self.registry_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save_registry(self):
        self.registry_file.parent.mkdir(parents=True, exist_ok=True)
        self.registry_file.write_text(json.dumps(self.registry, indent=2), encoding="utf-8")

    def register_module(self, meta_input, archive_path=None, state="AVAILABLE"):
        """Register a module in the registry with state."""
        meta = parse_module_metadata(meta_input)
        mod_id = meta["MODULE-ID"]

        if state not in VALID_STATES:
            raise ModuleManagerError(f"Invalid state: {state}")

        self.registry[mod_id] = {
            "metadata": meta,
            "state": state,
            "archive_path": str(archive_path) if archive_path else None,
            "installed_at": None,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_registry()
        return self.registry[mod_id]

    def resolve_dependencies(self, module_id, visited=None, stack=None):
        """Return dependency-first order for an entry in the local registry."""
        return resolve_module_dependencies(self.registry, module_id, visited, stack)

    def install_module(self, module_id):
        """Install module and all required dependencies in topological order."""
        install_order = self.resolve_dependencies(module_id)
        installed_list = []

        for mid in install_order:
            entry = self.registry[mid]
            cur_state = entry["state"]

            if cur_state in ("INSTALLED", "ENABLED"):
                continue

            target_dir = self.install_root / mid
            target_dir.mkdir(parents=True, exist_ok=True)

            # If archive exists, extract it
            arc = entry.get("archive_path")
            if arc and Path(arc).is_file():
                with tarfile.open(arc, "r:gz") as tar:
                    tar.extractall(path=target_dir)

            # Write installed marker and metadata
            meta_file = target_dir / "godmodule.json"
            meta_file.write_text(json.dumps(entry["metadata"], indent=2), encoding="utf-8")

            entry["state"] = "INSTALLED"
            entry["installed_at"] = datetime.now(timezone.utc).isoformat()
            installed_list.append(mid)

        self._save_registry()
        return installed_list

    def enable_module(self, module_id):
        """Enable an installed module."""
        if module_id not in self.registry:
            raise ModuleManagerError(f"Module '{module_id}' not registered.")

        entry = self.registry[module_id]
        if entry["state"] not in ("INSTALLED", "DISABLED"):
            raise ModuleManagerError(
                f"Cannot enable module in state '{entry['state']}' (must be INSTALLED or DISABLED)."
            )

        # Check that all dependencies are installed and enabled
        deps = entry["metadata"].get("DEPENDENCIES", [])
        for dep in deps:
            if dep not in self.registry or self.registry[dep]["state"] != "ENABLED":
                raise DependencyError(f"Cannot enable '{module_id}': dependency '{dep}' is not ENABLED.")

        entry["state"] = "ENABLED"
        self._save_registry()
        return True

    def disable_module(self, module_id):
        """Disable an enabled module."""
        if module_id not in self.registry:
            raise ModuleManagerError(f"Module '{module_id}' not registered.")

        entry = self.registry[module_id]
        if entry["state"] != "ENABLED":
            raise ModuleManagerError(f"Module '{module_id}' is not in ENABLED state.")

        # Check if other enabled modules depend on this one
        for other_id, other_entry in self.registry.items():
            if other_entry["state"] == "ENABLED" and module_id in other_entry["metadata"].get("DEPENDENCIES", []):
                raise DependencyError(
                    f"Cannot disable '{module_id}': active module '{other_id}' depends on it."
                )

        entry["state"] = "DISABLED"
        self._save_registry()
        return True

    def uninstall_module(self, module_id):
        """Remove an installed module residue-free."""
        if module_id not in self.registry:
            raise ModuleManagerError(f"Module '{module_id}' not registered.")

        entry = self.registry[module_id]
        if entry["state"] == "ENABLED":
            self.disable_module(module_id)

        target_dir = self.install_root / module_id
        if target_dir.exists():
            shutil.rmtree(target_dir)

        entry["state"] = "AVAILABLE"
        entry["installed_at"] = None
        self._save_registry()
        return True

    def list_modules(self):
        """List all registered modules with state."""
        return [
            {
                "id": mid,
                "version": data["metadata"]["VERSION"],
                "state": data["state"],
                "description": data["metadata"]["DESCRIPTION"],
            }
            for mid, data in sorted(self.registry.items())
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, help="Custom registry path")
    parser.add_argument("--install-root", type=Path, help="Custom installation root")
    subparsers = parser.add_subparsers(dest="command")

    # list
    subparsers.add_parser("list", help="List modules")

    # install
    p_install = subparsers.add_parser("install", help="Install module")
    p_install.add_argument("module_id", help="Module ID to install")

    # enable
    p_enable = subparsers.add_parser("enable", help="Enable module")
    p_enable.add_argument("module_id", help="Module ID to enable")

    # disable
    p_disable = subparsers.add_parser("disable", help="Disable module")
    p_disable.add_argument("module_id", help="Module ID to disable")

    # uninstall
    p_uninst = subparsers.add_parser("uninstall", help="Uninstall module")
    p_uninst.add_argument("module_id", help="Module ID to uninstall")

    args = parser.parse_args()

    mgr = ModuleManager(registry_file=args.registry, install_root=args.install_root)

    if args.command == "list" or not args.command:
        mods = mgr.list_modules()
        print(json.dumps(mods, indent=2))
        return 0
    elif args.command == "install":
        res = mgr.install_module(args.module_id)
        print(f"Installed: {res}")
        return 0
    elif args.command == "enable":
        mgr.enable_module(args.module_id)
        print(f"Enabled: {args.module_id}")
        return 0
    elif args.command == "disable":
        mgr.disable_module(args.module_id)
        print(f"Disabled: {args.module_id}")
        return 0
    elif args.command == "uninstall":
        mgr.uninstall_module(args.module_id)
        print(f"Uninstalled: {args.module_id}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
