# STEP-0023 – GOD Windows & Gaming Kompatibilitäts-Manager (Wine/Proton/DXVK)

1. **Zielsetzung** — Bereitstellung des Windows- und Gaming-Kompatibilitäts-Managers (`compatibility/windows/wine_manager.py`) zur Verwaltung isolierter Wine/Proton-Präfixe, Windows 7 / Windows XP Kompatibilitätsmodi, DirectX-nach-Vulkan Übersetzung (DXVK / VKD3D) und Gaming-Leistungssteigerung (GameMode, MangoHud-Overlay).
2. **Ausgangszustand** — Das KI- und Avatar-System war abgeschlossen; eine koordinierte Präfix- und Kompatibilitätsverwaltung für Windows-Anwendungen und PC-Spiele fehlte noch.
3. **Architektur** — `WineCompatibilityManager`:
   - Verwaltet isolierte Präfixe (`win7`, `winxp`, `win10`, `win64`, `win32`) unter `dist/wineprefixes/`.
   - Konfiguriert DirectX-Übersetzungsschichten: DXVK (D3D9/10/11) und VKD3D-Proton (D3D12).
   - Gaming-Leistungsfunktionen: Feral GameMode (`gamemoderun`) und MangoHud Telemetrie-Overlay.
   - Programm-Registrierung: Verwaltet Windows-Binaries (`.exe`) mit Startparametern.
   - Befehls-Generator (`generate_launch_command`): Erzeugt deterministische Startbefehle mit allen erforderlichen Umgebungsvariablen (`WINEPREFIX`, `WINEARCH`, `DXVK_ASYNC`, `WINEDEBUG`).
   - Saubere Löschung (`delete_prefix`): Entfernt Präfix-Dateien rückstandsfrei.
4. **Begründung** — Erfüllt Master-Prompt §24 (Windows-Kompatibilität & Gaming) und den Entwicklungsauftrag zur Bereitstellung einer verlässlichen Windows 7 / XP Anwendungskompatibilität auf quelloffener Linux-Basis.
5. **Technologien** — Python-Standardbibliothek, JSON, Wine/Proton-Protokolle, DXVK/VKD3D-Umgebungsvariablen.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Wine Manager 0.1.0, Standard-Präfix: Windows 7 64-Bit. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `compatibility/windows/wine_manager.py`
   - `tests/test_wine_manager.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile compatibility/windows/wine_manager.py`.
12. **Inbetriebnahme** —
   `python compatibility/windows/wine_manager.py list`
   `python compatibility/windows/wine_manager.py create my_game --win-ver win7 --arch win64`
13. **Testanleitung** — `python -m unittest tests.test_wine_manager -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Präfix-Verzeichnissen und isolierten Konfigurationsdateien.
15. **Testergebnisse** — 7/7 Wine-Manager-Tests PASS (Default-Präfix, XP-Custom-Präfix, Duplikaterkennung, DXVK/GameMode-Konfiguration, App-Registrierung, Befehlsgenerator, Löschung). Gesamtrepo: **135/135 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Die reale Ausführung von Windows-Binärdateien erfordert ein installiertes `wine` oder `proton` Binary auf dem Host-/Zielsystem; die Präfix-, Grafik- und Startbefehlslogik arbeitet autark.
19. **Sicherheit** — Keine unautorisierten oder proprietären Windows-DLLs im Repository; getrennte Präfixe schützen das restliche Betriebssystem vor Dateimanipulationen durch Windows-Programme.
20. **Rollback** — Entfernen von `compatibility/windows/wine_manager.py`.
21. **Nächster Schritt** — Phase 9: Android- (Waydroid) und Retro-Emulations-Adapter (DOSBox, Commodore/VICE, RetroArch).
