# STEP-0034 – Uhrposition und Bildschirmschoner für Liquid Black Gold

1. **Zielsetzung** — Konfigurierbare Uhr in beiden Ansichten und auswählbarer Bildschirmschoner.
2. **Ausgangszustand** — CHECKPOINT-0037, Ausgangscommit `7b60ecd`.
3. **Architektur** — Gemeinsame Uhrkomponente und eigener Vorschauzustand für den Bildschirmschoner.
4. **Begründung** — Wiederverwendung des Hintergrunds, der Uhreinstellungen und der vorhandenen Anzeigeoptionen.
5. **Technologien** — HTML, CSS, JavaScript, Intl und WebGL.
6. **Quellcode-Repository** — GOD, Branch `codex/session-clock-saver`.
7. **Versionsinformationen** — Vorschau 0.2.0, SOURCE BUILD.
8. **Lizenz** — GPL-3.0 gemäß Repository.
9. **Geänderte Dateien** — Vorschau, JavaScript-Test, Bedienung, Idee, Manifest und Checkpoint-Dateien.
10. **Abhängigkeiten** — Lokaler Browser, Node.js für den Test.
11. **Build** — JavaScript-Syntax PASS. Kein Bundle erforderlich.
12. **Inbetriebnahme** — Anleitung in [Liquid Black Gold](../LIQUID_BLACK_GOLD.md).
13. **Testanleitung** — `node tests/test_session_preview.js` und `python -m unittest discover`.
14. **Testumgebung** — Windows, In-App-Browser und simulierter DOM.
15. **Testergebnisse** — Uhrecke bei Anmeldung und manueller Uhr-Schoner mit Rückkehr per Enter im Browser geprüft. JavaScript-Test für Wander-/Zufallsmodus, reduzierte Bewegung, Leerlauf, Aufwecken und Rücksetzen PASS. Python Windows 184 PASS, ein Linux-spezifischer Test übersprungen.
16. **Fehler** — Geringfügige Mausbewegung konnte den Schoner unmittelbar beenden.
17. **Fehlerbehebung** — Zeigerschwelle eingeführt, Tastatur-Rückkehr im Browser wiederholt und im DOM-Test abgesichert.
18. **Einschränkungen** — Die Optionen gelten bis zum Neuladen. Native Sperre und echte RDP-Sitzung NOT TESTED.
19. **Sicherheit** — Aufwecken führt zur Sperransicht der Vorschau. Keine OS-Anmeldung oder Zugangsdatenverarbeitung.
20. **Rollback** — Commit bei Bedarf mit `git revert` rückgängig machen.
21. **Nächster Schritt** — Offene native Greeter- und xRDP-Zielsystemtests nach Freigabe.
