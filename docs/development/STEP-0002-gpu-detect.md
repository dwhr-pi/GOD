# STEP-0002 – Eigenständiges Mini-GOD-Modul gpu-detect

1. **Zielsetzung** — PCI-Grafikcontroller erfassen und dem Resolver ein lokales Quellarchiv bereitstellen.
2. **Ausgangszustand** — Der Hardware-Prototyp meldet für GPU den Status `unknown`. In Gody lag kein CPU-Pilot vor.
3. **Architektur** — Eigenständige Python-CLI mit JSON-Ausgabe. Standardpfad ist `/sys/bus/pci/devices`, für Tests gibt es `--pci-root`.
4. **Begründung** — Der PCI-Klassenwert erlaubt die Erkennung von Display-Controllern ohne Treiberwerkzeuge.
5. **Technologien** — Python-Standardbibliothek, Linux sysfs, JSON, gzip und tar.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`. Das Archiv liegt im lokalen Nachbarordner Gody.
7. **Versionen** — Modul 0.1.0, Herkunft `SOURCE BUILD`. Tests mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten LICENSE.
9. **Dateien** — Modul unter `mini-god/source/gpu-detect/`, Tests unter `tests/test_gpu_detect.py`, Status und Manifest im Repository-Stamm. Das lokale Archiv liegt unter `Gody/mini-god/offline-repo/gpu-detect.tar.gz`.
10. **Abhängigkeiten** — Python 3 und für die Erkennung ein lesbares PCI-Geräteverzeichnis. Keine externen Python-Pakete.
11. **Build** — `python -m py_compile mini-god/source/gpu-detect/gpu_detect.py`. Das Quellarchiv enthält `gpu-detect/gpu_detect.py`.
12. **Inbetriebnahme** — `python mini-god/source/gpu-detect/gpu_detect.py`. Exitcode 0 bei vollständigem Scan, 1 bei Leseproblemen. Statuswerte sind `detected`, `none`, `unreadable` und `partial`.
13. **Testanleitung** — `python -m unittest discover -v`. Den Resolver aus Gody mit `python mini-god/build_env.py` starten.
14. **Testumgebung** — Windows mit temporären Verzeichnissen als sysfs-Nachbildung.
15. **Testergebnisse** — Syntaxprüfung PASS, elf Unit-Tests PASS, Archivinhalt bytegleich zur Quelle PASS. Resolver erkennt das Archiv. Gesamtlauf BLOCKED (Exitcode 1). Debian/DietPi, VM und reale GPU NOT TESTED.
16. **Fehler** — Der erste Windows-Testlauf konnte Verzeichnisnamen mit Doppelpunkt nicht anlegen.
17. **Fehlerbehebung** — Windows-kompatible Adressen in den Testverzeichnissen verwendet. Anschließender Testlauf vollständig PASS.
18. **Einschränkungen** — Erkennt PCI-Display-Controller. Weitere GPU-Typen und Treiberstatus liegen außerhalb dieses Schritts. Archive für CPU, RAM, Datenträger, Betriebssystem, Netzwerk, Firmware und TPM fehlen.
19. **Sicherheit** — Lesender Zugriff, ohne Root-Rechte oder Netzwerk. Erzeugte Hardwaredaten bleiben bei der aufrufenden Stelle.
20. **Rollback** — Den Modul-Commit bei Bedarf mit `git revert` rückgängig machen und das separat erzeugte lokale Archiv entfernen.
21. **Nächster Schritt** — Nach Freigabe auf Debian/DietPi testen und die verbleibenden Modulquellen bereitstellen.
