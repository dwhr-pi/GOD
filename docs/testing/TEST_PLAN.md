# GOD Testplan (Phase 0)

Teststrategie gemäß Master-Prompt §45. Teststatus: PASS / FAIL / BLOCKED /
NOT TESTED / NOT APPLICABLE. Reale Hardwaretests werden **nicht** durch simulierte
Ergebnisse ersetzt.

## Testkategorien (langfristig)

Unit · Integration · Build · Installation · Start · Funktion · POSIX · Security ·
Abhängigkeit · Hardware · Performance · Recovery · Update · Rollback ·
Deinstallation · Wiederinstallation · Offline · Persistenz · Dokumentation.

## Testumgebungen

- QEMU/KVM (bevorzugt), VirtualBox/VMware soweit verfügbar, reale Hardware, HiL.
- GitHub-Actions-CI (REQ-0163).

## Phase-0-Tests (konkret)

| ID | Test | Methode | Status |
|---|---|---|---|
| T-0001 | Hardware-Detection-Prototyp läuft fehlerfrei | `python hardware/hardware_detection.py` auf Host | PASS |
| T-0002 | Prototyp erzeugt gültiges `hardware-profile.yaml` | Validierung der YAML-Struktur | PASS |
| T-0003 | Unit-Tests des Prototyps | `python -m pytest tests/` bzw. `unittest` | PASS |
| T-0004 | POSIX-Portabilität | Linux-Matrix | NOT TESTED (kein Linux) |
| T-0005 | Build | Build-Environment | NOT APPLICABLE (Phase 0) |
| T-0006 | Reale Hardware | echte Zielgeräte | NOT TESTED |

## Nächste Tests (Phase 1)

- Ausbau Hardware Detection: CPU/GPU/RAM/Datenträger/Firmware/Netzwerk (REQ-0030).
- POSIX-Testmatrix + Portabilitätstests (REQ-0002).
- Configurator → Build-Manifest-Generator.
## Abnahme der universellen Plattform

| Prüfblock | Test und Freigabekriterium |
| --- | --- |
| Features | Abhängigkeiten und Konflikte, unbekannte/gesperrte Hardware, Reproduzierbarkeit, Offline-Paketquellen, partielle Fehler und idempotente Wiederholung. Trockener Plan schreibt nichts. |
| Backup | Ungenügender Platz, Teilabbruch, getrenntes Ziel, SHA-256, fehlende Teilmedien, manipuliertes Manifest und fehlender Schlüssel. Integritätsprüfung und tatsächlicher Restore werden einzeln protokolliert. |
| Migration | Gleiche ABI und Architekturwechsel mit Fixtures, Pfad-/Symlinkgrenzen und sichere Behandlung von Lizenzstatus. Snapshot allein darf eine Migration mit Schreibzugriff nicht freigeben. |
| Recovery | In isolierter VM von zweitem Medium booten, Quellabbild schreibgeschützt prüfen, Wiederherstellung auf separatem virtuellen Medium und Boot des Ergebnisses. |
| Image, Boot und Upgrade | Reproduzierbarkeit, Quell-/Pfadbereinigung, Boot je Maschine, Offline-/RAM-Grenzen, xRDP nach Upgrade ohne lokale Anmeldung. |
| Desktop, Headless und Mobile | Sitzung ohne lokalen Login, echte Sperre/Mehrmonitor, Touch/Rotation, geringe Ressourcen und Energiezustände. Bordhardware wie Kamera, Mobilfunk und Suspend nur auf geeignetem realem Ziel bewerten. |
| Sicherheitsgrenzen | Kein Klartext im Bericht, legitime Deaktivierung und Reaktivierung nur mit Bestätigung, TPM-gebundene Schlüssel bleiben am Gerät. Testfälle verwenden synthetische Geheimnisse. |

Für jeden Lauf Umgebung, Version, Prüfmaterial und Ergebnis erfassen. Zustände
nach AGENTS.md verwenden. Ein Unit-Test ist kein Ersatz für einen VM- oder
Gerätenachweis.

### Verbindliche Vorprüfung vor Hardwaremigration

`python -B -m unittest tests.test_migration_preflight -v` prüft synthetische
Nachweise. Backup-Kette, Schlüssel, Signatur, tatsächlicher Restore, Zielstart,
Aktivierung und Quellerhalt bei einem ausgeführten Abbruch brauchen eigene
Integrationstests nach §62 der
[Backup- und Migrationsspezifikation](../requirements/BACKUP_MIGRATION_SPEC.md).
