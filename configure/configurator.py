#!/usr/bin/env python3
"""Configurator script: reads hardware-profile.yaml and generates build-manifest.yaml entries."""

import yaml
import json
from pathlib import Path

CONFIG_PATH = "hardware-profile.yaml"
BUILD_MANIFEST_PATH = "build-manifest.yaml"

def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def generate_manifest(config):
    manifest = {
        "components": [],
        "install_modes": [],
    }
    # Map fields from config to components
    for component_key in ["cpu", "memory", "storage", "os", "network", "gpu", "firmware"]:
        if component_key in config:
            comp_entry = {
                "MODULE-ID": f"{component_key.upper()}-detect",
                "VERSION": "0.1.0",
                "DESCRIPTION": f"Detection of {component_key.replace(' ', '_')} on GOD hardware.",
                "LICENSE": "MIT",
                "SOURCECODE": "hardware_detection.py",
                "DEPENDENCIES": [],
                "ARCHITECTURE": "cross-platform",
                "HARDWARE_REQUIREMENTS": "",
                "OS_REQUIREMENTS": "",
                "INSTALL_LOGIC": "Run hardware_detection.py to populate profile.",
                "DEINSTALL_LOGIC": "Remove detection scripts.",
                "UPDATE_LOGIC": "Update detection logic as needed.",
                "TESTS": "None (prototypal).",
                "SECURITY_INFO": "No destructive changes.",
            }
            manifest["components"].append(comp_entry)
    # Install modes based on OS
    os_status = config.get("os", {}).get("status", "unknown")
    if os_status == "detected":
        manifest["install_modes"].append("default")
    elif os_status == "tested":
        manifest["install_modes"].append("beta")
    else:
        manifest["install_modes"].append("unsupported")
    return manifest

def main():
    config = load_config(CONFIG_PATH)
    manifest = generate_manifest(config)
    # Output JSON
    json_out = json.dumps(manifest, indent=2)
    print(json_out)
    # Output YAML snippet
    try:
        import yaml
        yaml_out = yaml.dump(manifest, default_flow_style=False, sort_keys=False)
        print(yaml_out)
    except ImportError:
        # Fallback simple dump without yaml
        yaml_out = json.dumps(manifest, indent=2)
        print(yaml_out)

if __name__ == "__main__":
    main()
