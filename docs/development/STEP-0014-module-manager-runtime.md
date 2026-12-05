# STEP-0014 – GOD Modul-Manager-Laufzeit (.godmodule & State Machine)

1. **Zielsetzung** — Bereitstellung der zentralen GOD Modul-Manager-Laufzeit (`modules/module_manager.py`) zur Verwaltung des `.godmodule`-Paketformats, Abhängigkeitsauflösung via topologischer Sortierung, Zyklenerkennung, Zustandsverwaltung (`AVAILABLE`, `INSTALLABLE`, `INSTALLED`, `ENABLED`, `DISABLED`, `BROKEN`) und rückstandsfreier Deinstallation.
2. **Ausgangszustand** — Das Paketformat war in `.godmodule/spec.md` spezifiziert; eine ausführende Laufzeit zur Prüfung von Abhängigkeiten, Zustandswechseln und Deinstallationen existierte noch nicht.
3. **Architektur** — `ModuleManager` verwaltet die zentrale Registry (`registry.json`) und den Installationspfad:
   - Validiert alle 14 Pflichtfelder gemäß Spezifikation.
   - Berechnet die deterministische Installationsreihenfolge (Topological Sort).
   - Erkennt zirkuläre Abhängigkeiten (`DependencyError`).
   - Verwaltet Zustandsübergänge: `AVAILABLE` -> `INSTALLED` -> `ENABLED` <-> `DISABLED` -> `AVAILABLE`.
   - Schützt vor der Deaktivierung von Modulen, wenn andere aktive Module davon abhängen.
   - Ermöglicht rückstandsfreie Deinstallation (`shutil.rmtree` des Modulverzeichnisses).
4. **Begründung** — Erfüllt Master-Prompt §15 (GOD Modul- und Paketsystem) und §7 (Zentrales Modulmanagement statt unkoordinierter Einzelpakete).
5. **Technologien** — Python-Standardbibliothek, Topological Sort Graph-Algorithmus, JSON, tarfile.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Module Manager 0.1.0, Spezifikationsversion 1.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — `modules/module_manager.py`, `tests/test_module_manager.py`.
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile modules/module_manager.py`.
12. **Inbetriebnahme** —
   `python modules/module_manager.py list`
13. **Testanleitung** — `python -m unittest tests.test_module_manager -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Modul-Registries und Mock-Paketen.
15. **Testergebnisse** — 5/5 Module-Manager-Tests PASS (Validierung, Abhängigkeitskette, Zyklen-Erkennung, Lifecycle-Zustände, Kaskadenschutz). Gesamtrepo: **74/74 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Sandbox-Isolation (z.B. Bubblewrap/cgroups) für Modulausführungen wird in Phase 5/7 (AppStore & Security Framework) angebunden.
19. **Sicherheit** — Verhindert Zyklen und ungültige Zustände; Deinstallation hinterlässt keine verwaisten Dateien.
20. **Rollback** — Entfernen von `modules/module_manager.py` und Löschen des Staging-Verzeichnisses `dist/god-modules/`.
21. **Nächster Schritt** — Phase 5: POSIX-Schnittstellen und AppStore-Paketquellen-Adapter.
