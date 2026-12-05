# STEP-0022 – GOD Character Engine & Avatare (.godcharacter)

1. **Zielsetzung** — Bereitstellung der GOD Character Engine (`characters/character_engine.py`) zur Verwaltung von interaktiven Desktop-Begleitern, Bildschirm-Avataren ("Screen Mates") und JARVIS-Persönlichkeiten im `.godcharacter`-Format mit Event-Trigger-Zustandsmaschinen und Jugendschutz-Schranken.
2. **Ausgangszustand** — Das KI- und JARVIS-System war funktionsfähig; eine visuelle Avatar-Engine zur Animation von Assistentenzuständen und Desktop-Begleitern fehlte noch.
3. **Architektur** —
   - `CharacterEngine`:
     - Zwei Render-Modi: `canvas_2d_3d` (autarke HTML5/WebGL-Animation) und `transparent_video` (flüssiges Alpha-WebM).
     - Standard-Avatar: `god-apollo-avatar` ("Apollo – Solar Intelligence") passend zum aktuellen Codename **Alpha – Apollo**.
     - Zustandsmodell: `IDLE`, `LISTENING`, `THINKING`, `SPEAKING`, `ALERT`, `SLEEPING`.
     - Event-Dispatching (`trigger_event`): Mappt System- und Sprachassistenten-Events automatisch auf Avatar-Animationen.
     - Jugendschutz & Inhaltsfilter: Altersbeschränkte Charaktere (`restricted_18`) sind standardmäßig streng gesperrt (`restricted_content_allowed = False`) und verlangen PIN-Autorisierung gemäß REQ-0092.
     - Stummschaltung (`set_mute`) und Sichtbarkeits-Toggle (`set_visibility`).
     - Paketierung: Exportiert und importiert `.godcharacter`-Tarball-Archive.
4. **Begründung** — Erfüllt Master-Prompt §18 (Character Engine & Avatare) und den Benutzerschutz vor unautorisierten Inhalten.
5. **Technologien** — Python-Standardbibliothek, JSON, tarfile, Canvas/WebGL-Bindings.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Character Engine 0.1.0, Apollo Avatar 1.0.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `characters/character_engine.py`
   - `characters/presets/apollo/character.json`
   - `characters/presets/apollo.godcharacter`
   - `tests/test_character_engine.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile characters/character_engine.py`.
12. **Inbetriebnahme** —
   `python characters/character_engine.py status`
   `python characters/character_engine.py event wake_word_detected`
13. **Testanleitung** — `python -m unittest tests.test_character_engine -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Presets und isolierten State-Dateien.
15. **Testergebnisse** — 5/5 Character-Tests PASS (Apollo-Default, Event-Triggers, Parental-Control-Block, Mute/Visibility, .godcharacter Export/Import). Gesamtrepo: **128/128 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Transparente Fensterüberlagerung über den Desktop (z. B. via Wayland Layer-Shell oder X11 RGBA Visuals) wird in der graphischen Session verknüpft; State-Machine und Paketierungslogik arbeiten autark.
19. **Sicherheit** — Jugendschutz-Schranke aktiv; PIN-Schutz verhindert Zugriff auf nicht freigegebene Inhalte.
20. **Rollback** — Entfernen von `characters/character_engine.py` und `characters/presets/`.
21. **Nächster Schritt** — Phase 9: Kompatibilitätsschichten (Windows/Wine, Android/Waydroid, Gaming, Retro).
