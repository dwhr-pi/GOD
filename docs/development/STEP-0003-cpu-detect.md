# STEP-0003 – Eigenständiges Mini-GOD-Modul cpu-detect

1. **Zielsetzung** — Prozessorarchitektur, Modell, physische/logische Kerne, Features (AVX, Virtualisierung wie VMX/SVM) erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Das Modul `gpu-detect` war implementiert; `cpu-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/proc/cpuinfo` und `/sys/devices/system/cpu` (Topology & NUMA) mit Fallback auf `platform` und Parametern (`--cpuinfo`, `--sysfs-cpu`, `--sysfs-node`) für isolierte Tests.
4. **Begründung** — Erlaubt CPU- und Virtualisierungsdiagnose ohne externe Binärabhängigkeiten.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs/procfs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect` bzw. `feature/cpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/cpu-detect/cpu_detect.py`, Tests unter `tests/test_cpu_detect.py`, Archiv unter `mini-god/offline-repo/cpu-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/cpu-detect/cpu_detect.py`. Das Quellarchiv enthält `cpu-detect/cpu_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/cpu-detect/cpu_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_cpu_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für Intel, AMD und ARM64 sowie Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS (Intel VMX, AMD SVM, ARM64, Missing, Topology/NUMA). Resolver erkennt `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, verbleibende 6 Module fehlen).
16. **Fehler** — Standardpfad `/proc/cpuinfo` unter Windows nicht vorhanden.
17. **Fehlerbehebung** — Automatische Erkennung expliziter Argumente eingeführt, sodass Fixture-Tests und Host-Ausführung fehlerfrei funktionieren.
18. **Einschränkungen** — Reale Linux-Topologie (NUMA/Sockets) auf Nicht-Linux-Systemen über Fixtures nachgebildet. Sechs Archive (RAM, Storage, OS, Network, Firmware, TPM) stehen noch aus.
19. **Sicherheit** — Ausschliesslich lesender Zugriff, keine Systemmodifikationen.
20. **Rollback** — Entfernen von `mini-god/source/cpu-detect/` und `mini-god/offline-repo/cpu-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des nächsten Moduls (`memory-detect` bzw. `storage-detect`).
