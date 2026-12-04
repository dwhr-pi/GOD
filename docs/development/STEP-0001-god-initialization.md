# STEP-0001 – GOD Projektinitialisierung & Hardware-Detection-Prototyp

Dokumentation gemäß Master-Prompt §44 (21 Pflichtangaben).

1. **Zielsetzung**
   Phase 0 durchführen: Projekt initialisieren, Architektur & Anforderungen
   dokumentieren, Matrizen erstellen, einen minimalen Hardware-Detection-Prototyp
   entwickeln und testen, ersten Checkpoint setzen.

2. **Ausgangszustand**
   Leeres Git-Repository (Branch `master`, Commit `a9dbcbc`, nur `.gitattributes`).
   Host: Windows 10, Python 3.10.11, Git 2.39.1.

3. **Architektur**
   Vier Systembereiche (Bootstrap/Configurator, Mini-GOD, Installer/Boot,
   Runtime) gemäß `docs/architecture/GOD_ARCHITECTURE.md`. Distributionsunabhängiger
   GOD Core mit Adaptern.

4. **Begründung**
   Frühzeitige Struktur, Anforderungen und Matrizen schaffen die Grundlage für
   reproduzierbare, nachvollziehbare Entwicklung durch mehrere Agenten.

5. **Verwendete Technologien**
   Python 3 (Standardbibliothek), Git, Markdown, YAML (eigenes Format).

6. **Verwendete Quellcode-Repositories**
   Nur referenziert (nicht geklont): DietPi, Debian, Ubuntu, GRUB, systemd,
   rEFInd, EDK II, Ollama, Open WebUI, whisper.cpp, Wine/Proton, Waydroid,
   Darling, QEMU, GDB, OpenOCD u. a. (siehe Technologie-/Lizenzmatrix).

7. **Versionsinformationen**
   Python 3.10.11, Git 2.39.1, GOD-Manifest `manifest_version: 0`.

8. **Lizenzen**
   Entscheidung ausstehend (ADR-0001, vorgeschlagen GPL-3.0). Upstream-Lizenzen
   in `docs/licenses/TECHNOLOGY_LICENSE_MATRIX.md`.

9. **Geänderte Dateien**
   Repository-Struktur, `README.md`, `LICENSE`, `AGENTS.md`, `QWEN.md`,
   `.gitignore`, `GOD_PROGRESS.md`, `GOD_STATE.yaml`, `build-manifest.yaml`,
   `hardware-profile.yaml`, `docs/**`, `hardware/hardware_detection.py`,
   `hardware/__init__.py`, `tests/test_hardware_detection.py`, `tests/__init__.py`.

10. **Abhängigkeiten**
    Prototyp: keine (nur Python-Standardbibliothek).

11. **Build-Anleitung**
    Kein Build in Phase 0 (NOT APPLICABLE).

12. **Installationsanleitung**
    Prototyp direkt ausführbar: `python hardware/hardware_detection.py`.

13. **Testanleitung**
    `python -m unittest tests.test_hardware_detection -v`
    oder `python -m pytest tests/`.

14. **Getestete Hardware**
    Host: Windows 10, AMD64 (AMD64 Family 21), 16 GiB RAM, Datenträger C:/E:/W:.

15. **Testergebnisse**
    7/7 Unit-Tests PASS. `hardware-profile.yaml` erfolgreich erzeugt und gültig.

16. **Fehler**
    Keine.

17. **Fehlerbehebung**
    Nicht erforderlich.

18. **Bekannte Einschränkungen**
    GPU-, Firmware-/EFI-, TPM- und Internet-Erkennung in Phase 0 nicht verfügbar.
    Linux-/POSIX-Tests ohne Linux-Host nicht durchführbar. Keine realen Hardwaretests.

19. **Sicherheitsaspekte**
    Prototyp nicht destruktiv, keine Adminrechte, keine Systemänderungen, keine
    Geheimnisse im Git (`.gitignore`). Siehe Sicherheits-/Risikomatrix.

20. **Rollback**
    `git reset --hard a9dbcbc` (nur falls der gesamte Checkpoint verworfen werden soll;
    im Zweifel separaten Branch verwenden).

21. **Nächster Entwicklungsschritt**
    Phase 1 – Bootstrap: Hardware Detection Engine ausbauen (CPU/GPU/RAM/Datenträger/
    Firmware/Netzwerk), Hardware Profiles, Configurator, Build-Manifest-Generator.
    Beginnt nach Freigabe oder `GOD CONTINUE`.