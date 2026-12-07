# GOD Master-Anforderungskatalog (Requirements Catalog)

Konsolidierter Anforderungskatalog aus dem Master-Development-Prompt.
Jede Anforderung besitzt eine ID `REQ-XXXX` und ist in
`GOD_REQUIREMENTS_MATRIX.yaml` rückverfolgbar (Herkunft → Implementierung → Test → ADR).

Status: `IDEA` · `PROPOSED` · `ANALYZING` · `PLANNED` · `IN DEVELOPMENT` ·
`TESTING` · `DOCUMENTED` · `COMPLETED` · `DEFERRED` · `REJECTED` · `SUPERSEDED`

---

## A. Grundsätze & Normen

- **REQ-0001** Open Source First; proprietäre Komponenten nur optional. — PROPOSED
- **REQ-0002** POSIX-Konformität (IEEE Std 1003.1-2024) anstreben, nicht behaupten. — PROPOSED
- **REQ-0003** Offline First; fehlende Internetverbindung erzeugt keinen Fehler. — PROPOSED
- **REQ-0004** Privacy by Design, Security by Design. — PROPOSED
- **REQ-0005** Herkunftskennzeichnung jeder Komponente. — PROPOSED
- **REQ-0006** Reproducible Builds, SBOM, verifizierte Downloads. — PROPOSED
- **REQ-0007** Accessibility by Design, Recovery by Design. — PROPOSED
- **REQ-0008** Docker keine zwingende Voraussetzung für Core/Bootstrap/Installer/Recovery. — PROPOSED

## B. Systemarchitektur

- **REQ-0010** Vier Systembereiche: Bootstrap/Configurator, Mini-GOD, Installer/Boot, Runtime. — PROPOSED
- **REQ-0011** Distributionsunabhängiger GOD Core mit Adaptern pro Basisdistribution. — PROPOSED
- **REQ-0012** Keine unnötige Bindung an systemd/D-Bus/eine Distribution. — PROPOSED

## C. Basisbetriebssysteme

- **REQ-0020** Erste Plattform DietPi; Referenz Ubuntu LTS; weitere geplant. — PROPOSED
- **REQ-0021** Inkompatible Debian-/Ubuntu-Quellen nicht vermischen; eigene Adapter. — PROPOSED

## D. Hardware Detection & Profiles

- **REQ-0030** Automatische Hardwareerkennung (CPU, GPU, RAM, Datenträger, Firmware/Boot, Netzwerk). — IN DEVELOPMENT
- **REQ-0031** Ergebnis in `hardware-profile.yaml`; unterscheide erkannt/getestet/unbekannt/nicht unterstützt. — IN DEVELOPMENT
- **REQ-0032** Vorkonfigurierte Hardwareprofile + änderbare Modul-Empfehlungen. — PROPOSED

## E. Build & Installation

- **REQ-0040** Mehrstufiger Installationsprozess (Bootstrap → … → Runtime). — PROPOSED
- **REQ-0041** Online/Offline/Hybrid/Quellcode/Paket/Binary-Installationsmodi. — PROPOSED
- **REQ-0042** `build-manifest.yaml`; Verifikation via Prüfsummen/GPG/Commit-Hashes/SBOM. — IN DEVELOPMENT
- **REQ-0043** Offline-Repository auf diversen Medien; Wiederverwendung verifizierter Komponenten. — PROPOSED

## F. Boot Manager & Recovery

- **REQ-0050** Grafischer GOD Boot Manager (Abstraktion über GRUB/systemd-boot/rEFInd/EDK II). — PROPOSED
- **REQ-0051** Multiboot-Erkennung, Boot-Einträge verwalten, Recovery/Safe/Debug-Boot. — PROPOSED
- **REQ-0052** Recovery-Umgebung: Detect→Diagnose→Explain→Plan→Confirm→Backup→Repair→Retest→Report. — PROPOSED
- **REQ-0053** Werkswiederherstellung in Stufen (Repair/Reset/Factory/Snapshot/Reinstall). — PROPOSED
- **REQ-0054** Nachinstallierbarer Setup- & Boot-Manager-Installer; EFI nie ungefragt überschreiben. — PROPOSED

## G. Identität & Sicherheit

- **REQ-0060** Zentrale Identitäts-/Schlüsselverwaltung (Lokal, TPM, FIDO2, Recovery-Schlüssel). — PROPOSED
- **REQ-0061** Optionale, aktivierte Online-Recovery; keine Hintertürschlüssel; Offline-Alternative. — PROPOSED
- **REQ-0062** Zentrales Sicherheitsframework (Secure Boot, LUKS, AppArmor/SELinux, nftables, SBOM). — PROPOSED

## H. Module & AppStore

- **REQ-0070** Modulmanager mit Format `.godmodule` und Zustandsmodell. — PROPOSED
- **REQ-0071** Universeller AppStore (APT/Flatpak/AppImage/GitHub/GOD Modules …) mit Abhängigkeitsauflösung. — PROPOSED

## I. Desktop & Appearance

- **REQ-0080** Einheitliche GOD-Desktop-Erfahrung auf bestehenden offenen Technologien. — PROPOSED
- **REQ-0081** Control Center als zentrale Systemverwaltung. — PROPOSED
- **REQ-0082** Appearance Engine + `.godtheme` + Theme SDK + öffentliche Appearance API. — PROPOSED
- **REQ-0083** Desktop Organizer + Dock. — PROPOSED

## J. LiveDesktop, Characters, Screensaver

- **REQ-0090** LiveDesktop (statisch/animiert/Video/SVG/HTML/WebGL/3D) mit Offline-Fallback. — PROPOSED
- **REQ-0091** Character Engine (Variante A: transparentes Video; Variante B: Echtzeit-3D) + `.godcharacter`. — PROPOSED
- **REQ-0092** Charaktere optional mit JARVIS; vom Benutzer kontrollierbar; altersbeschränkte Inhalte getrennt. — PROPOSED
- **REQ-0093** Screensaver Engine; getrennt von sicherer Bildschirmsperre. — PROPOSED

## K. Benachrichtigungen, Widgets, Ressourcen

- **REQ-0100** Zentrales Benachrichtigungs-/Widget-Center mit Datenschutz auf Sperrbildschirm. — PROPOSED
- **REQ-0101** Resource-/Performance-Manager mit Profilen; automatische Reduktion kontrollierbar. — PROPOSED

## L. KI & JARVIS

- **REQ-0110** AI-Provider-Framework (lokal bevorzugt, extern nur aktiviert); Ollama/Open WebUI u. a. — PROPOSED
- **REQ-0111** JARVIS-Funktionen + Sicherheitsarchitektur (Intent→Planner→Permission→Sandbox→Aktion). — PROPOSED
- **REQ-0112** Prompt-Injection-Schutz; KI-Ausgaben sind nicht vertrauenswürdig. — PROPOSED

## M. Debugging & Embedded

- **REQ-0120** Embedded Debugging & Hardware Intelligence (GDB/LLDB/OpenOCD/QEMU/eBPF). — PROPOSED
- **REQ-0121** JARVIS Debugging Agent; standardmäßig lesender Zugriff; Schreibzugriff nur mit Freigabe. — PROPOSED

## N. Kompatibilität

- **REQ-0130** Windows (Wine/Proton), Android (Waydroid), macOS (Darling), iOS/iPadOS (Geräteverwaltung), DOS/Retro, Commodore, Gaming, Virtualisierung. — PROPOSED
- **REQ-0131** Keine vollständige Kompatibilität versprechen; rechtmäßige Assets/ROMs voraussetzen. — PROPOSED

## O. Hardware-Erweiterungen

- **REQ-0140** LG D2342PY 3D-Modul; LG BH10LS30 Optical/Blu-ray/LightScribe (Verfügbarkeit prüfen). — PROPOSED

## P. Server, Sprache, Branding, Release

- **REQ-0150** Headless-Server-Betrieb + optionale Servermodule. — PROPOSED
- **REQ-0151** Sprachsystem (DE/EN initial) + Barrierefreiheit. — PROPOSED
- **REQ-0152** GOD Branding (assets/branding/god) + austauschbare Branding-Profile. — PROPOSED
- **REQ-0153** Reproducible Multi-Arch-Builds, ISO, Offline-/Recovery-Medien. — PROPOSED

## Q. Prozess & Werkzeuge

- **REQ-0160** Ideen-/Anforderungsmanagement (IDEA-xxxx, ADR-xxxx). — IN DEVELOPMENT
- **REQ-0161** Verbindlicher Entwicklungs-Workflow + Checkpoint/Pause-System. — IN DEVELOPMENT
- **REQ-0162** GOD Prompt Compiler & Auditor (konsolidierter Master-Prompt). — PROPOSED
- **REQ-0163** Testframework + GitHub-Actions-CI; reale Hardwaretests nicht simulieren. — PROPOSED

## R. Zukunftsarchitektur & Nomenklatur

- **REQ-0170** GOD Pure Assembler Edition: Nach Stabilisierung des Referenzsystems Aufbau einer funktional identischen, POSIX-konformen Assembler-Version (x86_64, ARM64, RISC-V) ohne Linux/C-Abhängigkeit (siehe IDEA-0002). — PLANNED
- **REQ-0171** Codenamen- und Nomenklaturschema: Interne Versionierung nach griechischen Buchstaben (Alpha bis Zeta) kombiniert mit antiken Götternamen (Alpha – Apollo bis Zeta – Zeus) für GOD und GODy (siehe GOD_CODENAME_SCHEME.md). — IN DEVELOPMENT
## S. Universelle Plattform und Migration

- **REQ-0180** Hardwareprofile, BSP und nachweisbare Gerätekompatibilität (§§2–3, 5, 11–12, 14, 26, 34–36). — IN DEVELOPMENT
- **REQ-0181** Minimal Core, Module, Paketpolitik, Installationsprofile, Sitzungswechsel, adaptive Oberfläche und Offline-First (§§1, 4–10, 27–32). — IN DEVELOPMENT
- **REQ-0182** Hardwaremigration, Selbstheilung, Recovery, Last Known Good und Datenrettung (§§13–17, 23–26). — PROPOSED
- **REQ-0183** Live-, RAM- und ISO-Image-Studio einschließlich Staging und optischer Ziele (§§18–22). — PROPOSED
- **REQ-0184** UBMM, Backup-Arten und unabhängige Sicherung vor Migration, Integrität und getestete Wiederherstellung (§§40–43, 54–56). — PROPOSED
- **REQ-0185** ULAM, verschlüsseltes Inventar, offizielle Aktivierung und Behandlung hardwaregebundener Schlüssel (§§44–49). — PROPOSED
- **REQ-0186** Versioniertes UMP und optionaler UPSP über Architekturen und Geräteklassen hinweg (§§50–53, 56, 58). — PROPOSED
- **REQ-0187** Referenzprojekte, bestehendes KI-Setup, Roadmap und verifizierbare Abnahmestufen (§§33–39, 57–58). — IN DEVELOPMENT

- **REQ-0188** Verbindliche Vorprüfung und ausdrückliche Bestätigung eines konkreten Migrationsplans, grafischer und textbasierter Assistent, Quellerhalt und Offline-Recovery (§§59–67). — PROTOTYP (lesende Vorprüfung).
