# STEP-0019 – GOD LiveDesktop & Screensaver Engine sowie Assembler-Vision & Nomenklatur

1. **Zielsetzung** —
   - Bereitstellung der GOD LiveDesktop & Screensaver Engine (`livedesktop/livedesktop_engine.py`) mit autarker HTML5/Canvas-Partikelanimation *Black & Gold Universe*, automatischer Ressourcen-Drosselung (Eco-Mode, Vollbild-Pausierung) und entkoppeltem Screensaver-Sicherheitsmodell.
   - Festlegung des verbindlichen Codenamen-Schemas (Griechische Buchstaben Alpha bis Zeta kombiniert mit Götternamen, aktuell: **Alpha – Apollo / Prometheus** für GOD und GODy).
   - Dauerhafte Verankerung der Langzeit-Vision der **GOD Pure Assembler Edition** (POSIX-kompatibel, x86_64/ARM64/RISC-V, ohne C/Linux-Kernel-Bindung) in `IDEA-0002` und `REQ-0170`.
2. **Ausgangszustand** — Das statische Theme und das Control Center waren fertig; animierte Desktophintergründe, dynamisches Ressourcen-Throttling sowie die Codenamen- und Assembler-Leitplanken fehlten in der Dokumentation.
3. **Architektur** —
   - `LiveDesktopEngine`:
     - Modi: `static`, `video`, `webgl_canvas`, `screensaver`.
     - Preset `black_gold_universe.html`: Autarkes HTML5/Canvas-Partikelsystem in Gold (`#D4AF37`) und Orange (`#FF7900`) vor tiefblauem/schwarzem Weltraumhintergrund (`#050505`).
     - Ressourcen-Manager: Pausiert bei Vollbildanwendungen automatisch; drosselt im Eco-Modus auf 15 FPS.
     - Screensaver: Läuft als isolierter Prozess; Reaktivierung erzwingt zwingend die gesicherte PAM-Sperre (`lockscreen_prompt`).
   - Codenamen-Standard: `docs/standards/GOD_CODENAME_SCHEME.md`.
   - Assembler-Vision: `docs/ideas/IDEA-0002-god-assembler-edition.md`.
4. **Begründung** — Erfüllt Master-Prompt §18 (LiveDesktop), §19 (Screensaver) und die strategischen Benutzeranweisungen zur Nomenklatur und Assembler-Zukunft.
5. **Technologien** — Python-Standardbibliothek, HTML5 Canvas API, Vanilla JS, CSS3, JSON.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — LiveDesktop Engine 0.1.0, GOD Version 0.1.0 (Codename **Alpha – Apollo**). Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `livedesktop/livedesktop_engine.py`
   - `livedesktop/presets/black_gold_universe.html`
   - `tests/test_livedesktop_engine.py`
   - `docs/standards/GOD_CODENAME_SCHEME.md`
   - `docs/ideas/IDEA-0002-god-assembler-edition.md`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile livedesktop/livedesktop_engine.py`.
12. **Inbetriebnahme** —
   `python livedesktop/livedesktop_engine.py status`
   `python livedesktop/livedesktop_engine.py eco --enable --fps 15`
13. **Testanleitung** — `python -m unittest tests.test_livedesktop_engine -v`.
14. **Testumgebung** — Windows 10 Host mit isolierten State- und Preset-Dateien.
15. **Testergebnisse** — 6/6 LiveDesktop-Tests PASS. Gesamtrepo: **102/102 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Echte X11/Wayland-Root-Window-Einbettung (z.B. via `xwinwrap` oder Wayland-Layer-Shell) wird in der graphischen Session verknüpft; die Backend- und Drosselungslogik arbeitet autark.
19. **Sicherheit** — Screensaver enthält keine Authentifizierungslogik, um Bypasses auszuschließen.
20. **Rollback** — Entfernen von `livedesktop/livedesktop_engine.py`.
21. **Nächster Schritt** — Phase 6: Benachrichtigungs- und Widget-Center (`notifications/`).
