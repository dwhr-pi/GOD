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