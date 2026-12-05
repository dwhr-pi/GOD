# STEP-0011 – GOD Storage & Partitioning Engine & Boot Manager Abstraction

1. **Zielsetzung** — Bereitstellung der Kernkomponenten für Phase 3 (Installation): Die sichere Storage- und Partitionierungs-Engine (`installer/storage_engine.py`) mit Host-Schutz sowie die Boot-Manager-Abstraktionsschicht (`bootmanager/boot_manager.py`) mit Multiboot-Erkennung und obligatorischem EFI-Backup vor Änderungen.
2. **Ausgangszustand** — Phase 2 (Mini-GOD Build Environment) war abgeschlossen. Es existierten noch keine Module zur deterministischen Partitionierung oder zur Erstellung von Bootloader-Konfigurationen.
3. **Architektur** —
   - `installer/storage_engine.py`: Berechnet deterministische Layouts für UEFI/GPT (ESP 512M, Swap, Recovery 4G, Root Rest) und BIOS/MBR. Blockiert strikt primäre Host-Laufwerke (Windows C:\ bzw. aktives Linux-Root). Erzeugt parted-Befehlsfolgen.
   - `bootmanager/boot_manager.py`: Erkennt vorhandene Bootloader (Windows Boot Manager, Debian/Ubuntu GRUB), erstellt komprimierte Backups des bestehenden `EFI/`-Verzeichnisses und generiert GRUB 2 (`grub.cfg`) sowie systemd-boot Konfigurationen mit Einträgen für Normalstart, Recovery und Safe Mode.
4. **Begründung** — Erfüllt REQ-0050, REQ-0051 (Bootmanager & Multiboot), REQ-0054 (EFI nie ungefragt überschreiben, Pflicht-Backup vor Änderungen) und die Sicherheitsgrundsätze (Host schützen).
5. **Technologien** — Python-Standardbibliothek, parted-Befehlsgenerierung, GRUB 2 Syntax, systemd-boot Syntax, tarfile.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Storage Engine 0.1.0, Boot Manager 0.1.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — `installer/storage_engine.py`, `bootmanager/boot_manager.py`, `tests/test_storage_engine.py`, `tests/test_boot_manager.py`.
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile installer/storage_engine.py bootmanager/boot_manager.py`.
12. **Inbetriebnahme** —
   - `python installer/storage_engine.py --disk-size-gib 16 --firmware uefi --dry-run`
   - `python bootmanager/boot_manager.py --timeout 5`
13. **Testanleitung** — `python -m unittest tests.test_storage_engine tests.test_boot_manager -v`.
14. **Testumgebung** — Windows 10 Host mit Mock-ESP-Dateisystemen und synthetischen Partitionierungsanfragen.
15. **Testergebnisse** — 11/11 Phase-3-Tests PASS (6 Storage Engine, 5 Boot Manager). Gesamtrepo: **61/61 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Echte Partitionierung auf Festplatten erfordert parted/sgdisk unter Linux; auf Nicht-Linux-Systemen läuft die Engine im Simulations-/Trockenlauf-Modus.
19. **Sicherheit** — `verify_target_safety()` verweigert Host-Laufwerke (`C:\`, `/`). Vor jeder EFI-Modifikation wird ein gepacktes Tarball-Backup in `dist/efi-backup/` angelegt.
20. **Rollback** — Entfernen von `installer/storage_engine.py` und `bootmanager/boot_manager.py`.
21. **Nächster Schritt** — Phase 3: First-Boot Validation und Installationsprozess-Orchestrator.
