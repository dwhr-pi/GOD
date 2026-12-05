# STEP-0027 – GOD Server- & Headless-Manager (Phase 11)

1. **Zielsetzung** — Bereitstellung des GOD Server- und Headless-Managers (`server/server_manager.py`) zur Unterstützung des Headless-Server-Betriebs gemäß REQ-0150, einschließlich Umschaltung zwischen `HEADLESS` (`multi-user.target`) und `DESKTOP_GUI` (`graphical.target`), Verwaltung von Server-Diensten (SSH, Web Dashboard, Podman OCI Container, Samba, NFS, Caddy Reverse Proxy, Prometheus Node Exporter), vorkonfigurierter Server-Stacks, TTY/MOTD-Konsolen-Banner, autarker HTML/CSS-Web-Management-Konsole (*Black & Gold Universe* Design) und automatisierter Sicherheitsaudits.
2. **Ausgangszustand** — Phase 10 (Hardware & Embedded) war abgeschlossen; ein dediziertes Server-Subsystem für ressourcenschonenden Headless-Betrieb und Remote-Management fehlte noch.
3. **Architektur** — `ServerManager`:
   - Betriebsmodi:
     - `HEADLESS`: Deaktiviert GUI-Subsysteme, setzt systemd Standard-Target auf `multi-user.target`, minimiert RAM- und CPU-Bedarf.
     - `DESKTOP_GUI`: Aktiviert den vollständigen grafischen Desktop (`graphical.target`).
   - Verwaltete Server-Dienste:
     - `ssh`: OpenSSH Server (Key-Only Auth, Port 22, Root-Login standardmäßig gesperrt per Security by Design).
     - `web_dashboard`: Autarke, leichtgewichtige Web-Management-Konsole (Port 8443, HTTPS-bereit).
     - `podman`: Rootless OCI-Container-Laufzeit.
     - `samba`: SMB/CIFS Dateifreigaben für gemischte Netzwerke.
     - `nfs`: NFSv4 verteiltes POSIX-Dateisystem.
     - `caddy`: Automatisierter TLS-Reverse-Proxy.
     - `node_exporter`: Prometheus Hardware- und OS-Telemetrie (Port 9100).
   - Vorkonfigurierte Server-Stacks:
     - `minimal_headless`: Kernsystem mit SSH und Web Dashboard.
     - `container_node`: Compute- und Container-Host mit Podman und Telemetrie.
     - `nas_storage`: Netzwerk-Speicherserver mit Samba und NFS.
     - `web_cluster`: Edge-Webserver mit Caddy TLS-Proxy und Container-Engine.
   - Konsole & Web-Oberfläche:
     - `generate_console_banner()`: Erzeugt das ASCII-Art-Konsolen-Banner (MOTD) für serielle und TTY-Logins mit IP, Endpunkten und Status.
     - `generate_web_dashboard_html()`: Exportiert ein autarkes HTML5/CSS-Dashboard im GOD Signature Design (*Black & Gold Universe*: Gold #D4AF37, Orange #FF7900, Tiefschwarz #050505).
   - Sicherheitsaudit (`perform_security_audit()`):
     - Validiert SSH Root-Login-Sperre, Key-Only Authentifizierung und Firewall-Status (`nftables`).
4. **Begründung** — Erfüllt Master-Prompt §28 und REQ-0150 zur Bereitstellung einer verlässlichen, offline-fähigen Server- und Headless-Edition von GOD.
5. **Technologien** — Python-Standardbibliothek (`json`, `pathlib`, `datetime`, `argparse`).
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Server Manager 0.1.0, getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `server/server_manager.py`
   - `tests/test_server_manager.py`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile server/server_manager.py`.
12. **Inbetriebnahme** —
   `python server/server_manager.py status`
   `python server/server_manager.py set-mode HEADLESS`
   `python server/server_manager.py enable-stack nas_storage`
   `python server/server_manager.py banner`
   `python server/server_manager.py audit`
13. **Testanleitung** — `python -m unittest tests.test_server_manager -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Serverkonfigurationen und HTML-Exporten.
15. **Testergebnisse** — 7/7 Server-Manager-Tests PASS (Headless-Standardstatus, Betriebsmodus-Umschaltung, Dienstkonfiguration mit Firewall-Synchronisation, Server-Stack-Aktivierung, Konsolen-Banner-Generierung, Web-Dashboard-Export, Sicherheitsaudit). Gesamtrepo: **171/171 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Die reale Ausführung von systemd-Befehlen (`systemctl set-default`) oder nftables-Regeln erfordert eine native Linux-Laufzeit mit Root-Rechten; die Konfigurations-, Sicherheits- und Dashboard-Pipeline arbeitet autark.
19. **Sicherheit** — Key-Only SSH Authentifizierung standardmäßig erzwungen; Root-Login blockiert; Port-Synchronisation mit Firewall-Regelwerk.
20. **Rollback** — Entfernen von `server/server_manager.py`.
21. **Nächster Schritt** — Phase 12: Release Engineering & Reproducible Builds (`release/release_engine.py`).
