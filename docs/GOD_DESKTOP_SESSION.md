# GOD Desktop unter Debian mit Xfce

Installationsmedium auf dem Windows-Host: GOD-Desktop-Session.iso.
In der Debian-VM das eingelegte Medium GOD_SESSION im Dateimanager öffnen.
Über **Rechtsklick → Terminal hier öffnen** ein Terminal am Wurzelverzeichnis
des Mediums öffnen und ausführen:

```sh
sudo sh xfce-session/install.sh /
```

Der Installer benötigt Xfce und Firefox ESR. Falls Firefox ESR fehlt,
in der Debian-VM mit `sudo apt install firefox-esr` bereitstellen. Bei einem
Checkout anstelle des Mediums im Repository-Stamm
`sudo sh desktop/xfce-session/install.sh /` ausführen.

Abmelden und **GOD Desktop (Xfce)** im Sitzungsmenü des Anmeldebildschirms
auswählen. Die Benutzeranmeldung erfolgt über den vorhandenen Displaymanager.
Xfce startet die GOD-Arbeitsfläche automatisch in einem Firefox-Fenster aus
lokalen Dateien. Die Anwendungen in der GOD-Arbeitsfläche befinden sich im
Prototypstadium. Systemprogramme sind über Xfce erreichbar. Für die
Systemsperre und zum Abmelden die nativen Xfce-Funktionen benutzen.

Für die Rückkehr bei der nächsten Anmeldung **Xfce-Sitzung** auswählen.
Für die Deinstallation in einer regulären Xfce-Sitzung
`sudo rm /usr/share/xsessions/god.desktop` ausführen und ausschließlich
das Installationsverzeichnis `/usr/local/lib/god/xfce-session` entfernen.

Herkunft des Sitzungsadapters und der Arbeitsfläche: SOURCE BUILD.
Xfce und Firefox ESR: DISTRIBUTION PACKAGE. Abnahme in VirtualBox umfasst
Sitzungsauswahl, sichtbaren Desktop, Abmeldung und Rückkehr zu Xfce.
