# IDEA-0008 – GOD für TVs, Konsolen und Mikrocontroller

Alle folgenden Varianten sind geplant. Die Unterstützung wird je Gerät,
Hardware-Revision und Firmware-Version nachgewiesen.

## Fernseher und Konsolen

- **Android TV / Google TV:** Eine GOD-Oberfläche als App mit Fernbedienung,
  gut lesbarer TV-Ansicht und statischem Liquid-Black-Gold-Fallback prüfen.
  Bei älteren Smart-TVs zuerst die dokumentierten App- und Browserfähigkeiten
  des konkreten Geräts prüfen. [Android TV](https://developer.android.com/training/tv)
- **Ältere TVs ohne geeignete App-Plattform:** GOD auf einer externen
  HDMI-Box oder einem unterstützten SBC ausführen. Auf D-Pad-Navigation,
  Overscan, 720p/1080p, geringe Grafikleistung und optional HDMI-CEC testen.
- **PlayStation und andere Konsolen:** Pro Generation die offiziellen
  Entwicklungs- und Bereitstellungswege und den Zugang zu Testhardware
  prüfen. Ein nativer GOD-Port setzt eine dokumentierte, autorisierte
  Bootkette und brauchbare Treiber voraus. Kein Austausch gesperrter
  Hersteller-Bootketten. [PlayStation Partners](https://partners.playstation.net/)

## Minimaler ESP32-Port

Ein klar abgegrenzter, mit ESP-IDF gebauter Firmware-Port soll zunächst
serielle Statusanzeige, Hardwareerkennung und lokale Diagnose bereitstellen.
Für den ersten Prototyp ein dokumentiertes Entwicklungsboard wählen und
Flash, internes RAM sowie gegebenenfalls PSRAM messen. Chipvarianten können
unterschiedliche ISAs, Pinbelegungen und Speichergrenzen haben.

Die unveränderliche ROM-Startstufe lädt auf dem ursprünglichen ESP32 die
zweite Startstufe aus SPI-Flash. Zuerst bleibt diese ESP-IDF-Startstufe im
Einsatz. Eine minimale Firmware im Flash kann später von microSD oder
unterstütztem Zusatz-Flash Konfiguration, Ressourcen, Logs und geeignete
signierte Update-Images lesen. Externer Massenspeicher erweitert die
Kapazität, der Arbeitsspeicher muss gesondert reichen. PSRAM kann bei
passenden Boards helfen. Der Firmware-Port führt keine GOD-Linux-Pakete
oder Desktop-Anwendungen aus.
[ESP32-Startablauf](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/startup.html) ·
[Externer RAM](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/external-ram.html)

Eine angepasste zweite Startstufe ist eine spätere Option, falls die
Standard-Bootkette einen belegten Bedarf nicht deckt. Externe ausführbare
Images müssen zur Board-Revision passen und vor Aktivierung anhand einer
vertrauenswürdigen Signatur geprüft werden. Der Recovery-Pfad bleibt im
Flash verfügbar. Prüffälle sind fehlende oder beschädigte Karte,
inkompatibles Image, Stromausfall beim Update und Start des bekannten
funktionsfähigen Images. Secure Boot und Flash-Verschlüsselung bleiben
unterstützte Plattformmechanismen. Tests beginnen mit synthetischen
Images und einem ausdrücklich vorgesehenen Entwicklungsboard.
