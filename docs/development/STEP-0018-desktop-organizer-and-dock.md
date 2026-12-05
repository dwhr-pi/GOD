# STEP-0018 – GOD Desktop Organizer & Dock Engine

1. **Zielsetzung** — Bereitstellung der quelloffenen Desktop-Organizer- und Dock-Engine (`desktop/desktop_organizer.py`) als eigenständige, funktional vergleichbare Alternative zu Stardock Fences und ObjectDock, abgestimmt auf das GOD Signature Design *Black & Gold Universe*.
2. **Ausgangszustand** — Appearance Engine und Control Center waren vorhanden; eine strukturierte Containerisierung von Desktop-Icons (Fences) und eine Schnellstartleiste (Dock) fehlten noch.
3. **Architektur** — Zwei koordinierte Komponenten in `desktop/desktop_organizer.py`:
   - `DesktopOrganizer` (Fences-analog):
     - Verwaltet frei skalierbare, halbtransparente Container-Gruppen (`x`, `y`, `width`, `height`).
     - Automatische Sortierung von Desktop-Icons nach Typ (Dateiendung) oder Name.
     - Roll-up-Funktion: Klappt den Container bei Bedarf auf die Titelleiste zusammen.
     - Globaler Desktop-Toggle: Ein- und Ausblenden aller Gruppen (Doppelklick-Simulation).
   - `DockEngine` (ObjectDock-analog):
     - Frei positionierbare Leiste (`bottom`, `top`, `left`, `right`).
     - Zoom- und Hover-Effekte (Vergrößerung von 48px auf 64px mit Orange/Gold-Glow).
     - Pinnen und Entpinnen von Applikationen, Indikatoren für aktive Prozesse.
   - CSS-Export (`export_desktop_css`): Erzeugt Styling abgestimmt auf das *Black & Gold Universe* Design (`#050505`, `#171717`, `#FF7900`, `#D4AF37`, Acryl-Blur).
4. **Begründung** — Erfüllt Master-Prompt §19 (Desktop Organizer & Dock) und den Benutzerauftrag zur Realisierung eines Stardock-vergleichbaren Desktop-Erlebnisses mit rein offenen Technologien ohne proprietären Code.
5. **Technologien** — Python-Standardbibliothek, JSON-Konfiguration, CSS3 (Backdrop-Filter, Transform, Drop-Shadow).
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Desktop Organizer 0.1.0, Dock Engine 0.1.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — `desktop/desktop_organizer.py`, `tests/test_desktop_organizer.py`.
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile desktop/desktop_organizer.py`.
12. **Inbetriebnahme** —
   `python desktop/desktop_organizer.py fences list`
   `python desktop/desktop_organizer.py dock show`
   `python desktop/desktop_organizer.py css`
13. **Testanleitung** — `python -m unittest tests.test_desktop_organizer -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Fences- und Dock-JSON-Konfigurationen.
15. **Testergebnisse** — 6/6 Desktop-Tests PASS (Gruppen-Management, Auto-Sortierung, Roll-up, Visibility-Toggle, Dock Pinning/Position, CSS-Styling). Gesamtrepo: **96/96 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Grafische Event-Schleife (z. B. Wayland/X11 Compositor-Ebene) bindet diese Datenstrukturen in der Benutzeroberfläche ein; die Backend- und Stylesheet-Logik arbeitet vollständig und autark.
19. **Sicherheit** — Keine proprietären Binaries oder Treiber; rein deklarative Konfiguration und sichere Validierung aller ID- und Positionsfelder.
20. **Rollback** — Entfernen von `desktop/desktop_organizer.py`.
21. **Nächster Schritt** — Phase 6: LiveDesktop- & Screensaver-Architektur mit transparentem Video-/3D-Fallback.
