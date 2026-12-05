# STEP-0009 – Eigenständiges Mini-GOD-Modul tpm-detect & Resolver-Vollständigkeit

1. **Zielsetzung** — Trusted Platform Module (TPM 2.0 / TPM 1.2), Geräteknoten (`/dev/tpm0`, `/dev/tpmrm0`), sysfs-Klassen (`/sys/class/tpm`) und Hersteller erfassen. Bereitstellung des finalen achten Moduls für das Offline-Repository.
2. **Ausgangszustand** — Sieben Module waren im Resolver bereit; `tpm-detect` fehlte als letztes Modul. Der Resolver-Lauf war deshalb noch BLOCKED.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Liest Linux `/sys/class/tpm`, Device-Nodes in `/dev` und sysfs-Major-Version. Fallback auf Windows TBS (TPM Base Services API via `Tbsi_GetDeviceInfo` und Registry `Services\TPM\WMI`). CLI-Parameter (`--sysfs-tpm`, `--dev-dir`) ermöglichen isolierte Fixture-Tests.
4. **Begründung** — Erlaubt Sicherheits- und Integritätsmessungen sowie hardwaregebundene Schlüsselverwaltung (LUKS2/TPM2-TSS) gemäß Master-Prompt §14 und §46.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs, Windows TBS-API, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Archiv liegt im lokalen `offline-repo/`.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** — Modul unter `mini-god/source/tpm-detect/tpm_detect.py`, Tests unter `tests/test_tpm_detect.py`, Archiv unter `mini-god/offline-repo/tpm-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/tpm-detect/tpm_detect.py`. Das Quellarchiv enthält `tpm-detect/tpm_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/tpm-detect/tpm_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Fehlern.
13. **Testanleitung** — `python -m unittest tests.test_tpm_detect -v`. Resolver mit `python mini-god/build_env.py` testen.
14. **Testumgebung** — Windows 10 Host mit temporären Fixtures für TPM 2.0, TPM 1.2, systeme ohne TPM und Live-Erkennung.
15. **Testergebnisse** — Syntaxprüfung PASS, fünf Unit-Tests PASS. Resolver erkennt **alle acht Module** (`cpu-detect`, `memory-detect`, `storage-detect`, `os-detect`, `network-detect`, `gpu-detect`, `firmware-detect`, `tpm-detect`). Der Gesamtlauf von `build_env.py` schließt mit **Exitcode 0 (PASS)** ab!
16. **Fehler** — Platzhalter-Strings in `requirements.txt` blockierten `pip install`.
17. **Fehlerbehebung** — `requirements.txt` auf reale Python-Abhängigkeiten (`pyyaml>=6.0`) umgestellt; Installation erfolgt isoliert in `.venv`.
18. **Einschränkungen** — PCR-Register und Endorsement-Keys (EK) erfordern tpm2-tools und werden in Phase 4/5 angebunden.
19. **Sicherheit** — Ausschliesslich lesende TPM-Statusabfrage, keine NVRAM-Schreiboperationen oder Key-Flushes.
20. **Rollback** — Entfernen von `mini-god/source/tpm-detect/` und `mini-god/offline-repo/tpm-detect.tar.gz`.
21. **Nächster Schritt** — Phase 2: Mini-GOD Build Engine und Vorbereitung installierbarer Abbilder.
