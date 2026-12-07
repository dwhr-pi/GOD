# Liquid Black Gold in GOD

Die Vorschau übernimmt aus den Referenzen den niedrigen Blick über dunkles Wasser,
warme Reflexionen und den Wechsel vom scharfen zum weichgezeichneten Hintergrund.
Goldene Akzente, eine eigene GOD-Kopfzeile und die dunkle Anmeldekarte bestimmen
das eigenständige Layout.

## Start und Rückkehr

Im GOD-Repository ausführen und [die Vorschau](http://127.0.0.1:8765) öffnen.

```text
python -m http.server 8765 --bind 127.0.0.1 --directory desktop/session-preview
```

Per Klick, Enter, Zeichen- oder Touch-Geste zur Anmeldung wechseln.
Zwei fiktive Profile und der Demo-Desktop dienen zur Prüfung der Zustandswechsel.
Unter **Anzeige** lassen sich Sprache, Zeitzone, Position und Größe der Uhr,
Unschärfe, Abdunklung und Hintergrund einstellen. Die Optionen gelten bis zum
Neuladen. Lokale Dateien werden als Objekt-URLs geöffnet und bleiben im Browser.
Für MP4 und WebM ist die Codec-Unterstützung des Browsers erforderlich.
**Darstellung zurücksetzen** stellt den prozeduralen Hintergrund wieder her.
Zum Beenden den Tab schließen und im Serverterminal Strg+C drücken. Es gibt
keine Systeminstallation und keine Deinstallation auf Betriebssystem-Ebene.

## Technische Bestandsaufnahme und Architektur

Die Appearance Engine verarbeitet `.godtheme`-Pakete, Paletten und CSS für
Desktop-Oberflächen. Das neue [Theme](../appearance/themes/liquid-black-gold-sunset/theme.json)
nutzt dieses Format. Es kann mit der vorhandenen Engine aus einer
`theme.json` geladen, exportiert und wieder importiert werden. Die Vorschau
verwendet darauf abgestimmte lokale CSS-Werte. Die LiveDesktop Engine verwaltet
Wallpaper, Energiesparoptionen und Screensaver-Zustände. Sie stellt keinen
System-Greeter bereit. Die Vorschau enthält drei voneinander getrennte Teile.

- `index.html` beschreibt die vier Ansichten und ihre Bedienelemente.
- `session.css` definiert Palette, Glasflächen, Sichtbarkeit und Übergänge.
- `session.js` verwaltet Demo-Zustände und rendert analytische Wellen mit
  WebGL/GLSL. Dieselbe Hintergrundebene bleibt bei Ansichtwechseln erhalten.

WebGL passt zum bestehenden HTML-Preset der LiveDesktop Engine. Die Vorschau
limitiert die Renderauflösung und verwendet ungefähr 24 Bilder/s oder 12 im
Energiesparmodus. Statische Darstellung rendert ein Einzelbild. Ohne WebGL,
bei Shaderfehlern oder bei Grafikverlust bleibt ein CSS-Hintergrund verfügbar.
Die Animation pausiert bei verborgenem Tab. Die Einstellung für reduzierte
Bewegung stoppt den Shader, Übergänge, GIF und Video. Andere Bild-Container
mit eingebetteter Animation wurden dafür noch nicht geprüft. Die Wasseroptik
ist eine stilisierte Shader-Darstellung und nähert Tiefenschärfe über Distanz
und Dunst an.

## Plattformen und sichere Integration

| Plattform | Geeigneter Ansatz | Stand |
| --- | --- | --- |
| Debian, DietPi, Ubuntu | SDDM mit lokalem Qt-Quick/QML-Greeter, sofern die Desktop-Variante SDDM nutzt. Für Sperren und Entsperren den Locker des Compositors verwenden, etwa KDE Plasma Screen Locker. Für andere Desktops den jeweiligen nativen Locker prüfen. | Separater Greeter- und Locker-Adapter offen. |
| Windows | System-Anmeldung und unterstützte Personalisierung verwenden, Integration nur über die dokumentierten Systemoberflächen. | Vorschau im Windows-Browser geprüft. |
| macOS, Android | Native Sperr- und Anmeldeoberflächen beibehalten, System-Anpassungsumfang pro Plattform prüfen. | OS-Adapter und Tests offen. |

Quellen für die Adapterplanung sind die [SDDM-Theme-Dokumentation](https://github.com/sddm/sddm/blob/develop/docs/THEMING.md), die [KDE-Dokumentation für Plasma-Themes](https://develop.kde.org/docs/plasma/) und [Microsofts Winlogon-Dokumentation](https://learn.microsoft.com/windows/win32/secauthn/credential-providers-in-windows).

In der Vorschau gibt es kein Zugangsdatenfeld, keinen Netzwerk- oder
Systemadapter und keine Freigabe über KI. Der Passwortbereich ist eine
statische Darstellung. Ein nativer Adapter muss Anmeldeverfahren aus der
Systemkonfiguration ermitteln und Zugangsdaten ausschließlich an den
nativen Greeter oder Locker übergeben. PIN, Passwort, Fingerabdruck,
Gesichtserkennung, FIDO2, Smartcard, MFA, Gastmodus und Recovery hängen
vom Host ab. Tastaturlayout, Netzwerk, Bedienungshilfen und Energieaktionen
müssen über die Systemoberfläche und ihre Berechtigungen laufen.

## Nächster Prüfpunkt

Vor produktiver Nutzung den nativen Greeter und den Locker in einer isolierten
Linux-VM prüfen. Der Standard-Greeter bleibt als Rückfall verfügbar. Die VM
muss Tests für fehlgeschlagene Anmeldungen, GPU-Ausfall, Monitor-Hotplug,
gemischte DPI, Rotation und einen geschützten sekundären Bildschirm bestehen.
Der Rückweg soll über die Auswahl des Standard-Themes im Display-Manager
oder über die VM-Wiederherstellung möglich sein.

Separate Aufgaben sind Monitorzuordnung und synchrone Renderflächen,
Profilbilder und Avatare, dauerhafte Einstellungen im Control Center,
Hintergrundadapter, Leistungsgrenzen und zusätzliche Qualitätsstufen,
optionale lokale Lichtzyklen und ein echter Desktop-Übergang. Systemweite
Anwendung und Installation werden erst mit den nativen Adaptern geprüft.

## Tests

```text
node --check desktop/session-preview/session.js
node tests/test_session_preview.js
python -m unittest discover
```

Der JavaScript-Test prüft die Zustandswechsel, das Gastprofil, Tastatur und
Touch, Zeitdarstellung, fehlendes WebGL sowie Markup ohne Form oder
Kennwortfeld. Er nutzt einen simulierten DOM. Im echten Browser wurden
Sperransicht, Anmeldung, Benutzerwechsel, Desktop und Rückkehr per Klick
durchlaufen. Hardware- und System-Authentifizierungstests sind offen.

## Vorschau in einer Remotesitzung

Das [RDP-Profil](http://127.0.0.1:8765/?render=rdp) startet in der
energiesparenden Stufe. Die Wellen kombinieren größere, unregelmäßige
Wellenzüge mit feineren Rippen. Die Goldreflexion folgt der lokalen
Oberflächenneigung. Für xRDP mit einer eigenen Xorg-Sitzung siehe
[Einrichtung und Upgrade-Abnahme](XRDP.md).

## Uhrposition und Bildschirmschoner

Die Uhr erscheint groß in der Sperransicht und kompakt in der
Anmeldeansicht. Unter **Anzeige → Uhrposition** stehen alle vier Ecken
zur Wahl. **Wandernd** wechselt der Reihe nach zwischen den Ecken,
**Zufällige Ecke** wählt beim Wechsel eine andere Ecke. Das Intervall
ist 5, 15 oder 60 Sekunden. Bei reduzierter Bewegung bleibt die Uhr
in ihrer aktuellen Ecke stehen.

Wähle unter **Bildschirmschoner** Wasser, Wasser mit Uhr, Uhr auf Schwarz oder
schwarzen Bildschirm. Die Vorschau wechselt bei Inaktivität nach 15 Sekunden,
1 Minute oder 5 Minuten. Mit **Bildschirmschoner testen** startet sie
sofort. Solange die Anzeigeoptionen geöffnet sind, startet sie nicht
automatisch. Eine Taste, ein Klick oder eine deutliche Zeigerbewegung
führt zurück zur Sperransicht der Vorschau. Die Optionen gelten bis zum
Neuladen der Seite. Das Verhalten ist von der System-Sperre getrennt.

## Arbeitsfläche nach der Demo-Anmeldung

Wähle in der Anmeldeansicht **Desktop öffnen** oder öffne die
[Arbeitsfläche direkt](http://127.0.0.1:8765/?screen=desktop).
Das Startmenü und die Taskleiste öffnen **Dateien** oder **System**
in einem Glasfenster. In Dateien lassen sich Beispielordner auswählen.
Das Systemfenster zeigt Theme und aktuelles Demo-Profil. **Anzeige**
öffnet die gemeinsame Konfiguration für Hintergrund, Uhr und Schoner.
Die Taskleiste zeigt die Uhr und führt über **Sperren** zurück zur
Sperransicht. Dateinamen und Profile in den Fenstern sind Beispieldaten.

## Taskleisten-Stile

Unter **Anzeige → Taskleiste** bleibt **Schlicht** die Standardansicht.
**Mit Programmsymbolen** zeigt links Start, Suche und angeheftete Vorschau-Apps.
Rechts stehen Anzeigesprache, Uhr, Datum, Benachrichtigungen, **Sperren**
und **Arbeitsfläche anzeigen**. Auf engen Ansichten werden Sprache und
Datum ausgeblendet und die Programmsymbole bleiben horizontal erreichbar.
Die Auswahl wird lokal im Browser gespeichert. Eine [Direktvorschau](http://127.0.0.1:8765/?screen=desktop&taskbar=expanded)
öffnet die Symbolleiste für den aktuellen Seitenaufruf.

Dateien und System bleiben über beide Ansichten erreichbar. Notizen und
Rechner sind interaktive Demo-Apps der Symbolleiste. Die Notiz bleibt
bis zum Neuladen im Tab. Die Programmsuche filtert die Vorschau-Apps,
und der Benachrichtigungsbereich zeigt einen eigenen Vorschauzustand.
