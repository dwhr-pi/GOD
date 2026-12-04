# STEP-0008 – Eigenständiges Mini-GOD-Modul firmware-detect

1. **Zielsetzung** — Firmware-Typ (UEFI vs. Legacy BIOS), Secure-Boot-Status (enabled, disabled, unsupported), Bitbreite (fw_platform_size) und BIOS-DMI-Metadaten (Vendor, Version, Release Date) erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Sechs Module (`gpu-detect`, `cpu-detect`, `memory-detect`, `storage-detect`, `os-detect`, `network-detect`) waren bereit; `firmware-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/sys/firmware/efi`, `/sys/firmware/efi/efivars` bzw. `vars` und `/sys/class/dmi/id`. Fallback auf Windows-APIs (`GetFirmwareType` und Registry `Control\SecureBoot\State` sowie `System\BIOS`). CLI-Parameter (`--sysfs-efi`, `--sysfs-dmi`, `--efivars`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Unverzichtbar für die Auswahl und Konfiguration des GOD Boot Managers (GRUB vs. systemd-boot vs. EFI-Stub) sowie zur Vorbereitung von Secure-Boot-Signaturen.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs/efivars, Windows Registry/API, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/firmware-detect/firmware_detect.py`, Tests unter `tests/test_firmware_detect.py`, Archiv unter `mini-god/offline-repo/firmware-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/firmware-detect/firmware_detect.py`. Das Quellarchiv enthält `firmware-detect/firmware_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/firmware-detect/firmware_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_firmware_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für UEFI SecureBoot (enabled & disabled) sowie Legacy BIOS und Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS. Resolver erkennt `firmware-detect.tar.gz`, `network-detect.tar.gz`, `os-detect.tar.gz`, `storage-detect.tar.gz`, `memory-detect.tar.gz`, `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, nur `tpm-detect` fehlt noch).
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — CSM (Compatibility Support Module) Erkennung erfordert tiefere Firmware-Tabelleninspektion (SMBIOS/ACPI), wird in Phase 3/4 vertieft. Ein Archiv (`tpm-detect`) steht noch aus.
19. **Sicherheit** — Ausschliesslich lesender Zugriff, keine Manipulation von EFI-Variablen oder NVRAM.
20. **Rollback** — Entfernen von `mini-god/source/firmware-detect/` und `mini-god/offline-repo/firmware-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des finalen achten Moduls (`tpm-detect`).
