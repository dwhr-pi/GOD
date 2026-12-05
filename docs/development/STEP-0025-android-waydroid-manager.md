# STEP-0025 – GOD Android-Kompatibilitätsschicht (Waydroid-Manager)

1. **Zielsetzung** — Bereitstellung der Android-Kompatibilitätsschicht (`compatibility/android/waydroid_manager.py`) zur Verwaltung von Waydroid-LXC-Containern unter Wayland, einschließlich Session-Lifecycle, Multi-Window-Desktop-Integration, ARM-Translations-Layern (libndk für x86_64 und libhoudini), APK-Metadateninspektion und Freedesktop `.desktop`-Startergenerierung für den GOD Signature Desktop.
2. **Ausgangszustand** — Windows- (Wine/Proton) und Retro-Gaming-Architektur (VICE, DOSBox, Libretro) waren implementiert; eine Container- und App-Verwaltung für Android-Anwendungen fehlte noch.
3. **Architektur** — `WaydroidManager`:
   - Session & Container Lifecycle:
     - `get_status()`: Liefert Zustand (`INITIALIZED`, `RUNNING`, `STOPPED`), Bildtyp, Architektur, Translation-Layer und App-Anzahl.
     - `configure_container()`: Konfiguriert Parameter (`image_type`: vanilla, gapps, microg; `translation_layer`: libndk, libhoudini, native; `display_mode`: multi-window, full-ui).
     - `generate_init_command()`: Erzeugt deterministische Initialisierungsbefehle (`waydroid init -s VANILLA/GAPPS`).
     - `generate_session_command()`: Erzeugt Session-Befehle (`waydroid session start/stop/restart`) mit Wayland-Umgebung (`WAYLAND_DISPLAY=wayland-0`, `WAYDROID_MULTI_WINDOW=1`).
   - ARM Translation Layer:
     - Automatische Architekturerkennung: auf AMD/Intel x86_64 wird standardmäßig `libndk` (oder `libhoudini`) konfiguriert; auf ARM64 (`aarch64`) native Ausführung.
   - APK-Inspektion & App-Lifecycle:
     - `inspect_apk()`: Untersucht ZIP-Archivstrukturen auf `AndroidManifest.xml` und native Bibliotheken (`lib/arm64-v8a`, `lib/x86_64`).
     - `register_installed_app()`: Registriert Apps mit Kategorien und Rechten im lokalen Katalog (`dist/compatibility/android_config.json`).
     - `generate_install_command()`: `waydroid app install <path>`.
     - `generate_launch_command()`: `waydroid app launch <package>`.
     - `generate_uninstall_command()`: `waydroid app remove <package>` mit Bereinigung aus dem Katalog.
   - Freedesktop-Integration:
     - `export_desktop_shortcut()`: Erzeugt `.desktop`-Dateien für das GOD Desktop Anwendungsmenü und Dock.
4. **Begründung** — Erfüllt Master-Prompt §24 (Android-Kompatibilität via Waydroid) und REQ-0130 zur nahtlosen Ausführung moderner Android-Apps neben nativen Linux- und Windows-Anwendungen.
5. **Technologien** — Python-Standardbibliothek (`zipfile`, `pathlib`, `json`, `platform`, `argparse`).
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Waydroid Manager 0.1.0, getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `compatibility/android/waydroid_manager.py`
   - `tests/test_waydroid_manager.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile compatibility/android/waydroid_manager.py`.
12. **Inbetriebnahme** —
   `python compatibility/android/waydroid_manager.py status`
   `python compatibility/android/waydroid_manager.py list-apps`
   `python compatibility/android/waydroid_manager.py configure --image vanilla --translation libndk`
13. **Testanleitung** — `python -m unittest tests.test_waydroid_manager -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-APKs, AndroidManifest-Signaturen und isolierten Konfigurationsdateien.
15. **Testergebnisse** — 8/8 Waydroid-Manager-Tests PASS (Statusermittlung, Container-Konfiguration mit Validierung, Init- und Session-Befehle, APK-Inspektion mit nativer ABI-Erkennung, App-Registrierung, Launch/Uninstall-Befehle und Freedesktop `.desktop`-Export). Gesamtrepo: **150/150 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Die reale Ausführung des Waydroid-LXC-Containers erfordert einen Linux-Kernel mit Binder- und Ashmem-Treibern (`binderfs`) sowie eine laufende Wayland-Sitzung; die Konfigurations-, Paket- und Befehlslogik arbeitet autark.
19. **Sicherheit** — Isolierung durch LXC-Container schützt das Host-Dateisystem; keine unautorisierten APK-Injektionen oder Root-Rechte erforderlich.
20. **Rollback** — Entfernen von `compatibility/android/waydroid_manager.py`.
21. **Nächster Schritt** — Phase 9: macOS/Darling- und iOS/iPadOS-Geräteverwaltungs-Adapter abschließen.
