# GOD Abhängigkeitsmatrix (Dependency Matrix) – Phase 0

Beschreibt die Abhängigkeiten der GOD-Systembereiche untereinander und zu
externen Komponenten. Dient der Build-/Installationsplanung (REQ-0042, REQ-0043).

## Interne Abhängigkeiten (Systembereiche)

```text
Bootstrap & Configurator
  └─ benötigt: Hardware Detection Engine (hardware/)
       └─ erzeugt: build-manifest.yaml
Mini-GOD Build Environment
  └─ benötigt: build-manifest.yaml, Offline-Repository
Installer & Boot Manager
  └─ benötigt: Installationsabbild (aus Mini-GOD), build-manifest.yaml
Recovery
  └─ benötigt: Boot Manager, Offline-Repository / Recovery-Medien
GOD Runtime
  └─ benötigt: installiertes Abbild, Module Manager
       ├─ Module/AppStore → benötigt GOD Core
       ├─ Desktop/Control Center → benötigt GOD Core
       ├─ AI/JARVIS → benötigt GOD Core, optional Ollama
       └─ Compatibility → benötigt GOD Core, optional Kernel-Module
```

## Externe Abhängigkeiten (Beispiele, zu verifizieren)

| Systembereich | Externe Abhängigkeit | Typ | zwingend? |
|---|---|---|---|
| Bootstrap | Python 3 (Prototyp) | SOURCE BUILD | ja (Phase 0) |
| Mini-GOD | DietPi/Debian-Paketquellen | DISTRO PKG | ja |
| Mini-GOD | Git, Compiler-Toolchain | DISTRO PKG | ja |
| Installer | parted/gdisk, dosfstools, grub/efi | DISTRO PKG | ja |
| Recovery | LUKS2, LVM, fsck, smartmontools | DISTRO PKG | ja |
| Core | POSIX C-Bibliothek (glibc/musl) | DISTRO PKG | ja |
| Module/AppStore | APT, Flatpak, AppImage | DISTRO PKG | nein (optional je Profil) |
| AI/JARVIS | Ollama, whisper.cpp | SOURCE BUILD | nein (optional) |
| Compatibility | Wine/Proton, Waydroid, Darling | DISTRO PKG | nein (optional) |
| Debugging | GDB, OpenOCD, QEMU | DISTRO PKG | nein (optional) |
| Server | Nginx, Podman, … | DISTRO PKG | nein (optional) |

## Zyklische/Problem-Abhängigkeiten (Risiken)

- **systemd**: von vielen Distro-Paketen vorausgesetzt, aber GOD Core soll nicht
  zwingend daran hängen → über Adapter isolieren (REQ-0012).
- **Snap**: zieht systemd-Socket-/Mount-Abhängigkeiten nach sich → optional halten.
- **Docker**: optional, nie für Core/Bootstrap/Installer/Recovery (REQ-0008).
- **Proprietäre Treiber** (NVIDIA): können Kernel-/DKMS-Abhängigkeiten erzeugen →
  optional und gekennzeichnet.

## Auflösungsstrategie

- Zentrale Abhängigkeitsauflösung im Module Manager / AppStore (REQ-0071).
- Pro Basisdistribution eigene Adapter/Kompatibilitätsprofile (REQ-0021).
- Verifikation aller externen Komponenten via Checksummen/GPG/Commit-Pin (REQ-0042).