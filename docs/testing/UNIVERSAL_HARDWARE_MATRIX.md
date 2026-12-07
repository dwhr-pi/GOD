# Hardwarekompatibilität der universellen GOD-Plattform

Ein Eintrag bezeichnet eine Zielklasse. Die Klassen bleiben Kandidaten,
bis ein Modell mit Kernel, Firmware, Bootmedium und Testprotokoll belegt ist.
Die Windows- und Ubuntu-WSL-Unit-Tests geben keine Hardwarefreigabe.

| Zielklasse | Architektur / Geräte | Boot- und Image-Kandidat | Stand |
| --- | --- | --- | --- |
| Klassische PCs und Workstations | Intel Core/Xeon und AMD Ryzen/Threadripper/EPYC, x86-64 | BIOS/UEFI, ISO oder Disk-Image | Detektoren und Layoutplanung vorhanden, Ziel-Boot offen. |
| Ältere PCs | Intel/AMD x86, geringer RAM, integrierte GPU | 32-Bit-Basis und Bootloader noch auszuwählen | Geplant. |
| Virtuelle Maschinen und Server | x86-64, AArch64, physischer Server oder VM | Virtuelles Disk-Image oder ISO, UEFI/BIOS je Profil | Unit-Tests vorhanden. Kein neuer VM-Boot oder xRDP-Upgrade belegt. |
| Raspberry Pi älterer Bauart | Pi 1, Zero/Zero W, Pi 2 je Revision, ARMv6/ARMv7 und mögliche abweichende Revisionen | Board-Firmware und je Revision passende Pakete, SD/Disk | Geplant. Ressourcen und ABI pro Revision prüfen. |
| Raspberry Pi neuerer Bauart | Pi 3/4/5, Zero 2 W, 400/500 und Compute Module, ARM64 je Modell | Board-Firmware und DTB, SD/USB/NVMe nach Modell | Geplant. Kein Raspberry-Pi-Modell freigegeben. |
| Weitere SBCs | Orange Pi, Banana Pi, ROCK Pi/Radxa, ODROID, Pine64, Jetson. ARMv7, ARMv8/v9 oder AArch64 nach Board | BSP, DTB, Firmware und passendes Disk-Image | Geplant. SoCs von Broadcom, Rockchip, Allwinner, Amlogic, Qualcomm, MediaTek, Samsung, NVIDIA und NXP einzeln bewerten. |
| ARM-Notebooks und mobile Geräte | ARM64-Notebooks, Convertibles, Smartphones, Tablets, Handhelds | Zielabhängige Bootkette. Zulässige Entsperrung und Treiber sind Voraussetzung. | Geplant. GPU, Kamera, Audio, Touch, Mobilfunk und Suspend auf realer Hardware testen. |
| RISC-V | RV64 zunächst als optionaler Kandidat | QEMU-Maschinenprofil und später BSP | Assembler-Quellen vorhanden, kein System-Boot belegt. |
| Fernseher | Android TV / Google TV, ältere Smart-TVs und HDMI-Displays | App oder externer HDMI-GOD-Client | Geplant. Fernbedienung, Auflösung und Rendering am Ziel prüfen. |
| Spielekonsolen | PlayStation und weitere Konsolen je Generation | Herstellerfreigegebene App-Entwicklung; nativer Boot nur bei belegter Bootkette | Machbarkeit offen. Keine Konsole freigegeben. |
| Smartwatches | Wear OS, watchOS und offene Uhren wie PineTime | Begleit-App; offene Firmware separat prüfen | Geplant. Kopplung, Offline-Anzeige, Lesbarkeit und Akku pro Modell verifizieren. |
| Netzwerkboot | UEFI-VM und geeignete PCs/SBCs | UEFI/iPXE, signiertes Live- oder Recovery-Abbild | Geplant. Boot ohne USB, Netzwerkverlust und Fallback testen. |
| Sprachassistenten | Echo Dot und vergleichbare Geräte je Generation | Optionale offizielle Client- oder Skill-Anbindung | Machbarkeit offen. Kein nativer Systemstart belegt. |
| Mikrocontroller | ESP32-Familie und Raspberry Pi Pico je Board | Eigenes Firmware-Artefakt. ESP32 zunächst mit ESP-IDF, externer Datenspeicher optional | Geplant. Flash, RAM, PSRAM und Wiederherstellung pro Board prüfen. |

## Beleg pro konkretem Gerät

Pflichtfelder sind Hersteller, Modell und Revision, Architektur und SoC,
RAM, Bootverfahren, Kernel, Firmware, DTB, Image-Format und Einschränkungen.
Grafik, Ethernet, WLAN, Bluetooth, Audio, Kamera, Touch, Mobilfunk,
Energieverwaltung, Desktop, Headless, Recovery, Live und RAM-Modus werden
jeweils getrennt erfasst. Ein unbekannter Wert bleibt unbekannt.

Ein Eintrag erhält den höchsten belegten Stand aus **geplant**,
**experimentell**, **teilweise unterstützt**, **virtuell getestet**,
**auf realer Hardware getestet**, **vollständig unterstützt** oder
**nicht unterstützt**. Ein WSL-Protokoll darf nur den dort ausgeführten
Test nachweisen. Maschinen-ID, Seriennummern und private Netzwerkdaten
gehören nicht in die öffentliche Matrix.
