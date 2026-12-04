# CHECKPOINT-0011 – Network-Modul und Resolver-Integration

- **Datum** 2026-12-05
- **Branch** `codex/gpu-detect`
- **Umfang** Eigenständiges Netzwerk-Erkennungsmodul (`network-detect`), Fixture-Tests für Ethernet, WLAN, Default-Gateway und DNS sowie Erstellung des lokalen Quellarchivs `network-detect.tar.gz`.
- **PASS** Syntaxprüfung, 5 Unit-Tests in `tests/test_network_detect.py`, Archivinhalt und Erkennung durch den Resolver (`build_env.py`).
- **BLOCKED** Vollständiger Resolver-Lauf. Zwei Modularchive fehlen noch (`firmware-detect`, `tpm-detect`).
- **NOT TESTED** Reale Hardware unter nativem DietPi/Debian.
- **Fortsetzung** Nach Freigabe oder `GOD CONTINUE`.

Details in [STEP-0007](../development/STEP-0007-network-detect.md).
