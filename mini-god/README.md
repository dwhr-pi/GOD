# Mini-GOD Build Environment

This directory contains the build environment for GOD modules.
It includes scripts for downloading sources, resolving dependencies,
and compiling modules into offline repositories.

## Structure

- `source/` – Source code of each module (downloaded from GitHub releases).
- `packages/` – Compiled binaries / wheels.
- `offline-repo/` – Local offline repository (USB/SSD/NAS).

## Usage

Run `python configure/build_env.py` to download all modules, resolve dependencies,
and install them into the local environment.
