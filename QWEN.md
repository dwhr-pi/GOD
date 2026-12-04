# QWEN.md – GOD-Kontext und Regeln für Qwen Code

Diese Datei gibt Qwen Code den verbindlichen Kontext für die Arbeit an
GOD – General Operation Device. Zusammen mit `AGENTS.md` verwenden.

## Projekt in einem Satz

GOD ist ein modulares, POSIX-orientiertes, hardwareadaptives, KI-gestütztes
Betriebssystem mit einheitlicher Architektur, zentralem Modulmanagement,
grafischem Bootmanager, Recovery, AppStore, Desktop, LiveDesktop, Character Engine,
Screensaver, JARVIS und Kompatibilitätsschichten.

## Verbindliche Arbeitsweise

1. **Ehrlichkeit zuerst.** Keine erfundenen Tests/Funktionen/Hardwareunterstützung.
   Status immer kennzeichnen (implementiert / kompiliert / getestet / VM / Hardware / produktionsreif).
2. **Herkunft kennzeichnen** (`SOURCE BUILD`, `DISTRIBUTION PACKAGE`, …).
3. **Workflow einhalten:** ANALYZE → PLAN → IMPLEMENT → BUILD → TEST → FIX → RETEST →
   DOCUMENT → COMMIT → REPORT → CHECKPOINT.
4. **Host schützen:** keine destruktiven Aktionen, keine Systeminstallationen ohne Freigabe.
5. **Offline First / Privacy / Security by Design** bei jeder Entscheidung mitdenken.
6. **Barrierefreiheit** (Accessibility by Design) mitberücksichtigen.
7. **Dokumentieren** (STEP-xxxx, ADR, Checkpoint) und `GOD_PROGRESS.md` /
   `GOD_STATE.yaml` aktuell halten.

## Umgebung (Phase 0 erfasst)

- Host: Windows 10 (Entwicklung), Zielplattform: DietPi/Debian, Referenz: Ubuntu LTS.
- Verfügbar: Python 3.10, Git 2.39. Build-/Testumgebungen für Linux in VM/QEMU vorbehalten.
- Keine nicht vorhandenen Tools behaupten; Blocker dokumentieren.

## Herkunft der Anforderungen

Der vollständige Master-Development-Prompt ist die normative Quelle. Er wird
konsolidiert in `docs/requirements/GOD_MASTER_REQUIREMENTS.md` und
`docs/requirements/GOD_MASTER_PROMPT.md` (vom GOD Prompt Compiler & Auditor).

## Phase-0-Ergebnis

Siehe `docs/development/STEP-0001-god-initialization.md` und
`docs/checkpoints/CHECKPOINT-0001.md`. Nächster Schritt: Phase 1 – Bootstrap,
nach Freigabe oder `GOD CONTINUE`.