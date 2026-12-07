# GOD Roadmap – Entwicklungsphasen

Steuerung der Entwicklung in kontrollierten Phasen (Master-Prompt §51).
Status: Phase 0 in Arbeit, Phase 1+ warten auf Freigabe.

| Phase | Inhalt | Status |
|---|---|---|
| **0** | Projektinitialisierung, Architektur, Anforderungen, Prototyp | IN PROGRESS |
| 1 | Bootstrap: Hardware Detection, Profile, Configurator, Build Manifest | PENDING |
| 2 | Mini-GOD: Source Downloader/Verification, Build Engine, Dependency Resolver, Cache, Offline Repo | PENDING |
| 3 | Installation: Installer, Storage, Partitionierung, Bootloader, First Boot, Post Install, Test Engine | PENDING |
| 4 | Recovery: Startproblemanalyse, Recovery Env, Bootloader-Reparatur, Factory/Snapshot, Setup-Nachinstallation, Key Mgmt | PENDING |
| 5 | Core & Module: GOD Core, POSIX, Module Manager, AppStore, Debian/DietPi/Ubuntu-Profile | PENDING |
| 6 | Desktop: Desktop Env, Control Center, Appearance, Organizer, Dock, Widgets, Notifications, LiveDesktop | PENDING |
| 7 | KI: AI Provider Framework, Ollama, JARVIS, Sprachsteuerung, Agenten, Tool Permissions, Wissensdatenbanken | PENDING |
| 8 | Character & Entertainment: Video-/3D-Charaktere, Packs, Personality, JARVIS Avatar, Screensaver | PENDING |
| 9 | Kompatibilität: Windows, Android, macOS, iOS/iPadOS, DOS, Retro, Commodore, Gaming, Virtualisierung | PENDING |
| 10 | Hardware & Embedded: GPU, Advanced Hardware, 3D Display, Optical/LightScribe, Embedded Debugging, HiL, Firmware | PENDING |
| 11 | Server: Headless, Server AppStore, Web Management, Netzwerkdienste, Automatisierung | PENDING |
| 12 | Release Engineering: Reproducible Builds, Multi-Arch, Images, ISO, Offline-/Recovery-Medien, Sicherheitsprüfung, POSIX-Matrix, Release-Doku | PENDING |

## Meilensteine & Codenamen (Master-Prompt §52, REQ-0171)

- **GOD 0.1 – Alpha (Apollo / Prometheus)**: Core & Bootstrap, Hardware Detection, Build Engine, Installer & Boot Manager, Recovery, Modul Manager, AppStore, Signature Design Black & Gold Universe *(aktuell)*.
- **GOD 0.2–0.6 – Beta (Athena)**: Debian/DietPi/Ubuntu-Stabilität, Recovery-Härtung, Control Center.
- **GOD 0.7–0.8 – Gamma (Hermes)**: Kompatibilität (Windows/Wine, Android, Gaming), Multi-Arch.
- **GOD 0.9 – Delta (Hephaestus)**: KI, JARVIS & Characters, LiveDesktop.
- **GOD 1.0 RC – Epsilon (Thor)**: Reproducible Builds, Security Audits, Härtung.
- **GOD 1.0 Stable – Zeta (Zeus)**: Erstes stabiles GOD-Release.
- **GOD Assembler Edition (Zukunft / Langzeitziel, REQ-0170 & IDEA-0002)**: Vollständig in reinem Assembler (x86_64, ARM64, RISC-V) umgesetztes, POSIX-konformes Betriebssystem ohne Linux/C-Abhängigkeit.

> Die Versionsnummer allein ist **kein** Nachweis der Produktreife.
## Universelle Plattform und Migration

Diese Phasenfolge ergänzt die frühere Alpha-Roadmap. Die Nummern entsprechen
§37 des Erweiterungsauftrags. Pro Phase werden Nachweise und ein Checkpoint
abgelegt. Zielsystemfreigaben bleiben getrennt von Entwicklungsmeilensteinen.

| Phase | Ergebnis und Abnahme | Stand |
| --- | --- | --- |
| 1 | Bestandsaufnahme, Machbarkeitsanalyse und Hardware-Kompatibilitätsmatrix | Dokumentiert |
| 2 | Minimal Core und Feature-Planer mit Paket-, Quell- und Konfliktprüfung | Lesender Planer und signierte Indexsimulation getestet, Paketdateien und VM offen |
| 3 | Sitzungsverwaltung, GODy und Headless-Wechsel mit Wiederanlauf | Offen |
| 4 | Persönliche Konfiguration und portabler Systempass | Offen |
| 5 | Hardwareprofile, BSP, Treiber und Firmware-Metadaten | Offen |
| 6 | Checkpoint, unabhängiges Backup, Lizenzinventar und Rollback | Offen |
| 7 | Offline-Recovery, Diagnose und freigabepflichtige Selbstheilung | Offen |
| 8 | Migration innerhalb der Architektur und Neuprüfung der Aktivierungen | Offen |
| 9 | Architekturwechsel über UMP und Neuinstallation der Zielpakete | Offen |
| 10 | Stateless, persistente und verschlüsselte Live-Profile | Offen |
| 11 | Vollständiger und teilweiser RAM-Modus mit Speichergate | Offen |
| 12 | Image Studio mit Staging, Testboot und bootfähigen Ausgaben | Offen |
| 13 | Rettungsmedium, Schreibschutz, Datenrettung und Sicherheitsdiagnose | Offen |
| 14 | Raspberry Pi und Orange Pi je Board und Revision | Offen |
| 15 | Mobile Edition mit adaptiver Oberfläche und realen Gerätetests | Offen |
| 16 | Optionale KI-Integration mit Berechtigungs- und Offline-Prüfungen | Offen |
| 17 | Hardware-, Sicherheits-, Upgrade- und Release-Abnahme | Offen |

Phase 2 hat einen **lesenden Feature-Planer** für Minimal Core und
Headless. Die isolierte APT-Indexprüfung ist getestet. Paketdateien und Installations-Staging bleiben offen. xRDP-Upgrade und ISO-Boot bleiben offene Abnahmeprüfungen des
Referenzsystems. [Architektur](../architecture/UNIVERSAL_SYSTEM.md) ·
[Hardwarematrix](../testing/UNIVERSAL_HARDWARE_MATRIX.md)

### Optionale VPN-Paketbeschaffung

Für Phase 17 ist ein opt-in VPN-Test für Online-Paketabrufe vorgesehen.
Prüfungen umfassen DNS, IPv4, IPv6 und Abrufstopp bei Tunnelausfall.
HTTPS, APT-Signaturen und der lokale Offline-Spiegel bleiben Teil des
Beschaffungswegs. [IDEA-0007](../ideas/IDEA-0007-vpn-package-transport.md)

### TVs, Konsolen und Mikrocontroller

Nach dem BSP-Fundament in Phase 14 einen separat gebauten ESP32-Firmware-Port
mit externem Datenspeicher prüfen. In Phase 15 TV-Oberfläche mit D-Pad und
HDMI-Box für ältere Geräte vorbereiten. Konsolen bleiben eine
Machbarkeitsprüfung über dokumentierte Herstellerwege. Ein eigener
Bootloader ist nur für ausdrücklich vorgesehene Geräte mit geeigneter
Bootkette eingeplant. [IDEA-0008](../ideas/IDEA-0008-tv-console-esp32.md)

### Smartwatches

In Phase 15 Wear OS und watchOS als Begleit-App-Ziele prüfen. Offene
Uhren-Firmware folgt dem Embedded-Fundament. Abnahme je Modell mit
Lesbarkeit, Offline-Anzeige, Kopplung und Akkutest.
[IDEA-0009](../ideas/IDEA-0009-smartwatches.md)

### Netzwerkboot ohne USB

In Phase 12 ein signiertes GOD-Live-/Recovery-Abbild über UEFI-Netzwerkboot
oder iPXE in einer isolierten VM starten. Heimserver, NAS und HTTPS-Quelle
auf einem VPS als getrennte Bereitstellungsvarianten prüfen. Für Geräte
ohne autorisierten Netzwerkstart die Client-Anbindung untersuchen.
[IDEA-0010](../ideas/IDEA-0010-network-boot.md)

### Abnahmefolge für Backup, Lizenz und Migration

1. Lesende Vorprüfung mit synthetischen Nachweisen, ohne Ausführung.
2. Lokales verschlüsseltes Dateibackup und Restore in temporäre Ziele. Danach
   inkrementelle Ketten, beschädigte und fehlende Teile, Schlüsselverlust,
   Abbruch, Rollback und Offline-Recovery prüfen.
3. Lizenzinventar, Hardwarebindung und Übertragbarkeit mit Testdaten. Offizielle
   Herstelleradapter erst nach Prüfung und separater Freigabe erproben.
4. Signiertes Migrationspaket und Systempass mit Ziel-Paketauflösung. Restore von
   Daten und Profilen in getrennte x86-64- und ARM64-VMs, anschließend
   gerätespezifische Nachweise auf freigegebener Hardware.
5. Text- und Grafikassistent mit gemeinsamer Vorprüfung und expliziter Freigabe.
   Danach Integration in Recovery und Image Studio sowie zusätzliche Speichermedien.

[Verbindliche Spezifikation](../requirements/BACKUP_MIGRATION_SPEC.md)

### Auswählbare Startanzeige

Stiller Start, einmaliger Diagnosestart und separat wählbares flüchtiges
Bootprotokoll gehören zur Boot- und Recovery-Planung.
[IDEA-0011](../ideas/IDEA-0011-quiet-boot.md)

### GOD-Sitzung auf Xfce

Ein Sitzungsadapter startet im vorhandenen Displaymanager eine wählbare
GOD-Arbeitsfläche auf Xfce. [Installation und VM-Abnahme](../GOD_DESKTOP_SESSION.md).

### DietPi als Referenz für ein eigenes GOD-Image

Der DietPi-Installer wandelt ein laufendes Debian-basiertes System um.
Die DietPi-Dokumentation weist darauf hin, dass installierte APT-Software
und Benutzerdaten entfernt werden. Für GOD kommt dieser Ansatz nur auf
einer frischen, entbehrlichen Testbasis infrage. Die bestehende VM GOD Test
bleibt das Debian-Referenzsystem für die Desktop- und xRDP-Abnahme.

Für einen späteren Image-Prototyp die Debian-Basis und den Installer-Stand
festhalten. Erst das DietPi-Basisimage booten und prüfen, dann den
GOD-Sitzungsadapter hinzufügen und den Start in einer separaten VM abnehmen.
SBC-Images benötigen zusätzlich gerätespezifische Boot-, Treiber- und
Grafiktests. Status: geplant.

[DietPi – Make your own distribution](https://dietpi.com/docs/hardware/#make-your-own-distribution)
