# CHECKPOINT-0012 – Firmware-Modul und Resolver-Integration

- **Datum** 2026-12-05
- **Branch** `codex/gpu-detect`
- **Umfang** Eigenständiges Firmware-Erkennungsmodul (`firmware-detect`), Fixture-Tests für UEFI mit Secure Boot (enabled/disabled) und Legacy BIOS sowie Erstellung des lokalen Quellarchivs `firmware-detect.tar.gz`.
- **PASS** Syntaxprüfung, 5 Unit-Tests in `tests/test_firmware_detect.py`, Archivinhalt und Erkennung durch den Resolver (`build_env.py`).
- **BLOCKED** Vollständiger Resolver-Lauf. Ein Modularchiv fehlt noch (`tpm-detect`).
- **NOT TESTED** Reale Hardware unter nativem DietPi/Debian.
- **Fortsetzung** Nach Freigabe oder `GOD CONTINUE`.

Details in [STEP-0008](../development/STEP-0008-firmware-detect.md).
