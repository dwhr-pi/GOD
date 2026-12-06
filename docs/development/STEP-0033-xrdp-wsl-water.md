# STEP-0033 – xRDP-Bootstart, Wasserprofil und WSL-Korrekturen

1. **Zielsetzung** — xRDP vor der lokalen Anmeldung starten können, die Wasseroptik verbessern und die vier offenen WSL-Testfehler beheben.
2. **Ausgangszustand** — CHECKPOINT-0036 auf `9bf4098`; vier WSL-Fehler aus CHECKPOINT-0035.
3. **Architektur** — Optionales System-Target, CPU-CLI mit isolierten Eingabewurzeln und WebGL-Renderer mit sparsamer RDP-Voreinstellung.
4. **Begründung** — Der Bootgraph bleibt lokal verwaltet. Fixture-Daten bleiben vom Host getrennt.
5. **Technologien** — systemd, POSIX-Shell, Python unittest, WebGL/GLSL.
6. **Quellcode-Repository** — GOD, Branch `codex/xrdp-wsl`; xRDP und xorgxrdp aus der Zieldistribution.
7. **Versionsinformationen** — GOD-xRDP-Boot 0.1.0 und systemd 249 im Staging-Test.
8. **Lizenz** — GOD-Beiträge GPL-3.0. Distributionspakete folgen ihren eigenen Lizenzen.
9. **Geänderte Dateien** — Systemd-Target und Staging-Skript, Renderer, CPU-CLI, Tests, Projektstatus, Manifest und Dokumentation.
10. **Abhängigkeiten** — Zielsystem mit systemd, xrdp, xorgxrdp und Xorg-Desktop; bestehender Browser für die Vorschau.
11. **Build** — Shell- und JavaScript-Syntax PASS. Kein neues ISO und kein neuer Paketbuild.
12. **Inbetriebnahme** — Opt-in gemäß [xRDP](../XRDP.md). Vorschau via `?render=rdp`.
13. **Testanleitung** — `python -m unittest discover`, `node tests/test_session_preview.js` und Checkliste in der xRDP-Anleitung.
14. **Testumgebung** — Windows, Ubuntu WSL, temporärer systemd-Root und In-App-Browser.
15. **Testergebnisse** — WSL 185 PASS; Windows 184 PASS und systemd-Test übersprungen. Browser- und JavaScript-Prüfung PASS.
16. **Fehler** — Host-sysfs überlagerte zwei CPU-Fixtures. Firmware-Test setzte messbare Firmware voraus, Storage-Test eine positive Kapazität beim ersten Eintrag.
17. **Fehlerbehebung** — Explizites CPU-Fixture nutzt Host-Topologie nur bei angegebener Topologiequelle. Firmware-Test akzeptiert konsistent unbekannte Firmware, Storage-Test prüft Kapazitäten ohne Annahme der Reihenfolge. Shell-Dateien bleiben LF.
18. **Einschränkungen** — Vendor-Units wurden im Testbaum ersetzt. Reales Upgrade, Kaltstart, RDP-Anmeldung und visuelle Beurteilung einer echten Remotesitzung sind NOT TESTED.
19. **Sicherheit** — Maskierte Dienste bleiben maskiert. Kein Eingriff in PAM, TLS, Firewall oder laufende Systeme. Herstellerdienste behalten Authentifizierung und Sitzungsstart.
20. **Rollback** — GOD-Target nach Anleitung deaktivieren und bei Bedarf den Commit mit `git revert` rückgängig machen.
21. **Nächster Schritt** — Nach Freigabe den Upgrade- und Neustarttest mit RDP-Verbindung vor der ersten lokalen Anmeldung in einer isolierten VM ausführen.
