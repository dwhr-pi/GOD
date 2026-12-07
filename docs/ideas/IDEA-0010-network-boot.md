# IDEA-0010 – GOD-Netzwerkboot und Clients für geschlossene Geräte

Ein Heimrechner, NAS oder dedizierter Server kann GOD-Startabbilder
bereitstellen. Ein VPS kommt als HTTPS-Quelle infrage, wenn die Startstufe
ihn sicher erreichen kann. Das Clientgerät benötigt einen bereits
unterstützten Netzwerkstart oder eine autorisierte, lokal startfähige
erste Stufe mit Netzwerktreiber. Ein LAN-Gateway kann lokale
Boot-Erkennung mit einer entfernten HTTPS-Quelle verbinden.

## Erste Teststufe

- Eine x86-64-UEFI-VM in einem isolierten virtuellen LAN ohne USB booten.
  UEFI-Netzwerkboot oder iPXE dient als Einstieg. Kernel und Initramfs
  werden passend zur Zielarchitektur geliefert und vor Ausführung
  anhand vertrauenswürdiger Signaturen geprüft.
- Zuerst ein schreibgeschütztes Live-/Recovery-Abbild anbieten. Danach
  einen Netzwerk-Root in der VM vergleichen. Schreibdaten bleiben
  separat und pro Client zugeordnet.
- Serverausfall, fehlenden Treiber, falsche Architektur, manipuliertes
  Abbild, Versionsrückfall und Start eines bekannten funktionsfähigen
  lokalen Abbilds prüfen. NFS und iSCSI nur im vorgesehenen internen
  Netz testen. Bei Netzverlust bleibt der Offline-Recovery-Pfad verfügbar,
  sofern das Gerät ihn unterstützt.

[iPXE zu HTTPS und signierten Images](https://ipxe.org/crypto) ·
[Debian Live zu Netzstart und Images](https://live-team.pages.debian.net/live-manual/html/live-manual/index.en.html)

## Konsolen, Echo Dot und weitere Geräte

Bei PlayStation, Echo Dot und ähnlicher Hardware zuerst je Generation
dokumentierte Herstellerwege für Apps, Geräteintegration und Start
prüfen. Ein Netzwerkserver kann für sich genommen keine gesperrte
Startkette ändern, keine Treiber bereitstellen, die der Client vor dem
Systemstart nicht laden kann, und keinen fehlenden Arbeitsspeicher
ersetzen.

Für geschlossene Geräte bleibt GOD auf dem Heimserver, einer Box oder
einem VPS. Das Gerät nutzt verfügbare, autorisierte Schnittstellen als
Client. Für Echo Dot ist ein optionaler Alexa-Skill für eine lesende
Statusabfrage eine mögliche Integration. Die Nutzung des Alexa-Dienstes
ist extern und von GODs lokalem Betrieb unabhängig. Eigener Bootcode
kommt nur für belegte und ausdrücklich vorgesehene Testgeräte infrage.
[Alexa Skills Kit](https://developer.amazon.com/en-US/alexa/alexa-skills-kit)
