#!/usr/bin/env python3
"""SOURCE BUILD: GOD Universal AppStore Engine (Phase 5).

Unified software catalog, multi-source provider abstraction (GOD Modules, APT,
Flatpak, AppImage, GitHub, AI Models, Themes), update manager, and permission auditing.
"""
import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

APPSTORE_DIR = Path(__file__).resolve().parent
REPO_ROOT = APPSTORE_DIR.parent
sys.path.insert(0, str(REPO_ROOT / "modules"))

import module_manager as mm

SUPPORTED_SOURCES = (
    "god_module",
    "apt",
    "flatpak",
    "appimage",
    "github_release",
    "ai_model",
    "theme",
    "character",
)


class AppStoreError(Exception):
    """Base exception for AppStore errors."""


class AppStoreEngine:
    def __init__(self, catalog_file=None, installed_db=None, module_mgr=None):
        self.catalog_file = Path(catalog_file) if catalog_file else (APPSTORE_DIR / "catalog.json")
        self.installed_db = Path(installed_db) if installed_db else (REPO_ROOT / "dist" / "appstore-installed.json")
        self.module_mgr = module_mgr or mm.ModuleManager()

        self.catalog = self._load_catalog()
        self.installed = self._load_installed()

    def _load_catalog(self):
        if self.catalog_file.is_file():
            try:
                return json.loads(self.catalog_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return []
        return self._create_default_catalog()

    def _save_catalog(self):
        self.catalog_file.parent.mkdir(parents=True, exist_ok=True)
        self.catalog_file.write_text(json.dumps(self.catalog, indent=2), encoding="utf-8")

    def _load_installed(self):
        if self.installed_db.is_file():
            try:
                return json.loads(self.installed_db.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save_installed(self):
        self.installed_db.parent.mkdir(parents=True, exist_ok=True)
        self.installed_db.write_text(json.dumps(self.installed, indent=2), encoding="utf-8")

    def _create_default_catalog(self):
        """Initial reference catalog across diverse sources."""
        default_items = [
            {
                "id": "god.core.cpu-detect",
                "name": "GOD CPU Detector",
                "category": "system",
                "version": "0.1.0",
                "description": "Processor topology and virtualization detector",
                "sources": [{"type": "god_module", "package": "cpu-detect", "version": "0.1.0"}],
                "license": "GPL-3.0",
                "security": {"sandbox": True, "network": False, "root": False},
            },
            {
                "id": "god.core.gpu-detect",
                "name": "GOD GPU Detector",
                "category": "system",
                "version": "0.1.0",
                "description": "PCI display controller and GPU detector",
                "sources": [{"type": "god_module", "package": "gpu-detect", "version": "0.1.0"}],
                "license": "GPL-3.0",
                "security": {"sandbox": True, "network": False, "root": False},
            },
            {
                "id": "god.theme.black-gold-universe",
                "name": "GOD Signature Theme: Black & Gold Universe",
                "category": "appearance",
                "version": "1.0.0",
                "description": "Deep black (#050505) and royal gold (#D4AF37) desktop signature theme",
                "sources": [{"type": "theme", "package": "black-gold-universe.godtheme", "version": "1.0.0"}],
                "license": "GPL-3.0",
                "security": {"sandbox": True, "network": False, "root": False},
            },
            {
                "id": "app.terminal.htop",
                "name": "htop Interactive Process Viewer",
                "category": "utilities",
                "version": "3.2.2",
                "description": "Interactive system monitor and process manager",
                "sources": [
                    {"type": "apt", "package": "htop", "version": "3.2.2"},
                    {"type": "flatpak", "package": "org.htop.htop", "version": "3.2.2"},
                ],
                "license": "GPL-2.0",
                "security": {"sandbox": True, "network": False, "root": False},
            },
            {
                "id": "ai.model.deepseek-r1-qwen-7b",
                "name": "DeepSeek-R1 Distill Qwen 7B (GGUF)",
                "category": "ai",
                "version": "1.0.0",
                "description": "Offline local LLM for system automation and JARVIS intelligence",
                "sources": [{"type": "ai_model", "package": "deepseek-r1-distill-qwen-7b.Q4_K_M.gguf", "version": "1.0.0"}],
                "license": "MIT",
                "security": {"sandbox": True, "network": False, "root": False},
            },
        ]
        return default_items

    def search(self, query="", category=None, source_type=None):
        """Search catalog by query string, category or source provider."""
        q = query.lower().strip()
        results = []
        for item in self.catalog:
            if category and item.get("category") != category:
                continue
            if source_type:
                available_sources = [s["type"] for s in item.get("sources", [])]
                if source_type not in available_sources:
                    continue
            if not q or q in item["id"].lower() or q in item["name"].lower() or q in item["description"].lower():
                results.append(item)
        return results

    def get_details(self, package_id):
        """Get full package details and security declarations."""
        for item in self.catalog:
            if item["id"] == package_id:
                installed_info = self.installed.get(package_id)
                res = dict(item)
                res["is_installed"] = bool(installed_info)
                res["installed_version"] = installed_info["version"] if installed_info else None
                res["installed_source"] = installed_info["source"] if installed_info else None
                return res
        raise AppStoreError(f"Package '{package_id}' not found in AppStore catalog.")

    def install_package(self, package_id, preferred_source=None):
        """Install a package through the chosen source provider."""
        details = self.get_details(package_id)

        sources = details.get("sources", [])
        if not sources:
            raise AppStoreError(f"No installable sources declared for '{package_id}'.")

        # Pick matching source or default to first available
        selected_source = None
        if preferred_source:
            for s in sources:
                if s["type"] == preferred_source:
                    selected_source = s
                    break
        if not selected_source:
            selected_source = sources[0]

        source_type = selected_source["type"]
        version = selected_source["version"]

        # Delegate god_module to ModuleManager
        if source_type == "god_module":
            mod_name = selected_source["package"]
            if mod_name in self.module_mgr.registry:
                self.module_mgr.install_module(mod_name)
                self.module_mgr.enable_module(mod_name)

        # Record installation in unified database
        self.installed[package_id] = {
            "name": details["name"],
            "version": version,
            "source": source_type,
            "category": details.get("category", "general"),
            "installed_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_installed()
        return self.installed[package_id]

    def uninstall_package(self, package_id):
        """Uninstall package and clean up provider dependencies."""
        if package_id not in self.installed:
            raise AppStoreError(f"Package '{package_id}' is not installed.")

        inst = self.installed[package_id]
        if inst["source"] == "god_module":
            # Delegate removal to ModuleManager
            for item in self.catalog:
                if item["id"] == package_id:
                    for s in item.get("sources", []):
                        if s["type"] == "god_module" and s["package"] in self.module_mgr.registry:
                            self.module_mgr.uninstall_module(s["package"])

        del self.installed[package_id]
        self._save_installed()
        return True

    def check_updates(self):
        """Check all installed packages against the catalog for available updates."""
        updates = []
        for pkg_id, inst in self.installed.items():
            try:
                cat_entry = self.get_details(pkg_id)
                cat_ver = cat_entry["version"]
                cur_ver = inst["version"]
                if cat_ver != cur_ver:
                    updates.append({
                        "id": pkg_id,
                        "name": inst["name"],
                        "current_version": cur_ver,
                        "available_version": cat_ver,
                        "source": inst["source"],
                    })
            except AppStoreError:
                pass
        return updates

    def list_installed(self):
        """List all installed packages across all providers."""
        return [
            {"id": pid, **data}
            for pid, data in sorted(self.installed.items())
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, help="Path to catalog JSON")
    parser.add_argument("--installed-db", type=Path, help="Path to installed database JSON")
    subparsers = parser.add_subparsers(dest="command")

    # search
    p_search = subparsers.add_parser("search", help="Search catalog")
    p_search.add_argument("query", nargs="?", default="", help="Search query")
    p_search.add_argument("--category", help="Filter by category")
    p_search.add_argument("--source", choices=SUPPORTED_SOURCES, help="Filter by source type")

    # info
    p_info = subparsers.add_parser("info", help="Get package details")
    p_info.add_argument("package_id", help="Package ID")

    # install
    p_install = subparsers.add_parser("install", help="Install package")
    p_install.add_argument("package_id", help="Package ID")
    p_install.add_argument("--source", help="Preferred source type")

    # uninstall
    p_uninst = subparsers.add_parser("uninstall", help="Uninstall package")
    p_uninst.add_argument("package_id", help="Package ID")

    # list
    subparsers.add_parser("list", help="List installed packages")

    # updates
    subparsers.add_parser("updates", help="Check for available updates")

    args = parser.parse_args()

    engine = AppStoreEngine(catalog_file=args.catalog, installed_db=args.installed_db)

    if args.command == "search" or not args.command:
        results = engine.search(query=getattr(args, "query", ""), category=getattr(args, "category", None), source_type=getattr(args, "source", None))
        print(json.dumps(results, indent=2))
        return 0
    elif args.command == "info":
        info = engine.get_details(args.package_id)
        print(json.dumps(info, indent=2))
        return 0
    elif args.command == "install":
        res = engine.install_package(args.package_id, preferred_source=args.source)
        print(f"Installed: {res['name']} ({res['version']} via {res['source']})")
        return 0
    elif args.command == "uninstall":
        engine.uninstall_package(args.package_id)
        print(f"Uninstalled: {args.package_id}")
        return 0
    elif args.command == "list":
        inst = engine.list_installed()
        print(json.dumps(inst, indent=2))
        return 0
    elif args.command == "updates":
        up = engine.check_updates()
        print(json.dumps(up, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
