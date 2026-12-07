# STEP-0042 – Startbare GOD-Arbeitsfläche auf Xfce

1. **Zielsetzung** — GOD vom Anmeldebildschirm der Debian-Test-VM starten.
2. **Ausgangszustand** — CHECKPOINT-0045, bestehende Browser-Arbeitsfläche, laufende Debian-VM mit Xfce.
3. **Architektur** — Xsession-Eintrag, Xfce-Start und sitzungsspezifischer Autostart über XDG_CONFIG_DIRS.
4. **Begründung** — Native Anmeldung und Sitzungsverwaltung wiederverwenden.
5. **Technologien** — POSIX sh, Desktop Entry, XDG Autostart, Firefox ESR.
6. **Quellcode-Repository** — GOD, Branch `codex/god-xfce-session`.
7. **Versionsinformationen** — Sitzungsprototyp, SOURCE BUILD.
8. **Lizenzen** — GOD GPL-3.0. Xfce und Firefox ESR als DISTRIBUTION PACKAGE.
9. **Geänderte Dateien** — Sitzungsadapter, JavaScript, Tests, Projektstatus und Bedienungsanleitung.
10. **Abhängigkeiten** — X11-Displaymanager, Xfce, Firefox ESR.
11. **Build** — Lokales Datenmedium mit genisoimage erstellt und im virtuellen Laufwerk eingelegt.
12. **Inbetriebnahme** — Anleitung in docs/GOD_DESKTOP_SESSION.md.
13. **Testanleitung** — POSIX-Syntaxprüfung, Installation in temporäres Ziel, JavaScript-Tests in beiden Modi.
14. **Testumgebung** — Ubuntu WSL für Staging und Node, VirtualBox für Medienbereitstellung.
15. **Testergebnisse** — Siehe CHECKPOINT-0046.
16. **Fehler** — Der Desktop-Entry-Validator behandelt DesktopNames als Displaymanager-Erweiterung.
17. **Fehlerbehebung** — Standardfelder separat mit dem Validator geprüft. DesktopNames für die Xsession beibehalten.
18. **Einschränkungen** — Erste Gastanmeldung und xRDP NOT TESTED. GOD-interne Anwendungen sind Browser-Prototypen.
19. **Sicherheit** — Native Anmeldung, keine Zugangsdaten in der Arbeitsfläche und keine Netzwerkdienste für ihren Start.
20. **Rollback** — Andere Sitzung wählen. Installationspfade siehe Anleitung.
21. **Nächster Schritt** — Nach Freigabe erste Anmeldung in GOD Test, Rückkehr zur Xfce-Sitzung und xRDP separat prüfen.
