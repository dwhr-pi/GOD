# STEP-0004 – Eigenständiges Mini-GOD-Modul memory-detect

1. **Zielsetzung** — Arbeitsspeicher (Total, Free, Available), Swap-Speicher, Speichertyp und NUMA-Knoten erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Die Module `gpu-detect` und `cpu-detect` waren vorhanden; `memory-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/proc/meminfo`, sysfs-NUMA (`/sys/devices/system/node/*/meminfo`) und DMI mit Fallback auf Host-APIs (`GlobalMemoryStatusEx` auf Windows, `sysconf` auf POSIX). CLI-Parameter (`--meminfo`, `--sysfs-node`, `--sysfs-dmi`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Erlaubt präzise RAM- und Swap-Diagnose ohne externe Binärabhängigkeiten.
5. **Technologien** — Python-Standardbibliothek, Linux procfs/sysfs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/memory-detect/memory_detect.py`, Tests unter `tests/test_memory_detect.py`, Archiv unter `mini-god/offline-repo/memory-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/memory-detect/memory_detect.py`. Das Quellarchiv enthält `memory-detect/memory_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/memory-detect/memory_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_memory_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für Standard-Desktop, Low-Resource SBC und NUMA-Server sowie Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS. Resolver erkennt `memory-detect.tar.gz`, `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, verbleibende 5 Module fehlen).
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Speichertyp-Erkennung (z.B. DDR4/DDR5) erfordert unter Linux DMI-/EDAC-Leserechte; auf Nicht-Linux-Systemen meldet das Modul `unknown`. Fünf Archive stehen noch aus.
19. **Sicherheit** — Ausschliesslich lesender Zugriff, keine Systemmodifikationen.
20. **Rollback** — Entfernen von `mini-god/source/memory-detect/` und `mini-god/offline-repo/memory-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des nächsten Moduls (`storage-detect`).
