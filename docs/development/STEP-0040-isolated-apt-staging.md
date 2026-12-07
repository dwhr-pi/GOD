# STEP-0040 – Signierte lokale Paketindizes und APT-Staging

1. **Zielsetzung** — Einen lesenden GOD-Paketplan gegen einen lokalen signierten APT-Spiegel prüfen.
2. **Ausgangszustand** — CHECKPOINT-0043, Ausgangscommit `1c5375b`. Der Feature-Planer kann Paketnamen erfassen.
3. **Architektur** — Temporäre APT-Konfiguration, Indexprüfung und Auflösungsbericht aus der Simulation.
4. **Begründung** — Quelle und Paketplan lassen sich unabhängig vom Host-Paketbestand wiederholbar prüfen.
5. **Technologien** — Python, APT und GnuPG.
6. **Quellcode-Repository** — GOD, Branch `codex/isolated-apt-staging`.
7. **Versionsinformationen** — Staging-Adapter 0.1.0, SOURCE BUILD.
8. **Lizenzen** — GOD GPL-3.0; APT und GnuPG als DISTRIBUTION PACKAGE.
9. **Geänderte Dateien** — Adapter, Tests, Architektur, Anforderungen, Roadmap und Projektstatus.
10. **Abhängigkeiten** — Linux mit APT und GnuPG, lokaler Spiegel und aus unabhängiger Quelle verifizierter Archivschlüssel.
11. **Build** — Python-Syntaxcheck PASS. Keine Distributionspakete gebaut.
12. **Inbetriebnahme** — `python3 -B -m modules.apt_staging` gemäß Architektur-Dokumentation.
13. **Testanleitung** — `python3 -m unittest tests.test_apt_staging -v` und Gesamttests.
14. **Testumgebung** — Windows und Ubuntu WSL mit synthetischem, temporärem Paketspiegel.
15. **Testergebnisse** — Signierter Index mit transitiver Auflösung PASS. Unsigned, manipulierte und fremde Quellen blockiert. Gesamttests siehe CHECKPOINT-0044.
16. **Fehler** — Keine bei den geprüften Abläufen festgestellt.
17. **Fehlerbehebung** — NOT APPLICABLE.
18. **Einschränkungen** — Eine Quelle pro Plan. Kein Download oder Test von Paketdateien, keine echte Paketinstallation und keine ABI-Prüfung.
19. **Sicherheit** — Temporärer APT-Baum mit eigenem Schlüsselbund und leerer Statusdatei. Keine Installation oder Host-Konfigurationsänderung.
20. **Rollback** — Temporäre Daten werden entfernt. Commit lässt sich mit `git revert` rückgängig machen.
21. **Nächster Schritt** — Nach Freigabe Paketdateien und Paket-Hashes gegen einen bereitgestellten Spiegel prüfen und Installations-Staging in einer isolierten VM abnehmen.
