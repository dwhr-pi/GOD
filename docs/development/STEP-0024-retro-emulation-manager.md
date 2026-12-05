# STEP-0024 – GOD Retro- & Emulator-Engine (Commodore, DOS, Amiga, Libretro)

1. **Zielsetzung** — Implementierung der GOD Retro- und Emulator-Engine (`compatibility/retro/retro_manager.py`) zur Verwaltung von Commodore C64, C128, VIC-20 (VICE: x64sc, x128, xvic), DOS (DOSBox-Staging / DOSBox-X), Amiga (FS-UAE) und Libretro/RetroArch Multi-System Emulations-Profilen. Durchsetzung des legalen BIOS/ROM-Schutzmodells (REQ-0131): Keine urheberrechtlich geschützten Assets im Repository, Bereitstellung von SHA-256-Integritätsprüfungen für vom Benutzer legal eingebrachte BIOS-Images sowie CRT- und Black & Gold Shader-Profilen.
2. **Ausgangszustand** — Der Windows & Gaming Manager (`compatibility/windows/wine_manager.py`) war fertiggestellt; eine vereinheitlichte Retro- und Emulator-Verwaltung für klassische Computer- und Konsolensysteme fehlte noch.
3. **Architektur** — `RetroManager`:
   - Unterstützte Plattformen:
     - Commodore: C64 (`vice-x64sc`), C128 (`vice-x128`), VIC-20 (`vice-xvic`), Amiga 500/1200 (`fs-uae`).
     - PC: MS-DOS / PC-DOS (`dosbox-staging`).
     - RetroArch / Libretro Cores: Arcade (MAME), NES, SNES, Sega Mega Drive, Game Boy / Color, Game Boy Advance, Sony PlayStation.
   - Legales BIOS-Modell (REQ-0131):
     - Keine urheberrechtlich geschützten ROMs/BIOS-Dateien im Repository.
     - SHA-256 Hash-Validierung (`verify_bios_file`) gegen bekannte Referenzdatenbank (Amiga Kickstart 1.3 / 3.1, PlayStation SCPH-5501/5502, GBA Boot-ROM).
     - Import-Funktion (`import_bios`): Übertragen benutzerbereitgestellter Dateien in `dist/retro/bios/`.
     - BIOS-Statusprüfung (`check_bios_status`): Blockiert Spielstarts, wenn erforderliche System-Firmware fehlt.
   - ROM-Scanner (`scan_rom_directory`): Erkennt unterstützte Dateiendungen (`.d64`, `.prg`, `.crt`, `.adf`, `.exe`, `.com`, `.sfc`, `.md`, `.nes`, `.iso`).
   - Shader-Profile: `black-gold-crt` (GOD Signature Bernstein/Gold-Phosphor auf Tiefschwarz), `crt-scanlines`, `sharp-bilinear`, `lcd-grid`.
   - Befehlsgenerator (`generate_launch_command`): Synthetisiert autarke Startbefehle für Emulatoren mit autoexec-, Disk-Mount- und SID-Konfigurationen (8580-Filter).
4. **Begründung** — Erfüllt Master-Prompt §24/§25, REQ-0130 und REQ-0131 zur authentischen, modularen Emulation von Homecomputern und Konsolen unter strikter Wahrung des Urheberrechts.
5. **Technologien** — Python-Standardbibliothek (`hashlib`, `pathlib`, `json`, `argparse`). Keine externen Drittanbieter-Bibliotheken erforderlich.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Retro Manager 0.1.0, getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `compatibility/retro/retro_manager.py`
   - `tests/test_retro_manager.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile compatibility/retro/retro_manager.py`.
12. **Inbetriebnahme** —
   `python compatibility/retro/retro_manager.py list-systems`
   `python compatibility/retro/retro_manager.py check-bios amiga`
   `python compatibility/retro/retro_manager.py verify-bios /path/to/kickstart.rom`
13. **Testanleitung** — `python -m unittest tests.test_retro_manager -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-ROMs, Konfigurations- und BIOS-Verzeichnissen.
15. **Testergebnisse** — 7/7 Retro-Manager-Tests PASS (Systemauflistung, BIOS-Integritätsprüfung und Import, ROM-Scanner, C64-VICE-Startbefehle, DOSBox-Autoexec-Generierung, Amiga-BIOS-Sperre per REQ-0131, Spielekatalog-Entfernung). Gesamtrepo: **142/142 Tests PASS**.
16. **Fehler** — Keine verbleibenden Fehler.
17. **Fehlerbehebung** — Bei der Amiga/PSX BIOS-Verifikation wurde die ODER-Logik für alternative BIOS-Versionen (z. B. Kickstart 1.3 ODER 3.1) präzisiert.
18. **Einschränkungen** — Die reale Audio-/Videoausgabe erfordert auf dem Zielsystem die jeweiligen Emulator-Binaries (`x64sc`, `dosbox-staging`, `fs-uae`, `retroarch`); die Konfigurations-, Validierungs- und Startbefehlslogik arbeitet autark.
19. **Sicherheit** — Keine unautorisierten oder proprietären BIOS- und ROM-Dateien im Repository; alle Benutzereingaben werden isoliert in `dist/retro/` strukturiert.
20. **Rollback** — Entfernen von `compatibility/retro/retro_manager.py`.
21. **Nächster Schritt** — Phase 9: Android-Kompatibilität (`compatibility/android/waydroid_manager.py`).
