# IDEA-0009 – GOD für Smartwatches

Phase 15 prüft eine kleine Begleit-App für Wear OS und watchOS. Der erste
Funktionsumfang umfasst eine Statusübersicht, bewusst ausgewählte
Benachrichtigungen und den Zeitpunkt der letzten Aktualisierung.
Die Verbindung zum eigenen GOD-Gerät oder Smartphone erfolgt möglichst
lokal über die verfügbaren Plattform-Schnittstellen. Bei Verbindungsverlust
bleibt der letzte Stand lesbar und wird als veraltet gekennzeichnet.
Kopplung und Weitergabe von Benachrichtigungen erfordern Freigabe.
Gesundheitsdaten und Fernsteuerung sind für diesen Prototyp nicht vorgesehen.
[Wear OS](https://developer.android.com/training/wearables/get-started/creating) ·
[watchOS](https://developer.apple.com/watchos/)

Nach dem Embedded-Fundament kann eine offene Uhr wie das PineTime-Devkit
als separates Firmware-Ziel untersucht werden. Zuerst Integration mit der
vorhandenen Firmware prüfen. Eine eigene Firmware setzt belegte Speicher-
und Energiebudgets sowie einen getesteten Wiederherstellungsweg voraus.
Ältere und proprietäre Modelle werden anhand ihrer dokumentierten App-
oder Kopplungsschnittstellen einzeln bewertet. [PineTime](https://wiki.pine64.org/wiki/PineTime)

Abnahme auf einem Emulator und einem geeigneten realen Gerät. Prüffälle
sind kleine und runde Anzeigen, Lesbarkeit, Kopplung, Wiederverbindung,
Offline-Anzeige, Benachrichtigungsfreigabe und Akkuverbrauch.
