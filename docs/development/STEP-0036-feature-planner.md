# STEP-0036 – Lesender GOD Feature-Planer

1. **Zielsetzung** — Minimal Core und Headless vor einer Installation planen.
2. **Ausgangszustand** — CHECKPOINT-0039, Ausgangscommit `65a7c4a`.
3. **Architektur** — JSON-Katalog und separate CLI. Gemeinsame Abhängigkeitsauflösung mit dem Modulmanager.
4. **Begründung** — Deklarationen, Abhängigkeiten und Konflikte vor einem späteren Staging explizit ausweisen.
5. **Technologien** — Python-Standardbibliothek und JSON.
6. **Quellcode-Repository** — GOD, Branch `codex/feature-planner`.
7. **Versionsinformationen** — Feature-Planer 0.1.0, Ausgabe-Schema 1.
8. **Lizenzen** — GOD GPL-3.0, vorgeschlagene Distributionspakete folgen ihren eigenen Lizenzen.
9. **Geänderte Dateien** — Planer, Katalog, Modulmanager, Regressionstests und Projektstatus.
10. **Abhängigkeiten** — Python und vorhandener Abhängigkeitsresolver. APT wird nur als Paketmanager im Plan ausgewiesen.
11. **Build** — Python-Syntaxcheck PASS, kein Distributions-Build.
12. **Inbetriebnahme** — `python -B -m modules.feature_planner minimal-core --distribution debian --architecture amd64`.
13. **Testanleitung** — `python -m unittest tests.test_feature_planner tests.test_module_manager` und `python -m unittest discover`.
14. **Testumgebung** — Windows und Ubuntu unter WSL. Keine dedizierte Ziel-VM.
15. **Testergebnisse** — Fünf neue Planertests und fünf bestehende Modulmanagertests PASS. Windows 189 PASS, ein systemd-Test übersprungen. Ubuntu WSL 190 PASS. JavaScript-Vorschautest PASS.
16. **Fehler** — Keine Regression im Planer oder bestehenden Modulmanager festgestellt.
17. **Fehlerbehebung** — NOT APPLICABLE.
18. **Bekannte Einschränkungen** — Paketnamen und Zieldeklarationen werden geprüft. Paketversionen, Quellenvertrauen, Signaturen, ABI, Platzbedarf, Hardware- und Installationsfreigaben bleiben offen.
19. **Sicherheit** — Kein Aufruf von Paketverwaltung, Netzwerk oder Systemdiensten. Inventar und Modulregistry werden nicht verändert. SSH nur auf explizite Auswahl im Plan.
20. **Rollback** — Commit bei Bedarf mit `git revert` rückgängig machen.
21. **Nächster Schritt** — Nach Freigabe isoliertes Paket-Staging mit überprüfbaren Quellen, Signaturen und Zielarchitektur vorbereiten.
