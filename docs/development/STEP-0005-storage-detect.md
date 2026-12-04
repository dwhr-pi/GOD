# STEP-0005 – Eigenständiges Mini-GOD-Modul storage-detect

1. **Zielsetzung** — Datenträger (HDD, SSD, NVMe, eMMC/SD, USB), Partitionen, Dateisysteme und Mountpunkte erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Die Module `gpu-detect`, `cpu-detect` und `memory-detect` waren vorhanden; `storage-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/sys/class/block` bzw. `/sys/block` und `/proc/mounts` mit Filterung virtueller Dateisysteme. Fallback auf Host-Laufwerke unter Windows/POSIX. CLI-Parameter (`--sysfs-block`, `--mounts`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Erlaubt Datenträger- und Partitionserkennung ohne externe Tools wie `lsblk` oder `fdisk`.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs/procfs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/storage-detect/storage_detect.py`, Tests unter `tests/test_storage_detect.py`, Archiv unter `mini-god/offline-repo/storage-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/storage-detect/storage_detect.py`. Das Quellarchiv enthält `storage-detect/storage_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/storage-detect/storage_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_storage_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für SATA SSD/HDD, NVMe, eMMC/SD und proc_mounts sowie Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, sechs Unit-Tests PASS. Resolver erkennt `storage-detect.tar.gz`, `memory-detect.tar.gz`, `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, verbleibende 4 Module fehlen).
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — SMART-Telemetriedaten erfordern Root-Rechte und kernelnahe ioctl-Schnittstellen; diese werden separat in Phase 3/10 angebunden. Vier Archive stehen noch aus.
19. **Sicherheit** — Ausschliesslich lesender Zugriff, keine destruktiven Partitionierungsaktionen.
20. **Rollback** — Entfernen von `mini-god/source/storage-detect/` und `mini-god/offline-repo/storage-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des nächsten Moduls (`os-detect`).
