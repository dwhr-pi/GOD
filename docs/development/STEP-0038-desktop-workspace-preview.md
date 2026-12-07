# STEP-0038 – Bedienbare GOD-Arbeitsfläche

1. **Zielsetzung** — Eine eigenständige Desktop-Vorschau nach der Demo-Anmeldung.
2. **Ausgangszustand** — CHECKPOINT-0041, Commit `d02498a`.
3. **Architektur** — Desktop-Zustand der Sitzung mit Workspace, gemeinsamem Anwendungsfenster und Taskleiste.
4. **Begründung** — Der gemeinsame Shader verbindet Sperransicht, Anmeldung und Desktop.
5. **Technologien** — HTML, CSS, JavaScript und WebGL.
6. **Quellcode-Repository** — GOD, Branch `codex/desktop-workspace-preview`.
7. **Versionsinformationen** — Vorschau 0.3.0, SOURCE BUILD.
8. **Lizenz** — GPL-3.0.
9. **Geänderte Dateien** — Vorschau, JS-Test, Bedienung und Projektstatus.
10. **Abhängigkeiten** — Browser für die Ansicht, Python für den lokalen Server, Node.js für den Test.
11. **Build** — JavaScript-Syntax PASS.
12. **Inbetriebnahme** — Direkt über `?screen=desktop` oder nach der Demo-Anmeldung.
13. **Testanleitung** — `node tests/test_session_preview.js` und `python -m unittest discover`.
14. **Testumgebung** — Windows, simulierter DOM und interaktiver In-App-Browser.
15. **Testergebnisse** — Ordnerwechsel, Startmenü, Appwechsel, Minimieren und Sperren im Browser geprüft. JS-Test PASS. Python Windows 189 PASS, ein systemd-Test übersprungen.
16. **Fehler** — Keine bei den geprüften Abläufen festgestellt.
17. **Fehlerbehebung** — NOT APPLICABLE.
18. **Einschränkungen** — Ein Demo-Fenster, Beispieldaten, keine native Desktop-Sitzung.
19. **Sicherheit** — Keine Anmeldung am Host und kein Zugriff auf Benutzerordner des Hosts. Medienauswahl bleibt explizit und lokal.
20. **Rollback** — `git revert` für den Feature-Commit.
21. **Nächster Schritt** — Die isolierte Paket- und Quellenprüfung bleibt der nächste Schritt der universellen Plattform.
