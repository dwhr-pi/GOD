# xRDP auf dem GOD-Zielsystem

**Herkunft:** xrdp und xorgxrdp sind DISTRIBUTION PACKAGE. Das optionale
systemd-Target und sein Einrichtungs-Skript sind SOURCE BUILD.

Das Target `god-xrdp.target` wird von `multi-user.target` geladen und fordert
`xrdp.service` und `xrdp-sesman.service` über ihre System-Unit-Namen an. Der
Graph hängt weder von einer lokalen Benutzeranmeldung noch von einem
Desktop-Autostart ab. Die lokale Unit liegt unter `/etc/systemd/system`.
Ein Paket-Upgrade kann dadurch die Vendor-Units ersetzen oder deren eigene
Enable-Symlinks ändern, während der GOD-Boot-Eintrag erhalten bleibt, solange
die Unit-Namen und die lokale systemd-Konfiguration erhalten bleiben. Das
Setup respektiert maskierte Units und überschreibt keine fremde Kopie des
GOD-Targets. Fehlende Pakete oder defekte Dienste erfordern Diagnose.

## Einrichtung auf einem Linux-Ziel mit systemd

Vorausgesetzt sind eine installierte Xorg-Desktop-Sitzung, die zur Distribution
passenden xrdp- und xorgxrdp-Pakete und ein autorisierter Zugang über LAN oder VPN.
Falls die Pakete fehlen, im ausdrücklich vorgesehenen Debian-/Ubuntu-Testsystem
mit dem Paketmanager bereitstellen. Auf dem Entwicklungsrechner wurden keine
Pakete installiert und keine Firewall-Regeln geändert.
[Upstream xRDP](https://github.com/neutrinolabs/xrdp) · [Upstream xorgxrdp](https://github.com/neutrinolabs/xorgxrdp)

Im Checkout auf dem Ziel:

```sh
sudo sh server/systemd/enable-xrdp-boot.sh /
sudo systemctl daemon-reload
sudo systemctl start god-xrdp.target
systemctl is-enabled god-xrdp.target
systemctl is-active xrdp.service xrdp-sesman.service
```

Für ein bereits vorbereitetes, gemountetes Image akzeptiert das Skript
dessen Wurzelverzeichnis anstelle von `/`. Die Staging-Variante startet keine
Dienste. Die Windows-Vorschau ist kein xRDP-Host.

## Upgrade-Abnahme und Diagnose

1. In einer VM einen Snapshot anlegen und eine RDP-Verbindung mit Xorg-Sitzung testen.
2. Das vorgesehene Paket- oder Release-Upgrade durchführen und neu booten. Vor der ersten RDP-Verbindung keine lokale Sitzung anmelden.
3. Start und Listener über eine unabhängige Administrationsverbindung prüfen, dann per RDP anmelden, trennen und erneut verbinden.
4. Bei einem Fehler den Zustand beider Dienste und das Boot-Journal abfragen.

```sh
systemctl status god-xrdp.target xrdp.service xrdp-sesman.service
journalctl -b -u xrdp.service -u xrdp-sesman.service
ss -ltn
```

Ein Listener ohne erfolgreiche Anmeldung verweist auf eine andere Fehlerklasse
(z. B. PAM oder Xorg-Sitzungsstart). Das Target prüft weder PAM noch Firewall
oder TLS und konfiguriert diese auch nicht. Eine maskierte Unit wird nicht
automatisch freigeschaltet. Für systemd-Starttests in einem temporären
Dateibaum steht `python3 -m unittest tests.test_xrdp_boot -v` bereit. Ein
echtes Upgrade mit anschließendem RDP-Login ist noch offen.

Zur Rücknahme `sudo systemctl disable god-xrdp.target` ausführen und die
GOD-Datei unter `/etc/systemd/system/god-xrdp.target` aus der Zielkonfiguration
entfernen. Die Aktivierung der Distributionsdienste bleibt eigenständig.
Für eine laufende RDP-Sitzung den gewünschten Dienststopp separat planen.

## Wasser in einer RDP-Sitzung

Die Vorschau lässt sich im Browser **innerhalb der Xorg-Sitzung** öffnen.
Unter `http://127.0.0.1:8765/?render=rdp` startet sie mit der niedrigeren
Renderauflösung und ungefähr 12 Bildern/s. Je nach WebGL-Verfügbarkeit,
Grafik-Backend und RDP-Kompression kann die Darstellung von der lokalen
Ansicht abweichen. Ohne WebGL bleibt der statische CSS-Hintergrund verwendbar.
Bei Bedarf kann ein lokales Standbild gewählt werden. Das Liquid-Theme ist
eine Desktop-Vorschau und ersetzt den xRDP-Anmeldedialog nicht.
