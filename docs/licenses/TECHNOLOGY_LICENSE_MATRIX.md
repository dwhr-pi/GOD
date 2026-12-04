# Technologie- und Lizenzmatrix (Phase 0)

> **Wichtig:** In Phase 0 ohne Netzwerkzugriff erstellt. Angaben basieren auf
> allgemein bekannten Metadaten der genannten Upstream-Projekte und sind **vor
> Verwendung online zu verifizieren** (Lizenz, Pflegezustand, Commit-Pin).
> Herkunfts-Label je Komponente beachten.

Legende Herkunft: `SOURCE BUILD` · `DISTRO PKG` · `PREBUILT OSS` ·
`PROPRIETARY` · `EXPERIMENTAL` · `EXTERNAL SERVICE`

## Basis & Build

| Komponente | Quelle | Lizenz (verifizieren) | Herkunft | Pflege |
|---|---|---|---|---|
| DietPi | github.com/MichaIng/DietPi | GPL-2.0 | DISTRO PKG | aktiv |
| Debian | debian.org | frei (DFSG) | DISTRO PKG | aktiv |
| Ubuntu LTS | ubuntu.com | frei (meist GPL) | DISTRO PKG | aktiv |

## Boot & Recovery

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| GRUB | gnu.org/software/grub | GPL-3.0 | SOURCE BUILD | aktiv |
| systemd-boot | github.com/systemd/systemd | LGPL-2.1 | DISTRO PKG | aktiv |
| rEFInd | rodsbooks.com/refind | GPL-3.0 | SOURCE BUILD | aktiv |
| EDK II | github.com/tianocore/edk2 | BSD-2 | SOURCE BUILD | aktiv |

## Sicherheit & Identität

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| cryptsetup/LUKS2 | gitlab.com/cryptsetup/cryptsetup | GPL-2.0 | DISTRO PKG | aktiv |
| Linux PAM | github.com/linux-pam/linux-pam | GPL/BSD | DISTRO PKG | aktiv |
| TPM2-TSS | github.com/tpm2-software/tpm2-tss | BSD-2 | DISTRO PKG | aktiv |
| libfido2 | github.com/Yubico/libfido2 | BSD-2 | DISTRO PKG | aktiv |
| OpenSSH | openssh.com | BSD | DISTRO PKG | aktiv |
| GnuPG | gnupg.org | GPL-3.0 | DISTRO PKG | aktiv |
| Keycloak | github.com/keycloak/keycloak | Apache-2.0 | EXTERNAL/OPTIONAL | aktiv |
| OpenBao | github.com/openbao/openbao | MPL-2.0 | EXTERNAL/OPTIONAL | aktiv |
| AppArmor | gitlab.com/apparmor/apparmor | GPL-2.0 | DISTRO PKG | aktiv |
| SELinux | github.com/SELinuxProject/selinux | GPL | DISTRO PKG | aktiv |
| nftables | netfilter.org | GPL-2.0 | DISTRO PKG | aktiv |
| ClamAV | github.com/Cisco-Talos/clamav | GPL-2.0 | DISTRO PKG | aktiv |
| Lynis | github.com/CISOfy/lynis | GPL-3.0 | DISTRO PKG | aktiv |
| Trivy | github.com/aquasecurity/trivy | Apache-2.0 | PREBUILT OSS | aktiv |
| Syft | github.com/anchore/syft | Apache-2.0 | PREBUILT OSS | aktiv |
| Grype | github.com/anchore/grype | Apache-2.0 | PREBUILT OSS | aktiv |

## Paket-/AppStore

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| Flatpak | github.com/flatpak/flatpak | LGPL-2.1 | DISTRO PKG | aktiv |
| AppImageKit | github.com/AppImage/AppImageKit | MIT | DISTRO PKG | reduziert |

## Desktop

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| KDE Plasma | invent.kde.org | GPL/LGPL | DISTRO PKG | aktiv |
| GNOME | gitlab.gnome.org | GPL/LGPL | DISTRO PKG | aktiv |
| XFCE | gitlab.xfce.org | GPL/LGPL | DISTRO PKG | aktiv |
| LXQt | github.com/lxqt | LGPL | DISTRO PKG | aktiv |
| Wayland | gitlab.freedesktop.org/wayland | MIT | DISTRO PKG | aktiv |

## KI & JARVIS

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| Ollama | github.com/ollama/ollama | MIT | SOURCE BUILD | aktiv |
| Open WebUI | github.com/open-webui/open-webui | BSD-3 | SOURCE BUILD | aktiv |
| Whisper | github.com/ggml-org/whisper.cpp | MIT | SOURCE BUILD | aktiv |
| OpenClaw | github.com/openclaw/openclaw | unbekannt (prüfen) | EXPERIMENTAL | unbekannt |
| Ultimate KI Setup | github.com/dwhr-pi/… | unbekannt (prüfen) | EXPERIMENTAL | unbekannt |

## Kompatibilität

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| Wine / Staging | gitlab.winehq.org | LGPL-2.1 | DISTRO PKG | aktiv |
| Winetricks | github.com/Winetricks/winetricks | LGPL | DISTRO PKG | aktiv |
| Bottles | github.com/bottlesdevs/Bottles | GPL-3.0 | DISTRO PKG | aktiv |
| Lutris | github.com/lutris/lutris | GPL-3.0 | DISTRO PKG | aktiv |
| DXVK | github.com/doitsujin/dxvk | MIT | SOURCE BUILD | aktiv |
| VKD3D-Proton | github.com/HansKristian-Work/vkd3d-proton | LGPL | SOURCE BUILD | aktiv |
| Proton | github.com/ValveSoftware/Proton | BSD/LGPL | SOURCE BUILD | aktiv |
| Proton-GE | github.com/GloriousEggroll/proton-ge-custom | gemischt | PREBUILT OSS | aktiv |
| Waydroid | github.com/waydroid/waydroid | GPL-3.0 | DISTRO PKG | aktiv |
| Darling | github.com/darlinghq/darling | GPL-3.0 | SOURCE BUILD | aktiv |
| libimobiledevice | github.com/libimobiledevice | LGPL | DISTRO PKG | aktiv |
| DOSBox-X/Staging | github.com/joncampbell123/dosbox-x | GPL-2.0 | DISTRO PKG | aktiv |
| VICE | vice-emu.sourceforge.io | GPL-2.0 | DISTRO PKG | aktiv |
| FS-UAE | github.com/FrodeSolheim/fs-uae | GPL-2.0 | DISTRO PKG | aktiv |

## Virtualisierung, Gaming, Server

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| QEMU/KVM/libvirt/virt-manager | github.com/qemu/qemu | GPL/LGPL | DISTRO PKG | aktiv |
| RetroArch/MAME/Dolphin/PCSX2/PPSSPP | diverse | GPL | DISTRO PKG | aktiv |
| Docker / Podman | diverse | Apache-2.0 | DISTRO PKG (optional) | aktiv |
| Cockpit | github.com/cockpit-project | LGPL | DISTRO PKG | aktiv |

## Debugging & Embedded

| Komponente | Quelle | Lizenz | Herkunft | Pflege |
|---|---|---|---|---|
| GDB | sourceware.org/gdb | GPL-3.0 | DISTRO PKG | aktiv |
| LLDB | github.com/llvm/llvm-project | Apache-2.0 | DISTRO PKG | aktiv |
| OpenOCD | github.com/openocd-org/openocd | GPL-2.0 | SOURCE BUILD | aktiv |
| pyOCD | github.com/pyocd/pyOCD | Apache-2.0 | SOURCE BUILD | aktiv |
| CMSIS-DAP | github.com/ARM-software/CMSIS-DAP | Apache-2.0 | SOURCE BUILD | aktiv |
| SEGGER J-Link | segger.com | PROPRIETARY | PROPRIETARY (optional) | aktiv |
| bpftrace | github.com/bpftrace/bpftrace | Apache-2.0 | DISTRO PKG | aktiv |

## Identifizierte Risiken / nicht empfohlen (Phase 0)

- **OpenClaw / Ultimate-KI-Setup**: Lizenz & Pflege unbekannt → als EXPERIMENTAL,
  vor Nutzung prüfen (REQ-0110).
- **AppImageKit**: reduzierte Pflege → AppImage-Unterstützung beobachten.
- **LightScribe**: historisch/proprietär, kaum gepflegt → als EXPERIMENTAL kennzeichnen (REQ-0140).
- **Snap**: optional, daemon-/systemd-lastig → nicht als zwingend (REQ-0071).
- **Docker**: optional, nie zwingend für Core (REQ-0008).