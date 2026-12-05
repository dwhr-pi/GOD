# STEP-0026 – GOD Spezialhardware & Embedded Debugging Engine (Phase 10)

1. **Zielsetzung** — Bereitstellung der Spezialhardware-Unterstützung (`hardware/specialized_hardware.py`) und der Embedded-Debugging-Engine (`hardware/embedded_debugger.py`) gemäß REQ-0140 (LG D2342PY 3D-Monitor, LG BH10LS30 Blu-ray / M-DISC / LightScribe) sowie REQ-0120 & REQ-0121 (GDB, OpenOCD, QEMU, eBPF und strikte JARVIS-Sicherheitsarchitektur: Default READ-ONLY, Schreib-/Flash-Vorgänge nur mit Bestätigung).
2. **Ausgangszustand** — Phase 9 (Kompatibilität & Gaming) war mit Windows (Wine/Proton), Retro-Emulation (Commodore/DOS/Libretro) und Android (Waydroid) abgeschlossen; spezialisierte Peripherie und Embedded-Hardware-Intelligenz für Entwickler fehlten.
3. **Architektur** —
   - `SpecializedHardwareManager` (`hardware/specialized_hardware.py`, REQ-0140):
     - LG D2342PY 3D-Monitor: FPR Polarized 3D (Row-interleaved, Side-by-Side, Top-and-Bottom), Parallaxen-Tiefensteuerung, GLSL Compositor-Shader-Generator für Wayland/X11.
     - LG BH10LS30 Optisches Laufwerk: Blu-ray (BD-R/RE), DVD, CD, M-DISC Archivierungsunterstützung, Tray-Steuerung (`eject` / `close`).
     - LightScribe Direct Disc Labeling: Vektorbasierter circular SVG-Label-Generator mit GOD Signature Design (*Black & Gold Universe*).
   - `EmbeddedDebugManager` (`hardware/embedded_debugger.py`, REQ-0120 & REQ-0121):
     - Plattform-Profile: STM32F4 (Cortex-M4, ST-Link), RP2040 (Raspberry Pi Pico, Picoprobe), ESP32 (Xtensa, JTAG), RISC-V RV32 (QEMU virt).
     - Tool-Generatoren: OpenOCD Server, GDB-multiarch Remote Attach, QEMU Emulation Launcher.
     - eBPF-Kernel-Tracing-Profile: System Call Latency Tracer (`sys_enter`), Block Device I/O Tracer (`blk_account_io_done`).
     - JARVIS-Sicherheitsarchitektur (REQ-0121): Standardmäßig strikt lesender Zugriff (`READ_ONLY` - Speicher-Inspektion, Register, Disassembly); Schreib- und Flash-Vorgänge (`flash_firmware`) verlangen obligatorisch `confirmed=True`, andernfalls wird die Aktion mit `DebugSecurityViolationError` verweigert und auditiert (`dist/hardware/debug_audit.log`).
4. **Begründung** — Erfüllt Master-Prompt §26, §27, REQ-0120, REQ-0121 und REQ-0140 für professionelle Entwicklerwerkzeuge und hardwareadaptive Spezialhardware.
5. **Technologien** — Python-Standardbibliothek (`json`, `pathlib`, `datetime`, `argparse`).
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Specialized Hardware 0.1.0, Embedded Debugger 0.1.0, getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `hardware/specialized_hardware.py`
   - `hardware/embedded_debugger.py`
   - `tests/test_specialized_hardware.py`
   - `tests/test_embedded_debugger.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** —
   `python -m py_compile hardware/specialized_hardware.py`
   `python -m py_compile hardware/embedded_debugger.py`
12. **Inbetriebnahme** —
   `python hardware/specialized_hardware.py status-3d`
   `python hardware/specialized_hardware.py lightscribe-label "GOD Master Image"`
   `python hardware/embedded_debugger.py list-targets`
   `python hardware/embedded_debugger.py read-mem stm32f4 0x20000000`
13. **Testanleitung** — `python -m unittest tests.test_specialized_hardware tests.test_embedded_debugger -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Hardwarekonfigurationen und Audit-Logs.
15. **Testergebnisse** — 14/14 Tests PASS (6 Specialized Hardware, 8 Embedded Debugger). Gesamtrepo: **164/164 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Die physische Ansteuerung von JTAG-Dongles (ST-Link/Picoprobe) oder Blu-ray-Brennern setzt reale Hardwareanschlüsse voraus; die Konfigurations-, Befehls-, Shader- und Sicherheits-Pipeline arbeitet autark.
19. **Sicherheit** — Striktes JARVIS READ-ONLY Sicherheitsmodell verhindert unautorisiertes Flashen oder Speicherüberschreiben von Mikrocontrollern; vollständiges Audit-Logging aller Debug-Aufrufe.
20. **Rollback** — Entfernen von `hardware/specialized_hardware.py` und `hardware/embedded_debugger.py`.
21. **Nächster Schritt** — Phase 11: Server & Headless-Betrieb (`server/server_manager.py`).
