# STEP-0007 – Eigenständiges Mini-GOD-Modul network-detect

1. **Zielsetzung** — Netzwerkschnittstellen (Ethernet, WLAN, Loopback), MAC-Adressen, Link-Status (operstate, carrier, speed, MTU), Standard-Gateway und DNS-Nameserver erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Fünf Module (`gpu-detect`, `cpu-detect`, `memory-detect`, `storage-detect`, `os-detect`) waren bereit; `network-detect` fehlte im Resolver noch als Quellarchiv.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/sys/class/net`, `/proc/net/route` (Decodierung der Little-Endian Hex-IPs) und `/etc/resolv.conf`. Fallback auf Host-Socket-APIs unter Windows/POSIX. CLI-Parameter (`--sysfs-net`, `--proc-route`, `--resolv-conf`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Erlaubt Netzwerkkonfiguration und Offline-Validierung ohne Abhängigkeit von `iproute2`, `net-tools` oder `nmcli`.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs/procfs, Socket-APIs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/network-detect/network_detect.py`, Tests unter `tests/test_network_detect.py`, Archiv unter `mini-god/offline-repo/network-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/network-detect/network_detect.py`. Das Quellarchiv enthält `network-detect/network_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/network-detect/network_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_network_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für Ethernet, WLAN, Default-Gateway und Nameserver sowie Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS. Resolver erkennt `network-detect.tar.gz`, `os-detect.tar.gz`, `storage-detect.tar.gz`, `memory-detect.tar.gz`, `cpu-detect.tar.gz` und `gpu-detect.tar.gz`. Gesamtlauf BLOCKED (Exitcode 1, verbleibende 2 Module fehlen).
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — WLAN-Verbindungsdetails (SSID/WPA) und Bluetooth-Scans erfordern zusätzliche Schnittstellen (nl80211/BlueZ) und werden in Phase 6/10 behandelt. Zwei Archive (Firmware, TPM) stehen noch aus.
19. **Sicherheit** — Ausschliesslich lesende Interface- und Route-Erkennung, kein aktives Senden unautorisierter Pakete.
20. **Rollback** — Entfernen von `mini-god/source/network-detect/` und `mini-god/offline-repo/network-detect.tar.gz`.
21. **Nächster Schritt** — Bereitstellung des nächsten Moduls (`firmware-detect`).
