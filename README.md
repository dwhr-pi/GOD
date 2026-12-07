# GOD – General Operation Device

**GOD** ist ein modulares, POSIX-orientiertes, hardwareadaptives und KI-gestütztes
Betriebssystem. Es ist kein bloßes Linux-Derivat mit vorinstallierten Programmen,
sondern eine zusammenhängende, erweiterbare Systemarchitektur mit gemeinsamen
Schnittstellen, zentralem Modulmanagement, einheitlicher Benutzeroberfläche und
integrierter KI.

> **Projektstatus:** Phase 0 – Projektinitialisierung (siehe `GOD_PROGRESS.md`).
> **Sprache:** Deutsch und Englisch.

---

## Grundsätze

- Open Source First · POSIX-konform (IEEE Std 1003.1-2024) · Offline First
- Privacy by Design · Security by Design · Modular · Hardware Adaptive · AI Native
- Reproducible Builds · Accessibility by Design · Recovery by Design
- Test Driven Development · Documentation Driven Development

Jede Komponente wird nach ihrer Herkunft gekennzeichnet:

`SOURCE BUILD` · `DISTRIBUTION PACKAGE` · `PREBUILT OPEN SOURCE BINARY` ·
`PROPRIETARY COMPONENT` · `EXPERIMENTAL COMPONENT` · `EXTERNAL SERVICE`

---

## Systembereiche

| Bereich | Beschreibung |
|---|---|
| **GOD Bootstrap & Configurator** | Hardwareerkennung, Konfiguration, Build-Manifest |
| **Mini-GOD Build Environment** | Quellenverwaltung, Build, Offline-Repository |
| **GOD Installer & Boot Manager** | Installation, Partitionierung, Boot, Recovery |
| **GOD Runtime Operating System** | Core, Desktop, AppStore, KI, JARVIS, Kompatibilität |

---

## Dokumentation

- Architektur: `docs/architecture/GOD_ARCHITECTURE.md`
- Anforderungen: `docs/requirements/GOD_MASTER_REQUIREMENTS.md`
- Roadmap: `docs/development/ROADMAP.md`
- Testplan: `docs/testing/TEST_PLAN.md`
- Sicherheits-/Risikomatrix: `docs/security/SECURITY_RISK_MATRIX.md`
- Technologie-/Lizenzmatrix: `docs/licenses/TECHNOLOGY_LICENSE_MATRIX.md`
- Fortschritt: `GOD_PROGRESS.md` · Zustand: `GOD_STATE.yaml`

---

## Entwicklung fortsetzen

Sende im Chat den Befehl **`GOD CONTINUE`**, um die Entwicklung am letzten
gesicherten Checkpoint fortzusetzen (siehe `AGENTS.md` / `QWEN.md`).

## Lizenz

Die Lizenzentscheidung wird in `docs/decisions/ADR-0001-license.md` vorbereitet.
Siehe `LICENSE`.
## Universelle Erweiterung

Die [Systemarchitektur](docs/architecture/UNIVERSAL_SYSTEM.md) beschreibt
Minimal Core, Funktionsprofile, Hardwaremigration, Backup, Lizenzinventar,
Recovery und Live-Images. Die [Hardwarematrix](docs/testing/UNIVERSAL_HARDWARE_MATRIX.md)
zeigt die Zielklassen und den Belegstatus. Die Reihenfolge der Umsetzung steht
in der [Roadmap](docs/development/ROADMAP.md).
