# STEP-0028 – GOD Release Engineering & Reproducible ISO-Images (Phase 12)

1. **Zielsetzung** — Implementierung der Release-Engineering-Engine (`release/release_engine.py`) und der normativen POSIX (IEEE 1003.1-2024) Konformitätsmatrix (`docs/standards/POSIX_COMPLIANCE_MATRIX.md`) zur deterministischen Erstellung reproduzierbarer Multi-Architektur-Releases (x86_64, aarch64), Hybrid-ISO-Images (UEFI El Torito + BIOS MBR), kryptografischer SHA-256 Prüfsummen-Manifeste (`SHA256SUMS.txt`) und SPDX-2.3 SBOM-Verknüpfung gemäß REQ-0153.
2. **Ausgangszustand** — Die Server- und Headless-Architektur (Phase 11) war abgeschlossen; ein deterministischer Release-Orchestrator für ISO-Images, Prüfsummen und POSIX-Standardkonformität fehlte noch.
3. **Architektur** — `ReleaseEngine`:
   - Multi-Architektur & Editionen:
     - Architekturen: `x86_64` (AMD64) und `aarch64` (ARM64).
     - Editionen: `full_desktop` (vollständiger Desktop inkl. Wine, Retro-Emulation, Waydroid, Black & Gold Theme), `headless_server` (Server-Core, Podman, Web Dashboard, Caddy), `recovery_minimal` (autarkes 9-Phasen-Recovery-System).
   - Deterministische Reproduzierbarkeit:
     - Fester Timestamp-Epoch (`SOURCE_DATE_EPOCH` = 1796428800).
     - Normalisierung von UID/GID (0:0 / root) und Dateiberechtigungen (0755 für Verzeichnisse/Binaries, 0644 für Daten).
     - Deterministische xorriso-Befehlssynthese (`-isohybrid-gpt-basdat`, El Torito Alt-Boot für UEFI ESP).
   - Kryptografische Validierung:
     - `calculate_sha256()`: Erzeugt SHA-256 Hashes aller Artefakte.
     - `generate_sha256sums_manifest()`: Erstellt das normative `SHA256SUMS.txt`.
   - Release-Metadaten:
     - `generate_release_metadata()`: Exportiert `release-manifest-0.1.0-alpha.json` mit Komponenten-Matrix, Codename `Alpha – Apollo` und POSIX-Referenz.
   - POSIX (IEEE 1003.1-2024) Standardmatrix (`docs/standards/POSIX_COMPLIANCE_MATRIX.md`):
     - Umfassende Dokumentation der Standards (Pfade, Berechtigungen, Signale, Exit-Codes, I/O-Streams, C.UTF-8 Locale, Registeraufrufe für die Pure Assembler Edition).
4. **Begründung** — Erfüllt Master-Prompt §29, §51, REQ-0153 und REQ-0163 für professionelle, nachvollziehbare und kryptografisch prüfbare Betriebssystem-Releases.
5. **Technologien** — Python-Standardbibliothek (`hashlib`, `tarfile`, `json`, `pathlib`, `argparse`).
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — Release Engine 0.1.0, Release: 0.1.0-alpha (Codename: Alpha – Apollo).
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `release/release_engine.py`
   - `tests/test_release_engine.py`
   - `docs/standards/POSIX_COMPLIANCE_MATRIX.md`
10. **Abhängigkeiten** — Python 3. Keine externen Pakete erforderlich.
11. **Build** — `python -m py_compile release/release_engine.py`.
12. **Inbetriebnahme** —
   `python release/release_engine.py plan-iso --arch x86_64 --edition full_desktop`
   `python release/release_engine.py bundle --arch x86_64`
   `python release/release_engine.py sha256sums`
   `python release/release_engine.py metadata`
13. **Testanleitung** — `python -m unittest tests.test_release_engine -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Release-Verzeichnissen und Tar-Archiven.
15. **Testergebnisse** — 8/8 Release-Engine-Tests PASS (SHA-256-Kalkulation, ISO-Layouts für x86_64 und aarch64, Fehlerabfang ungültiger Parameter, xorriso-Befehlssynthese, reproduzierbares Tarball-Packaging mit UID/GID/mtime-Normalisierung, SHA256SUMS.txt-Generierung, Release-Metadaten). Gesamtrepo: **179/179 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — `tarfile.open` Keyword-Argument bereinigt, da MTime über den Tar-Filter gesetzt wird.
18. **Einschränkungen** — Das finale Brennen eines physischen USB-Sticks oder einer DVD erfordert das Tool `dd`, `Rufus` oder `xorriso` auf dem Zielsystem; die gesamte Layout-, Paketierungs-, Prüfsummen- und Konformitätslogik arbeitet autark.
19. **Sicherheit** — Kryptografische SHA-256 Hashes schützen vor Datenverfälschung oder Manipulation von Release-Binaries.
20. **Rollback** — Entfernen von `release/release_engine.py`.
21. **Nächster Schritt** — Projekt-Konsolidierung, Meilenstein-Abschluss von GOD 0.1 Alpha (Apollo) und Checkpoint-Prüfung.
