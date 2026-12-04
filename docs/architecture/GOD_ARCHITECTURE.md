# GOD Systemarchitektur

Status: Phase 0 – Entwurf (REQ-0010, REQ-0011, REQ-0012)

## Überblick

GOD gliedert sich in vier zentrale Systembereiche, die über klar definierte
Schnittstellen zusammenwirken. Der **GOD Core** wird distributionsunabhängig
gehalten; plattformspezifische Funktionen werden über **Adapter** angebunden.

```text
┌──────────────────────────────────────────────────────────────┐
│                     GOD Runtime Operating System               │
│  Core · Desktop · Control Center · AppStore · Module Manager   │
│  Hardware Manager · AI/JARVIS · LiveDesktop · Characters · …   │
└──────────────────────────────────────────────────────────────┘
        ▲ installiert durch
┌───────┴─────────────┐
│ GOD Installer &     │  Partitionierung · Boot Manager · Recovery
│ Boot Manager        │
└─────────────────────▲
        ▲ erzeugt Abbild
┌───────┴─────────────┐
│ Mini-GOD Build Env. │  Quellen · Downloads · Build · Offline-Repo
└─────────────────────▲
        ▲ Build-Manifest
┌───────┴─────────────┐
│ GOD Bootstrap &     │  Hardwareerkennung · Configurator · Manifest
│ Configurator        │
└─────────────────────┘
```

## 1. GOD Bootstrap & Configurator (`bootstrap/`, `configurator/`)

- Hardwareerkennung (siehe `hardware/`), Systemanalyse, Benutzerkonfiguration
- Auswahl: Zielarchitektur, Basisdistribution, Systemmodule, Sprache
- Erzeugt `build-manifest.yaml`, bereitet Build & Installation vor

## 2. Mini-GOD Build Environment (`mini-god/`)

- Minimales, temporäres, möglichst unabhängiges Linux-System
- Quellcodeverwaltung, Paketverwaltung, Abhängigkeitsauflösung, Downloadverwaltung
- Offline-Repository, Build-Prozesse, Verifikation, Build-Cache, Tests
- Erzeugt installierbare Systemabbilder

## 3. GOD Installer & Boot Manager (`installer/`, `bootmanager/`, `recovery/`)

- Installation, Partitionierung, Bootmanagement, Multiboot, Systemreparatur
- Startproblemanalyse, Werkswiederherstellung, Recovery, Schlüsselverwaltung
- Nachinstallation von Setup & Bootloader

## 4. GOD Runtime Operating System (`core/`, `desktop/`, `ai/`, …)

- Enthält je nach Konfiguration: GOD Core, Desktop, AppStore, Module Manager,
  Control Center, Hardware Manager, KI, JARVIS, LiveDesktop, Character Engine,
  Screensaver, Entwicklungsumgebung, Serverfunktionen, Virtualisierung,
  Emulatoren, Kompatibilitätsschichten, Sicherheitsfunktionen

## Architekturprinzipien

- **Distribution-independent GOD Core**: gemeinsame POSIX-Schnittstellen;
  Linux-spezifische Technologien (eBPF, Wayland, systemd, KVM …) nur als
  plattformabhängige Erweiterungen (Adapter).
- **Modul statt Core-Änderung**: neue Funktionen bevorzugt als `.godmodule`.
- **Schnittstellen**: gemeinsame GOD-Konfigurationsschnittstellen (Control Center),
  öffentliche Appearance API, austauschbare KI-Provider-Schnittstelle,
  standardisierte Debugger-Anbindung (GDB/MI, DAP, MCP).
- **Sicherheitsschichten**: Intent Engine → Command Planner → Permission Manager →
  Execution Sandbox (für JARVIS/Aktionen).

## Offene Architekturentscheidungen

- Lizenz: siehe `docs/decisions/ADR-0001-license.md`.
- Basis-Desktop-Technologie (KDE/GNOME/XFCE/LXQt; Wayland/X11): Bewertung in Phase 6.
- Boot-Manager-Abstraktion (GRUB/systemd-boot/rEFInd/EDK II): Bewertung in Phase 3/4.