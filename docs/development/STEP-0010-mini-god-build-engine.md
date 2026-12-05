# STEP-0010 – Mini-GOD Build Engine, Runtime-Bundle & SBOM

1. **Zielsetzung** — Bereitstellung der Mini-GOD Build Engine: Verifikation aller acht Offline-Quellarchive mittels kryptografischer SHA-256-Hashes, Erzeugung einer standardisierten Software Bill of Materials (SPDX 2.3 JSON), Erstellung des autarken Mini-GOD Runtime-Bundles (`dist/mini-god-runtime.tar.gz`) und eines VM-Test-Starters.
2. **Ausgangszustand** — Alle acht Quellarchive lagen im `offline-repo/` vor; eine koordinierte Build Engine zur automatisierten Verifikation, Bündelung und Erzeugung installierbarer Runtime-Images fehlte noch.
3. **Architektur** — `mini-god/build_engine.py` fungiert als zentrale Build-Stufe:
   - Prüft alle Archive strikt gegen `sha256sums.txt`.
   - Generiert maschinenlesbare SPDX 2.3 SBOM (`dist/mini-god-sbom.json`).
   - Bündelt entpackte Module mit einem zentralen Orchestrator (`mini_god_runner.py`), der alle Detektoren in einer Pipeline ausführt.
   - Erstellt VM-Starter-Skripte (`dist/launch_qemu_test.sh`) für isolierte Tests in QEMU oder VirtualBox.
4. **Begründung** — Erfüllt REQ-0006 (Reproducible Builds, SBOM, verifizierte Quellen) und REQ-0042 (Build-Manifest-Integrität) ohne externe Compiler- oder Root-Rechte.
5. **Technologien** — Python-Standardbibliothek, SHA-256, tar/gzip, JSON, SPDX 2.3, QEMU/VirtualBox-Schnittstellen.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Build Engine 0.1.0, Runtime-Bundle 0.1.0, SPDX 2.3. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — `mini-god/build_engine.py`, `mini-god/offline-repo/sha256sums.txt`, `tests/test_build_engine.py`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete für den Kern-Build.
11. **Build** — `python mini-god/build_engine.py`. Exitcode 0 bei erfolgreicher Verifikation und Paketierung.
12. **Inbetriebnahme** — Ausführen des entpackten Runners via `python dist/mini-god-runtime/mini_god_runner.py`.
13. **Testanleitung** — `python -m unittest tests.test_build_engine -v` bzw. `python -m unittest discover -v tests`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Offline-Verzeichnissen und Live-Erzeugung aller Dist-Artefakte.
15. **Testergebnisse** — 3/3 Build-Engine-Tests PASS (Verifikation, Korruptionserkennung, SBOM & Bundle). Gesamtes Testset: **50/50 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Vollständige ISO-Abbilderzeugung (`grub-mkrescue` / `xorriso`) erfordert Linux-Tools und wird in Phase 3/12 finalisiert.
19. **Sicherheit** — Strikt deterministische Integritätsprüfung gegen kryptografische Hashes; manipulierte Archive werden mit Fehler abgewiesen.
20. **Rollback** — Löschen von `dist/` und `mini-god/build_engine.py`.
21. **Nächster Schritt** — Phase 3: GOD Installer & Boot Manager (Vorbereitung Partitionierungs-Engine und Bootmenü).
