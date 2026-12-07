# STEP-0041 – Verbindliche Vorprüfung für Hardwaremigration

1. **Zielsetzung** — Sicherungs-, Lizenz- und Migrationsanforderungen präzisieren und die Vorprüfung isoliert erproben.
2. **Ausgangszustand** — CHECKPOINT-0044 sowie vorhandene Recovery-, Feature- und APT-Planung.
3. **Architektur** — Die Vorprüfung konsumiert Nachweise. Recovery bleibt der vorgesehene Integrationspunkt für operative Wiederherstellung.
4. **Begründung** — Backup-Erstellung, Lizenzreaktivierung und Zielbereitstellung benötigen eigene Nachweise und Freigaben.
5. **Technologien** — Python-Standardbibliothek und unittest.
6. **Quellcode-Repository** — GOD, Branch `codex/migration-preflight`.
7. **Versionsinformationen** — Isolierter Prototyp, SOURCE BUILD.
8. **Lizenzen** — GOD GPL-3.0. Fremdprogramme sind lediglich Referenzkandidaten.
9. **Geänderte Dateien** — Prototyp, Tests, Spezifikation, Architektur, Roadmap, Agentenregeln und Projektstatus.
10. **Abhängigkeiten** — Python 3.10 oder höher. Keine externen Werkzeuge für die Vorprüfung.
11. **Build** — Import während der Tests PASS.
12. **Inbetriebnahme** — Import aus `migration.preflight` für synthetische Szenarien.
13. **Testanleitung** — `python -B -m unittest tests.test_migration_preflight -v`.
14. **Testumgebung** — Windows, synthetische Daten.
15. **Testergebnisse** — Fünf gezielte Tests PASS. Integrationsmatrix siehe Testplan.
16. **Fehler** — Keine bei den geprüften Abläufen festgestellt.
17. **Fehlerbehebung** — NOT APPLICABLE.
18. **Einschränkungen** — Echte Integritätsprüfung, Restore, Schlüsselprüfung, Assistent und Aktivierung NOT TESTED.
19. **Sicherheit** — Keine I/O-Ausführung, tatsächlichen Schlüssel, Datenträgerzugriffe oder Änderungen am Host.
20. **Rollback** — Änderung über Git rücknehmbar. Der Prototyp erzeugt keinen persistenten Laufzustand.
21. **Nächster Schritt** — Nach Freigabe verschlüsseltes lokales Dateibackup und Restore in temporäre Ziele prüfen.
