#!/usr/bin/env python3
"""Stage Mini-GOD source archives and install configured Python dependencies."""
import shutil
import subprocess
import sys
import venv
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

MINI_GOD_DIR = Path(__file__).resolve().parent
MODULES = (
    "cpu-detect", "memory-detect", "storage-detect", "os-detect",
    "network-detect", "gpu-detect", "firmware-detect", "tpm-detect",
)
# SOURCE_URLS is intentionally left empty; real URLs must be added later or local archives used.
# The regular run is BLOCKED until each module has a verified archive or URL.
SOURCE_URLS = {}


def download_archive(url, destination):
    temporary_path = None
    try:
        with urlopen(url, timeout=30) as response:
            with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
                temporary_path = Path(output.name)
                shutil.copyfileobj(response, output)
        if temporary_path.stat().st_size == 0:
            raise OSError("downloaded archive is empty")
        temporary_path.replace(destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main():
    offline_repo = MINI_GOD_DIR / "offline-repo"
    missing = []
    for module in MODULES:
        archive = offline_repo / f"{module}.tar.gz"
        try:
            if archive.is_file() and archive.stat().st_size > 0:
                print(f"Using {archive}", flush=True)
                continue
            url = SOURCE_URLS.get(module)
            if not url:
                raise ValueError(f"no verified source URL configured and {archive} is missing or empty")
            offline_repo.mkdir(exist_ok=True)
            download_archive(url, archive)
            print(f"Downloaded {archive}", flush=True)
        except (OSError, ValueError) as error:
            print(f"{module}: {error}", file=sys.stderr)
            missing.append(module)

    if missing:
        return 1

    # Read requirements.txt, ignore comment lines and blank lines.
    requirements_file = MINI_GOD_DIR / "requirements.txt"
    if requirements_file.is_file():
        contents = requirements_file.read_text(encoding="utf-8-sig")
        lines = [line.strip() for line in contents.splitlines()]
        valid_lines = [line for line in lines if line and not line.startswith('#')]
        if not valid_lines:
            print("No valid package specifications found in requirements.txt", file=sys.stderr)
            return 1
        else:
            # Attempt installation of listed packages.
            environment = MINI_GOD_DIR / ".venv"
            venv.EnvBuilder(with_pip=True).create(environment)
            if sys.platform == "win32":
                python = environment / "Scripts" / "python.exe"
            else:
                python = environment / "bin" / "python"
            try:
                subprocess.run(
                    [str(python), "-m", "pip", "install", "-r", str(requirements_file)],
                    cwd=MINI_GOD_DIR,
                    check=True,
                    timeout=600,
                )
            except (subprocess.CalledProcessError, OSError) as error:
                print(f"Failed to install dependencies: {error}", file=sys.stderr)
                return 1
    else:
        print("requirements.txt not found", file=sys.stderr)

    print(f"Offline source repository ready at: {offline_repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
