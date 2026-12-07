#!/usr/bin/env python3
"""SOURCE BUILD: Authenticate one local APT mirror and simulate a GOD package plan."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory


DEB_ARCHITECTURES = {"x86_64": "amd64", "aarch64": "arm64"}
ORIGINS = {"debian": "Debian", "dietpi": "Debian", "ubuntu": "Ubuntu"}
PACKAGE = re.compile(r"[a-z0-9][a-z0-9+.-]*[a-z0-9.]")
SOURCE_TOKEN = re.compile(r"[a-z0-9][a-z0-9.-]*")
INSTALL_LINE = re.compile(r"^Inst (\S+) \((\S+).*\[([a-z0-9-]+)\]\)$", re.MULTILINE)


class StagingError(Exception):
    """The staged package plan could not be verified."""


def apt_run(config, *args):
    env = {"APT_CONFIG": str(config), "LC_ALL": "C", "PATH": os.defpath}
    result = subprocess.run(
        ["apt-get", *args], env=env, capture_output=True, text=True, timeout=60,
    )
    if result.returncode:
        raise StagingError((result.stderr or result.stdout).strip())
    return result.stdout


def check_index(index_text, origin, codename, component, arch):
    for stanza in index_text.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in stanza.splitlines() if ": " in line)
        if (
            fields.get("Identifier") == "Packages"
            and fields.get("Trusted") == "yes"
            and fields.get("Origin") == origin
            and fields.get("Codename") == codename
            and fields.get("Component") == component
            and fields.get("Architecture") == arch
            and Path(fields.get("Filename", "")).is_file()
        ):
            return
    raise StagingError("No authenticated package index matches the target origin, codename, component and architecture.")


def stage_packages(plan, mirror, keyring, codename, component="main"):
    target = plan["target"]
    entries = plan["packages"]
    packages = entries["required"]
    origin = ORIGINS.get(target["distribution"])
    arch = DEB_ARCHITECTURES.get(target["architecture"])
    if (
        plan.get("schema_version") != 1 or plan.get("status") != "PLANNED"
        or plan.get("blockers") != [] or entries["manager"] != "apt" or not origin or not arch
    ):
        raise StagingError("Expected an unblocked APT feature plan for a supported target.")
    if not isinstance(packages, list) or not packages or not all(
        isinstance(pkg, str) and PACKAGE.fullmatch(pkg) for pkg in packages
    ):
        raise StagingError("Expected concrete, unqualified Debian package names.")
    if not SOURCE_TOKEN.fullmatch(codename) or not SOURCE_TOKEN.fullmatch(component):
        raise StagingError("Invalid source codename or component.")
    if not mirror.is_dir() or not keyring.is_file() or keyring.suffix not in (".gpg", ".asc"):
        raise StagingError("A local mirror directory and an explicit .gpg or .asc archive keyring are required.")
    if not shutil.which("apt-get", path=os.defpath):
        raise StagingError("APT is required on a Linux staging host.")

    with TemporaryDirectory(prefix="god-apt-") as work:
        root = Path(work)
        for directory in ("lists/partial", "archives/partial", "empty"):
            (root / directory).mkdir(parents=True)
        (root / "status").touch()
        trusted = root / ("archive" + keyring.suffix)
        shutil.copyfile(keyring, trusted)
        (root / "mirror.sources").write_text(
            f"Types: deb\nURIs: {mirror.resolve().as_uri()}\nSuites: {codename}\n"
            f"Components: {component}\nArchitectures: {arch}\nSigned-By: {trusted}\n",
            encoding="utf-8",
        )
        config = root / "apt.conf"
        config.write_text(f"""
Dir::Etc::parts "{root}/empty";
Dir::Etc::main "{root}/no-host-apt.conf";
Dir::Etc::sourcelist "{root}/mirror.sources";
Dir::Etc::sourceparts "{root}/empty";
Dir::Etc::preferences "{root}/no-preferences";
Dir::Etc::preferencesparts "{root}/empty";
Dir::Etc::trusted "{root}/no-global-keyring.gpg";
Dir::Etc::trustedparts "{root}/empty";
Dir::State "{root}";
Dir::State::status "{root}/status";
Dir::Cache "{root}";
Dir::Cache::pkgcache "";
Dir::Cache::srcpkgcache "";
Dir::Log "{root}";
APT::Architecture "{arch}";
APT::Architectures {{ "{arch}"; }};
APT::Update::Error-Mode "any";
Acquire::Languages "none";
Acquire::AllowInsecureRepositories "false";
Acquire::AllowDowngradeToInsecureRepositories "false";
Acquire::Check-Valid-Until "true";
APT::Get::AllowUnauthenticated "false";
""", encoding="utf-8")
        apt_run(config, "update")
        check_index(apt_run(config, "indextargets"), origin, codename, component, arch)
        simulation = apt_run(config, "--simulate", "--no-install-recommends", "install", *sorted(set(packages)))
        resolved = [
            {"package": name, "version": version, "architecture": architecture}
            for name, version, architecture in INSTALL_LINE.findall(simulation)
        ]
        if (len(resolved) != sum(line.startswith("Inst ") for line in simulation.splitlines())
                or not set(packages) <= {item["package"] for item in resolved}
                or any(item["architecture"] not in (arch, "all") for item in resolved)):
            raise StagingError("The simulation did not account for all requested packages on the target architecture.")

    return {
        "status": "STAGED", "mode": "simulation", "target": target,
        "source": {"origin": origin, "codename": codename, "component": component},
        "packages": resolved,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--mirror", type=Path, required=True)
    parser.add_argument("--keyring", type=Path, required=True)
    parser.add_argument("--codename", required=True)
    parser.add_argument("--component", default="main")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        report = stage_packages(plan, args.mirror, args.keyring, args.codename, args.component)
    except (StagingError, OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as error:
        print(json.dumps({"status": "BLOCKED", "error": str(error)}, indent=2))
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
