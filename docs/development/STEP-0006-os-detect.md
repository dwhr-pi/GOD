# STEP-0006 – Eigenständiges Mini-GOD-Modul os-detect

1. **Zielsetzung** — Basisbetriebssystem (DietPi, Debian Stable, Ubuntu LTS), Distribution, Codename, Kernelversion, Architektur, Init-System und Kompatibilitätsprofil erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Vier Module (`gpu-detect`, `cpu-detect`, `memory-detect`, `storage-detect`) waren bereit; `os-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/etc/os-release`, `/proc/version`, `/boot/dietpi/.version` und `/run/systemd/system`. Fallback auf Windows/Darwin/POSIX Host-Plattformen. CLI-Parameter (`--os-release`, `--proc-version`, `--dietpi-version`, `--run-systemd`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Erlaubt distributionsunabhängige Erkennung und die gezielte Zuweisung von DietPi-, Debian- oder Ubuntu-Adaptern ohne Vermischung von Paketquellen.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs/procfs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/os-detect/os_detect.py`, Tests unter `tests/test_os_detect.py`, Archiv unter `mini-god/offline-repo/os-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/os-detect/os_detect.py`. Das Quellarchiv enthält `os-detect/os_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/os-detect/os_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_os_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für DietPi (Debian 12), Debian Stable 12 und Ubuntu 22.04 LTS sowie Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS. Resolver erkennt `os-detect.tar.gz`, `storage-detect.tar.gz`, `memory-detect.tar.gz`, `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, verbleibende 3 Module fehlen).
16. **Fehler** — Ubuntu's `ID_LIKE=debian` überschrieb fälschlicherweise das Profil `ubuntu`.
17. **Fehlerbehebung** — Reihenfolge der Profilprüfung priorisiert spezifische Distributionen (`dietpi`, `ubuntu`) vor dem generischen `debian`.
18. **Einschränkungen** — Weitere Linux-Distributionen (Arch, Fedora, Alpine) werden als `generic_linux` klassifiziert. Drei Archive (Network, Firmware, TPM) stehen noch aus.
19. **Sicherheit** — Ausschliesslich lesender Zugriff auf Release- und Version-Dateien.
20. **Rollback** — Entfernen von `mini-god/source/os-detect/` und `mini-god/offline-repo/os-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des nächsten Moduls (`network-detect`).
