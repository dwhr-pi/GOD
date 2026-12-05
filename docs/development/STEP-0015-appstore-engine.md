# STEP-0015 – GOD Universelle AppStore-Engine

1. **Zielsetzung** — Bereitstellung der universellen AppStore-Integrations-Engine (`appstore/appstore_engine.py`) zur Bündelung diverser Softwarequellen (GOD Modules, APT, Flatpak, AppImage, GitHub Releases, KI-Modelle, Themes, Character Packs) unter einer einheitlichen Verwaltungsoberfläche mit Sicherheitsauditierung und Update-Erkennung.
2. **Ausgangszustand** — Das Modul-System (`module_manager.py`) war fertig; eine übergeordnete AppStore-Engine zur herkunftsunabhängigen Verwaltung von Drittanbieter- und Systempaketen fehlte noch.
3. **Architektur** — `AppStoreEngine` verwaltet Katalog (`catalog.json`) und Installationsdatenbank (`appstore-installed.json`):
   - Multi-Source-Provider: Unterstützt `god_module`, `apt`, `flatpak`, `appimage`, `github_release`, `ai_model`, `theme`, `character`.
   - Suche & Filterung: Nach Freitext, Kategorie (`system`, `appearance`, `utilities`, `ai`) und Quellentyp.
   - Installation & Quellenauswahl: Ermöglicht die Bevorzugung bestimmter Quellen (z.B. Flatpak vs. APT). Native GOD-Module werden an den `ModuleManager` delegiert.
   - Update-Manager (`check_updates`): Vergleicht installierte Versionen mit dem Katalog über alle Quellen hinweg.
   - Rückstandsfreie Deinstallation (`uninstall_package`).
   - Sicherheitsaudit: Deklariert Sandbox-, Netzwerk- und Root-Berechtigungen vor der Installation.
4. **Begründung** — Erfüllt Master-Prompt §16 (GOD AppStore) und den Grundsatz, offene Paketquellen distributionsunabhängig zu harmonisieren.
5. **Technologien** — Python-Standardbibliothek, JSON, Delegation an `ModuleManager`.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — AppStore Engine 0.1.0, Katalogformat 1.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — `appstore/appstore_engine.py`, `tests/test_appstore_engine.py`.
10. **Abhängigkeiten** — Python 3, `modules/module_manager.py`.
11. **Build** — `python -m py_compile appstore/appstore_engine.py`.
12. **Inbetriebnahme** —
   `python appstore/appstore_engine.py search`
   `python appstore/appstore_engine.py info god.theme.black-gold-universe`
13. **Testanleitung** — `python -m unittest tests.test_appstore_engine -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Katalogen und isolierten Modul-Installationspfaden.
15. **Testergebnisse** — 6/6 AppStore-Tests PASS (Katalogsuche, Details/Security, Quellenauswahl, Update-Erkennung, Deinstallation, Fehlerbehandlung). Gesamtrepo: **80/80 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Live-Netzwerkabfragen an Flathub oder Debian-APT-Server sind offline deaktiviert; Offline-First nutzt das lokale Cache- und Katalogsystem.
19. **Sicherheit** — Berechtigungsdeklaration (Sandbox/Netzwerk) vor der Installation; kein Ausführen unautorisierter Root-Skripte.
20. **Rollback** — Entfernen von `appstore/appstore_engine.py`.
21. **Nächster Schritt** — Phase 6: Desktop-Umgebung, Appearance Engine (.godtheme) und Control Center.
