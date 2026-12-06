# STEP-0032 – Liquid Black Gold und lokale Desktop-Vorschau

1. **Zielsetzung** — Getrennte Sperr-, Anmelde- und Benutzerwechselansichten als sicherer, ausführbarer Designprototyp.
2. **Ausgangszustand** — CHECKPOINT-0035, Commit `c4f0720`. Appearance Engine und LiveDesktop-Presets vorhanden.
3. **Architektur** — Wiederverwendbare Theme-Palette plus lokale HTML/CSS/JavaScript-Vorschau. WebGL rendert die gemeinsame Hintergrundfläche.
4. **Begründung** — Das Design lässt sich vor Änderungen an nativen Anmeldekomponenten prüfen.
5. **Technologien** — WebGL/GLSL, HTML, CSS, JavaScript und bestehende Python Appearance Engine.
6. **Quellcode-Repository** — GOD, Branch `codex/liquid-black-gold`.
7. **Versionsinformationen** — Theme und Vorschau 0.1.0, Herkunft SOURCE BUILD.
8. **Lizenz** — GPL-3.0 gemäß Repository. Die Referenzfotos sind im Repository nicht enthalten.
9. **Geänderte Dateien** — Theme, Vorschau, Funktions-/Sicherheitstest, IDEA-0003, Bedienung und Architektur, Fortschritt, Status, Manifest und Checkpoint.
10. **Abhängigkeiten** — Browser für die Vorschau, optional WebGL und Medien-Codecs. Python für den lokalen Server und Node.js für den JavaScript-Test.
11. **Build** — Kein Bundle erforderlich. JavaScript-Syntaxprüfung und Theme-Paket-Rundlauf durchgeführt.
12. **Inbetriebnahme** — Lokaler Start und Beenden siehe [Bedienung](../LIQUID_BLACK_GOLD.md).
13. **Testanleitung** — `node tests/test_session_preview.js` und `python -m unittest discover`.
14. **Testumgebung** — Windows, simulierter DOM und interaktiver In-App-Browser.
15. **Testergebnisse** — JavaScript-Syntax PASS, Funktions-/Sicherheitsprüfung PASS, Theme-Paket-Rundlauf PASS, vollständiger Browser-Demoablauf PASS, Windows 184/184 Unit-Tests PASS.
16. **Fehler** — Installiertes Node.js 8 lehnt optionale Verkettung und optionales Catch-Binding ab. Im ersten DOM-Mock fehlte der verborgene Initialzustand des Videoelements.
17. **Fehlerbehebung** — Kompatible Syntax und korrekten Mock-Initialzustand verwendet. Erneute Prüfungen PASS.
18. **Bekannte Einschränkungen** — Stilisierte Rendering-Vorschau. Native Anmeldung, Systemdienste, Mehrmonitorbetrieb, Zielplattform- und GPU-Leistungstests offen.
19. **Sicherheit** — Kein Passwortformular, keine OS-Aktion, keine Erfassung privater Desktopinhalte. Lokaler Server ist an Loopback gebunden. Standard-Greeter bleibt Prüf- und Rückfallvoraussetzung.
20. **Rollback** — Lokalen Server beenden und Commit bei Bedarf mit `git revert` rückgängig machen.
21. **Nächster Schritt** — Nach Freigabe den Linux-Greeter und den separaten Locker in einer isolierten VM vorbereiten. Die vier bekannten WSL-Fehler aus CHECKPOINT-0035 bleiben separat offen.
