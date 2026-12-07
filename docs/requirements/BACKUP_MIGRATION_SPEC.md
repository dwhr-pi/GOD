# Ergänzender Entwicklungsauftrag – Backup, Lizenzverwaltung, Aktivierung und geräteübergreifende Betriebssystemmigration

Erweitere das bisherige Betriebssystemkonzept um die nachfolgenden Funktionen. Sämtliche Anforderungen der bisherigen Ziffern 1 bis 39 bleiben bestehen.

## 40. Universal Backup & Migration Manager

Entwickle eine zentrale, modulare Backup-, Wiederherstellungs- und Migrationsverwaltung.

Interner Arbeitsname:

**Universal Backup & Migration Manager – UBMM**

Diese Komponente soll eine möglichst vollständige Übertragung des Betriebssystems, seiner Anwendungen, persönlichen Daten und Konfigurationen auf andere unterstützte Geräte ermöglichen.

Berücksichtige insbesondere:

- Intel-PCs einschließlich Core i3, i5, i7, i9 und Xeon.
- AMD-PCs einschließlich Ryzen, Threadripper und EPYC.
- Raspberry Pi.
- Orange Pi.
- Weitere ARM-Einplatinencomputer.
- ARM-Notebooks.
- Smartphones.
- Tablets.
- Server.
- Virtuelle Maschinen.
- Externe und portable Systemdatenträger.

Die Migration soll sowohl innerhalb derselben Prozessorarchitektur als auch zwischen unterschiedlichen Prozessorarchitekturen möglich sein.

Eine Migration darf jedoch nicht mit der unmittelbaren Ausführbarkeit inkompatibler Binärdateien gleichgesetzt werden.

## 41. Unterschiedliche Backup-Arten

Unterstütze verschiedene Sicherungsverfahren, die einzeln oder kombiniert verwendet werden können.

### 41.1 Vollständiges Datenträgerbackup

Sicherung des gesamten Datenträgers einschließlich:

- Partitionstabelle.
- GPT beziehungsweise MBR.
- EFI-Systempartition.
- Bootloader.
- Betriebssystempartitionen.
- Recovery-Partitionen.
- Benutzerpartitionen.
- Verschlüsselungsinformationen.
- Dateisystemmetadaten.
- Installierter Programme.
- Persönlicher Daten.
- Systemkonfigurationen.

Das vollständige Datenträgerbackup dient insbesondere der Wiederherstellung auf identischer oder kompatibler Hardware.

### 41.2 Betriebssystembackup

Sicherung des installierten Betriebssystems einschließlich:

- Kernel.
- Systembibliotheken.
- Treibern.
- Firmware.
- Installierten Paketen.
- Paketquellen.
- Systemdiensten.
- Systemkonfigurationen.
- Sicherheitsrichtlinien.
- Desktopumgebungen.
- Installierten Betriebssystemfunktionen.
- Wiederherstellungsinformationen.

### 41.3 Persönliches Datenbackup

Sicherung sämtlicher ausgewählter persönlicher Daten:

- Dokumente.
- Bilder.
- Videos.
- Musik.
- Downloads.
- Projekte.
- E-Mails.
- Browserprofile.
- Lesezeichen.
- Kontakte.
- Kalender.
- Anwendungsdaten.
- Lokale Datenbanken.
- Persönliche KI-Daten.
- Lokale KI-Modelle, sofern ausgewählt.

### 41.4 Konfigurationsbackup

Sicherung der persönlichen und systemweiten Konfigurationen:

- GODy Desktop.
- Liquid Black Gold Theme.
- Desktop-Icon-Gruppen.
- Live-Wallpaper.
- Startmenü.
- Taskleiste.
- Fensteranordnungen.
- Monitorprofile.
- Installierte Desktopumgebungen.
- Headless-Konfiguration.
- Mobile Benutzeroberfläche.
- Netzwerkprofile.
- Drucker.
- Bluetooth-Geräte.
- Anwendungseinstellungen.
- KI-Assistenten.
- Installierte Betriebssystemfunktionen.

### 41.5 Lizenz- und Aktivierungsbackup

Sicherung rechtmäßig verfügbarer Lizenzinformationen und Wiederherstellungsdaten.

Dieses Backup dient der ordnungsgemäßen Reaktivierung lizenzpflichtiger Betriebssysteme und Anwendungen.

### 41.6 Architekturunabhängiges Migrationsbackup

Erstellung eines portablen Backups, das nicht von der Prozessorarchitektur des ursprünglichen Geräts abhängig ist.

Dieses Backup enthält insbesondere persönliche Daten, Konfigurationen, Softwaremanifeste, Funktionsprofile und Wiederherstellungsinformationen.

Architekturspezifische Binärdateien werden getrennt behandelt.

## 42. Backup-Strategien

Unterstütze folgende Sicherungsverfahren:

- Vollbackup.
- Inkrementelles Backup.
- Differenzielles Backup.
- Dateibasiertes Backup.
- Blockbasiertes Backup.
- Snapshot-basiertes Backup.
- Verschlüsseltes Backup.
- Komprimiertes Backup.
- Dedupliziertes Backup.
- Automatisches Backup.
- Manuelles Backup.
- Offline-Backup.
- Netzwerkbackup.
- Optionales Cloud-Backup.

Unterstütze unterschiedliche Aufbewahrungsrichtlinien:

- Tägliche Sicherungen.
- Wöchentliche Sicherungen.
- Monatliche Sicherungen.
- Jährliche Sicherungen.
- Dauerhaft geschützte Wiederherstellungspunkte.
- Sicherungen vor Hardwaremigrationen.

Berücksichtige die 3-2-1-Backup-Strategie:

- Drei Kopien wichtiger Daten.
- Zwei unterschiedliche Speichermedien.
- Mindestens eine räumlich getrennte Sicherung.

Snapshots auf demselben Datenträger dürfen nicht als vollständiger Ersatz für unabhängige Backups behandelt werden.

## 43. Verpflichtendes Backup vor Hardwaremigrationen

Vor jeder geplanten Hardwaremigration muss das System einen kontrollierten Sicherungsprozess anbieten.

Bei einer architekturübergreifenden Migration ist ein erfolgreich geprüftes Migrationsbackup verpflichtend.

Der Ablauf umfasst:

1. Analyse des Quellsystems.
2. Erfassung des Hardwareprofils.
3. Erfassung der installierten Betriebssystemfunktionen.
4. Erfassung der installierten Programme.
5. Erfassung persönlicher Daten.
6. Erfassung der Systemkonfigurationen.
7. Erfassung rechtmäßig verfügbarer Lizenzinformationen.
8. Prüfung des benötigten Speicherplatzes.
9. Erstellung eines Wiederherstellungspunkts.
10. Erstellung eines unabhängigen Backups.
11. Erstellung eines architekturunabhängigen Migrationspakets.
12. Prüfung der Backup-Integrität.
13. Prüfung der Wiederherstellbarkeit.
14. Erstellung eines Migrationsprotokolls.
15. Freigabe zur Hardwaremigration.

Die ursprünglichen Daten dürfen erst nach erfolgreicher Wiederherstellung und ausdrücklicher Benutzerbestätigung entfernt werden.

Ein Backup auf demselben Datenträger, der anschließend überschrieben werden soll, ist nicht ausreichend.

## 44. Universal License & Activation Manager

Entwickle eine zentrale Lizenz- und Aktivierungsverwaltung.

Interner Arbeitsname:

**Universal License & Activation Manager – ULAM**

Diese Komponente soll lizenzpflichtige Betriebssysteme, Anwendungen und Zusatzfunktionen verwalten können.

Berücksichtige:

- Produktschlüssel.
- Seriennummern.
- Lizenzdateien.
- Digitale Lizenzen.
- Kontogebundene Lizenzen.
- Hardwaregebundene Lizenzen.
- OEM-Lizenzen.
- Retail-Lizenzen.
- Volumenlizenzen.
- Abonnements.
- Zeitlich begrenzte Lizenzen.
- Open-Source-Lizenzen.
- Kostenlose Softwarelizenzen.
- Gerätegebundene Aktivierungen.
- Benutzergebundene Aktivierungen.
- Netzwerk- und Lizenzserver.

Die Lizenzverwaltung muss zwischen einer vorhandenen Lizenz, einer gespeicherten Lizenzinformation und einer tatsächlich gültigen Aktivierung unterscheiden.

## 45. Lizenzinventar

Erstelle ein verschlüsseltes Lizenzinventar.

Für jedes lizenzierte Produkt sollen, soweit rechtmäßig verfügbar, folgende Informationen gespeichert werden können:

- Hersteller.
- Produktname.
- Produktversion.
- Edition.
- Lizenztyp.
- Produktschlüssel oder sicherer Verweis auf den Produktschlüssel.
- Kaufdatum.
- Lizenznachweis.
- Aktivierungsstatus.
- Ablaufdatum.
- Zugehöriges Benutzerkonto.
- Zugehöriges Gerät.
- Anzahl zulässiger Aktivierungen.
- Übertragbarkeit.
- Hardwarebindung.
- Online-Aktivierung erforderlich.
- Offline-Aktivierung möglich.
- Deaktivierung vor Migration erforderlich.
- Offizielle Aktivierungs- und Support-Websites.
- Zeitpunkt der letzten Lizenzprüfung.

Unbekannte Lizenzbedingungen sind als unbekannt zu kennzeichnen.

Produktschlüssel dürfen nicht unverschlüsselt in Protokollen, öffentlichen Exporten oder Git-Repositories gespeichert werden.

## 46. Unterstützung bestehender Betriebssystemlizenzen

Die Backup- und Recovery-Umgebung soll auch vorhandene Betriebssysteminstallationen anderer Hersteller erkennen können.

Berücksichtige insbesondere:

- Windows 10.
- Windows 11.
- Windows Server.
- Ältere Windows-Versionen.
- Kommerzielle Linux-Distributionen.
- Lizenzpflichtige Unix-Systeme.
- Android-Geräte mit herstellerspezifischen Lizenz- und Sicherheitsmechanismen.
- macOS auf dafür zugelassener Hardware.

Bei Windows sind insbesondere folgende Lizenz- und Aktivierungsverfahren zu berücksichtigen:

- Retail-Produktschlüssel.
- OEM-Produktschlüssel.
- In UEFI beziehungsweise Firmware hinterlegte Produktschlüssel.
- Digitale Aktivierung.
- Microsoft-Konto-gebundene Lizenzen.
- Volumenaktivierung.
- MAK.
- KMS in rechtmäßig autorisierten Unternehmensumgebungen.

Das System soll rechtmäßig auslesbare Lizenzinformationen erfassen und dem Benutzer bei der offiziellen Wiederherstellung oder Reaktivierung helfen.

Die Lizenzbedingungen des jeweiligen Herstellers sind verbindlich.

Eine gespeicherte Aktivierungsinformation darf nicht als Garantie für eine erfolgreiche Reaktivierung auf anderer Hardware behandelt werden.

Keine Umgehung von Aktivierungsservern, Hardwarebindungen oder Lizenzbeschränkungen.

## 47. Lizenzkonzept für das eigene GODy-Betriebssystem

Das eigene Betriebssystem soll grundsätzlich unabhängig von einer verpflichtenden hardwaregebundenen Produktaktivierung betrieben werden können.

Ziel ist eine möglichst hohe Portabilität zwischen unterstützten Geräten.

Unterscheide zwischen:

- Frei nutzbarem Betriebssystemkern.
- Quelloffenen Systemkomponenten.
- Quelloffenen Desktopkomponenten.
- Optionalen kommerziellen Anwendungen.
- Lizenzpflichtigen Treibern.
- Lizenzpflichtigen Multimedia-Komponenten.
- Optionalen kommerziellen Erweiterungen.
- Optionalen Cloud-Diensten.
- Lizenzpflichtigen KI-Modellen und KI-Diensten.

Falls später ein eigenes Lizenzsystem benötigt wird, soll dieses modular nachinstallierbar sein.

Mögliche Lizenzmodelle:

- Benutzergebundene Lizenz.
- Gerätegebundene Lizenz.
- Organisationslizenz.
- Mehrgerätelizenz.
- Offline-Lizenz.
- Übertragbare Lizenz.
- Zeitlich begrenzte Lizenz.
- Dauerlizenz.

Die grundlegenden Boot-, Backup-, Recovery- und Datenrettungsfunktionen des eigenen Betriebssystems dürfen nicht durch einen ausgefallenen Aktivierungsserver blockiert werden.

Die tatsächlichen Softwarelizenzen aller eingebundenen Komponenten sind zu beachten.

## 48. Lizenzmigration und Reaktivierung

Bei einem Hardwarewechsel soll der License & Activation Manager folgende Aufgaben übernehmen:

1. Vorhandene Lizenzen identifizieren.
2. Lizenztypen bestimmen.
3. Übertragbarkeit prüfen.
4. Hardwarebindungen erkennen.
5. Erforderliche Deaktivierungen anzeigen.
6. Lizenznachweise sichern.
7. Produktschlüssel verschlüsselt sichern.
8. Nicht übertragbare Lizenzen kennzeichnen.
9. Zielgerät erfassen.
10. Unterstützte Aktivierungsverfahren bestimmen.
11. Offizielle Reaktivierungsverfahren anbieten.
12. Benutzerbestätigung einholen.
13. Aktivierungsstatus nach der Migration überprüfen.
14. Migrationsprotokoll erstellen.

Die Deaktivierung auf dem ursprünglichen Gerät darf nur erfolgen, wenn dies erforderlich, autorisiert und vom Benutzer bestätigt ist.

Wenn eine Lizenz nicht übertragen werden kann, soll das System folgende Möglichkeiten anbieten:

- Offizielle Lizenzübertragung.
- Kontakt zum Hersteller.
- Verwendung einer vorhandenen zusätzlichen Lizenz.
- Erwerb einer neuen Lizenz nach ausdrücklicher Zustimmung.
- Verwendung einer kostenlosen oder quelloffenen Alternative.
- Deaktivierung der betroffenen Anwendung.

Keine automatischen Käufe oder kostenpflichtigen Lizenzabschlüsse.

## 49. Sichere Verwaltung von TPM, Secure Boot und Verschlüsselung

Berücksichtige insbesondere hardwaregebundene Sicherheitsmechanismen:

- TPM 1.2.
- TPM 2.0.
- Firmware TPM.
- Intel PTT.
- AMD fTPM.
- ARM TrustZone.
- Secure Elements.
- Secure Boot.
- BitLocker.
- LUKS.
- dm-crypt.
- FileVault.
- FIDO2.
- Hardwaregebundene Zertifikate.
- SSH-Schlüssel.
- Passkeys.
- VPN-Zertifikate.
- Anwendungsschlüssel.

Vor einer Migration muss geprüft werden, ob die Wiederherstellung auf dem Zielgerät möglich ist.

Erforderliche Wiederherstellungsschlüssel sind rechtzeitig und verschlüsselt zu sichern.

Nicht exportierbare TPM-Schlüssel, Passkeys und andere hardwaregebundene Geheimnisse dürfen nicht durch unsichere Verfahren kopiert oder extrahiert werden.

Stattdessen sind offizielle Verfahren zur Wiederherstellung, erneuten Registrierung oder Schlüsselneuerstellung vorzusehen.

Sicherheitsmechanismen dürfen nicht automatisch deaktiviert werden, um eine Migration zu erzwingen.

## 50. Universal Migration Package

Entwickle ein standardisiertes, versioniertes und verschlüsselbares Migrationsformat.

Interner Arbeitsname:

**Universal Migration Package – UMP**

Das Migrationspaket soll auf unterschiedlichen unterstützten Architekturen verarbeitet werden können.

Vorgeschlagene Struktur:

```
migration-package/
├── manifest.json
├── source-system.json
├── hardware-profile.json
├── installed-packages.json
├── installed-features.json
├── desktop-profiles/
├── mobile-profiles/
├── headless-profiles/
├── system-configuration/
├── user-profiles/
├── user-data/
├── application-data/
├── ai-configuration/
├── license-metadata/
├── encrypted-credentials/
├── recovery-information/
├── architecture-specific/
├── checksums.sha256
└── migration-report.json
```

Die Struktur ist als Ausgangspunkt zu verstehen und an die bestehende Projektarchitektur anzupassen.

Geheime Lizenzinformationen und Zugangsdaten müssen getrennt verschlüsselt werden.

Das Migrationsformat soll auch ohne Zugriff auf das ursprüngliche Gerät wiederherstellbar sein.

## 51. Architekturübergreifende Wiederherstellung

Bei der Wiederherstellung auf einem Gerät mit anderer Prozessorarchitektur soll nicht das inkompatible ursprüngliche Betriebssystemimage ungeprüft übernommen werden.

Stattdessen soll folgender Prozess durchgeführt werden:

1. Zielhardware erkennen.
2. Zielarchitektur bestimmen.
3. Passendes GODy-Basissystem bereitstellen.
4. Passenden Kernel installieren.
5. Passenden Bootloader installieren.
6. Firmware und Treiber installieren.
7. Migrationspaket überprüfen.
8. Persönliche Daten wiederherstellen.
9. Benutzerkonten wiederherstellen.
10. Unterstützte Systemfunktionen nachinstallieren.
11. Anwendungen in passenden Architekturversionen installieren.
12. Anwendungskonfigurationen wiederherstellen.
13. Persönliche Desktopkonfigurationen wiederherstellen.
14. Lizenzinformationen importieren.
15. Erforderliche Reaktivierungen durchführen.
16. Hardwaregebundene Schlüssel neu registrieren.
17. Sicherheitsfunktionen überprüfen.
18. Systemintegrität prüfen.
19. Kontrollierten Systemstart durchführen.
20. Neuen Wiederherstellungspunkt erstellen.

Nicht kompatible Anwendungen sind gesondert aufzulisten.

Optional können geeignete Emulations- oder Kompatibilitätsschichten angeboten werden, sofern diese technisch sinnvoll, sicher und lizenzrechtlich zulässig sind.

## 52. Migration zwischen Desktop, Mobile und Headless

Das Migrationssystem soll auch zwischen unterschiedlichen Geräteklassen unterscheiden.

Beispiele:

- Intel Core i9 zu AMD Ryzen.
- AMD Ryzen zu Raspberry Pi.
- Raspberry Pi zu Orange Pi.
- Desktop-PC zu ARM-Notebook.
- Notebook zu Tablet.
- Desktop-PC zu Smartphone.
- Smartphone zu Desktop-PC.
- Physischer Server zu virtueller Maschine.
- Virtuelle Maschine zu physischem Computer.
- GODy Desktop zu Headless Server.

Bei einem Wechsel zu einem ressourcenschwächeren Gerät sollen nicht automatisch sämtliche bisher installierten Programme übernommen werden.

Das System soll zunächst ein geeignetes Zielprofil erstellen.

Nicht installierte Funktionen bleiben im persönlichen Funktionsmanifest erhalten und können später auf geeigneter Hardware erneut installiert werden.

Ein Wechsel zurück zu einem leistungsfähigeren Gerät soll die Wiederherstellung der ursprünglichen Desktop- und Funktionskonfiguration ermöglichen.

## 53. Universal Personal System Passport

Entwickle optional einen portablen persönlichen Systempass.

Interner Arbeitsname:

**Universal Personal System Passport – UPSP**

Der Systempass soll als geräteunabhängige Beschreibung der persönlichen Betriebssystemumgebung dienen.

Er enthält:

- Persönliches Benutzerprofil.
- Bevorzugte Sprache.
- Regionale Einstellungen.
- Barrierefreiheitseinstellungen.
- Desktoppräferenzen.
- GODy-Theme.
- Bevorzugte Anwendungen.
- Installierte Funktionsprofile.
- Persönliche Dateistruktur.
- KI-Assistenten-Konfiguration.
- Modellanbieter-Konfigurationen.
- Netzwerkprofile.
- Lizenzreferenzen.
- Verweise auf verschlüsselte Zugangsdaten.
- Backup-Referenzen.
- Wiederherstellungsinformationen.

Der Systempass soll auf einem USB-Stick, einer externen SSD, einer SD-Karte, einem NAS oder einem anderen geeigneten Speicher abgelegt werden können.

Eine optionale Synchronisierung zwischen mehreren Geräten ist vorzusehen.

Es muss möglich sein, dieselbe persönliche Systemumgebung auf mehreren Geräten zu verwenden, ohne auf jedem Gerät sämtliche Programme installieren zu müssen.

Lizenzbeschränkungen und gerätespezifische Sicherheitsanforderungen bleiben bestehen.

## 54. Backup-Speicher und externe Sicherungsmedien

Unterstütze folgende Sicherungsziele:

- Interne Festplatten.
- Separate Partitionen.
- Externe Festplatten.
- Externe SSDs.
- USB-Sticks.
- SD-Karten.
- NAS-Systeme.
- SMB-Freigaben.
- NFS-Freigaben.
- SFTP.
- WebDAV.
- S3-kompatible Objektspeicher.
- Optische Datenträger.
- Optional verschlüsselte Cloud-Speicher.

Unterstütze die Aufteilung großer Sicherungen auf mehrere Datenträger.

Beispielsweise:

- Mehrere DVDs.
- Mehrere Blu-ray-Datenträger.
- Mehrere USB-Speicher.
- Mehrere externe Festplatten.

Bei mehrteiligen Sicherungen müssen Reihenfolge, Vollständigkeit und Integrität überprüfbar sein.

## 55. Backup-Integrität und Wiederherstellungstests

Ein erfolgreich abgeschlossener Backup-Vorgang darf nicht automatisch als erfolgreich wiederherstellbares Backup betrachtet werden.

Implementiere:

- SHA-256-Prüfsummen.
- Signierte Backup-Manifeste.
- Vollständigkeitsprüfung.
- Dateisystemprüfung.
- Prüfung verschlüsselter Archive.
- Prüfung der benötigten Wiederherstellungsschlüssel.
- Stichprobenartige Dateiwiederherstellung.
- Vollständige Testwiederherstellung.
- Teststart in virtuellen Maschinen.
- Architekturbezogene Kompatibilitätsprüfung.
- Lizenzkompatibilitätsprüfung.
- Regelmäßige Backup-Integritätskontrolle.

Kennzeichne den Backup-Status eindeutig:

- Erstellt.
- Unvollständig.
- Integrität geprüft.
- Teilweise wiederhergestellt.
- Vollständig wiederhergestellt.
- Virtuell gestartet.
- Auf realer Hardware gestartet.
- Beschädigt.
- Nicht wiederherstellbar.

## 56. Integration in das Notfall- und Recovery-System

Das Universal Emergency Rescue OS muss sämtliche grundlegenden Backup- und Migrationsfunktionen unabhängig vom installierten Hauptbetriebssystem bereitstellen.

Dazu gehören:

- Backup eines nicht mehr startfähigen Betriebssystems.
- Sicherung persönlicher Daten.
- Erfassung verfügbarer Lizenzinformationen.
- Wiederherstellung eines Systemimages.
- Wiederherstellung einzelner Dateien.
- Erstellung eines Migrationspakets.
- Hardwareanalyse.
- Vorbereitung eines neuen Zielsystems.
- Wiederherstellung auf einem anderen Datenträger.
- Wiederherstellung auf kompatibler Hardware.
- Architekturübergreifende Migration.
- Reparatur von Bootloadern.
- Wiederherstellung von Systemkonfigurationen.
- Unterstützung offizieller Reaktivierungsverfahren.

Die Recovery-Umgebung muss auch ohne funktionierenden Desktop, Internetverbindung oder KI-Assistenten verwendbar sein.

Bei verschlüsselten Datenträgern sind die rechtmäßigen Wiederherstellungsschlüssel erforderlich.

## 57. Quelloffene Referenzprojekte

Untersuche folgende Projekte hinsichtlich ihrer Eignung:

### Backup und Deduplizierung

- [https://github.com/borgbackup/borg](https://github.com/borgbackup/borg)
- [https://github.com/restic/restic](https://github.com/restic/restic)
- [https://github.com/kopia/kopia](https://github.com/kopia/kopia)
- [https://github.com/bareos/bareos](https://github.com/bareos/bareos)
- [https://github.com/uroni/urbackup_backend](https://github.com/uroni/urbackup_backend)
- [https://github.com/duplicati/duplicati](https://github.com/duplicati/duplicati)
- [https://github.com/bit-team/backintime](https://github.com/bit-team/backintime)

### Datenträgerimages und Wiederherstellung

- [https://github.com/rescuezilla/rescuezilla](https://github.com/rescuezilla/rescuezilla)
- [https://github.com/stevenshiau/clonezilla](https://github.com/stevenshiau/clonezilla)
- [https://github.com/Thomas-Tsai/partclone](https://github.com/Thomas-Tsai/partclone)
- [https://github.com/openSUSE/snapper](https://github.com/openSUSE/snapper)
- [https://github.com/linuxmint/timeshift](https://github.com/linuxmint/timeshift)

### Datenübertragung und Synchronisierung

- [https://github.com/RsyncProject/rsync](https://github.com/RsyncProject/rsync)
- [https://github.com/rclone/rclone](https://github.com/rclone/rclone)
- [https://github.com/syncthing/syncthing](https://github.com/syncthing/syncthing)

### Verschlüsselung und Schlüsselverwaltung

- [https://github.com/mbroz/cryptsetup](https://github.com/mbroz/cryptsetup)
- [https://github.com/FiloSottile/age](https://github.com/FiloSottile/age)
- [https://github.com/tpm2-software/tpm2-tools](https://github.com/tpm2-software/tpm2-tools)
- [https://github.com/keepassxreboot/keepassxc](https://github.com/keepassxreboot/keepassxc)

### Softwareinventarisierung und Lizenzinformationen

- [https://github.com/anchore/syft](https://github.com/anchore/syft)
- [https://github.com/aboutcode-org/scancode-toolkit](https://github.com/aboutcode-org/scancode-toolkit)
- [https://github.com/oss-review-toolkit/ort](https://github.com/oss-review-toolkit/ort)
- [https://github.com/fossology/fossology](https://github.com/fossology/fossology)
- [https://github.com/spdx](https://github.com/spdx)

Prüfe die tatsächliche Eignung, Aktualität, Lizenz und Kompatibilität dieser Projekte.

Softwareinventarisierung und Open-Source-Lizenzanalyse sind nicht mit der Verwaltung kommerzieller Produktaktivierungen gleichzusetzen.

Verwende geeignete vorhandene Komponenten, anstatt sämtliche Backup- und Verschlüsselungsverfahren selbst neu zu entwickeln.

## 58. Erweiterung der Systemsteuerung

Ergänze die zentrale Systemsteuerung um folgende Bereiche:

### Backup und Wiederherstellung

- Neues Backup erstellen.
- Vollständiges Systembackup.
- Persönliches Datenbackup.
- Konfigurationsbackup.
- Lizenzbackup.
- Automatische Sicherungen.
- Backup-Speicher verwalten.
- Backup-Integrität prüfen.
- Dateien wiederherstellen.
- Betriebssystem wiederherstellen.

### Hardwaremigration

- Neues Zielgerät vorbereiten.
- Hardwareprofile vergleichen.
- Migrationsbackup erstellen.
- Architekturkompatibilität prüfen.
- Migrationspaket exportieren.
- Migrationspaket importieren.
- Persönliche Systemumgebung wiederherstellen.
- Migration testen.

### Lizenzen und Aktivierung

- Lizenzinventar.
- Produktschlüssel verwalten.
- Lizenzstatus anzeigen.
- Lizenznachweise verwalten.
- Lizenzübertragbarkeit prüfen.
- Geräteaktivierungen verwalten.
- Offizielle Reaktivierung.
- Abonnements und Ablaufdaten.
- Nicht übertragbare Lizenzen.
- Open-Source-Lizenzübersicht.

### Persönlicher Systempass

- Systempass erstellen.
- Systempass exportieren.
- Systempass importieren.
- Geräteprofile verwalten.
- Persönliche Einstellungen synchronisieren.
- Funktionsprofile wiederherstellen.

Sämtliche Funktionen sollen auch über geeignete CLI- und Headless-Schnittstellen verwaltbar sein.

## 59. Migration Wizard

Entwickle einen grafischen und textbasierten Migrationsassistenten.

Der Benutzer soll zwischen folgenden Aufgaben wählen können:

- Auf einen neuen Computer umziehen.
- Auf ein anderes Mainboard umziehen.
- Von Intel zu AMD wechseln.
- Von AMD zu Intel wechseln.
- Von x86-64 zu ARM wechseln.
- Von ARM zu x86-64 wechseln.
- Auf einen Raspberry Pi umziehen.
- Auf einen Orange Pi umziehen.
- Auf ein Smartphone oder Tablet umziehen.
- In eine virtuelle Maschine umziehen.
- Auf eine neue Festplatte umziehen.
- Ein beschädigtes System wiederherstellen.
- Nur persönliche Daten übertragen.
- Nur persönliche Einstellungen übertragen.
- Nur ausgewählte Anwendungen übertragen.
- Ein vollständiges portables Betriebssystem erstellen.

Vor der Ausführung soll eine Zusammenfassung angezeigt werden:

- Quellgerät.
- Zielgerät.
- Quellarchitektur.
- Zielarchitektur.
- Verfügbare Backups.
- Speicherbedarf.
- Kompatible Anwendungen.
- Nicht kompatible Anwendungen.
- Übertragbare Lizenzen.
- Nicht übertragbare Lizenzen.
- Erforderliche Reaktivierungen.
- Erforderliche Wiederherstellungsschlüssel.
- Fehlende Treiber.
- Bekannte Risiken.
- Vorgesehene Wiederherstellungsschritte.

Die Migration darf erst nach Prüfung und Benutzerbestätigung beginnen.

## 60. Verbindliche Sicherheitsanforderungen

Für sämtliche Backup-, Lizenz- und Migrationsfunktionen gelten folgende Anforderungen:

- Keine Speicherung von Produktschlüsseln im Klartext.
- Keine Speicherung von Passwörtern im Klartext.
- Keine Weitergabe privater Schlüssel an KI-Dienste.
- Keine automatische Veröffentlichung persönlicher Backups.
- Keine Umgehung von Aktivierungsverfahren.
- Keine unrechtmäßige Vervielfältigung kommerzieller Lizenzen.
- Keine automatische Deaktivierung von TPM oder Secure Boot.
- Keine Umgehung verschlüsselter Datenträger.
- Keine ungeprüfte Übernahme inkompatibler Treiber.
- Keine ungeprüfte Übernahme gerätegebundener Sicherheitsinformationen.
- Keine automatische Löschung des Quellsystems.
- Keine automatische Überschreibung produktiver Datenträger.
- Keine kostenpflichtigen Lizenzkäufe ohne ausdrückliche Genehmigung.
- Keine Migration ohne Integritätsprüfung.
- Keine Verpflichtung zur Verwendung externer Cloud-Dienste.

Bei der Erstellung öffentlich weitergegebener ISO- und Recovery-Images sind persönliche Daten, Produktschlüssel, Aktivierungstoken, API-Keys und private Zertifikate auszuschließen.

Private, verschlüsselte Wiederherstellungsimages sind davon getrennt zu verwalten.

## 61. Integration in die bestehende Projektstruktur

Erweitere die vorhandene Projektstruktur um geeignete Module.

Vorgeschlagene Verzeichnisse:

- backup/
- backup/full/
- backup/incremental/
- backup/encryption/
- backup/verification/
- backup/storage-adapters/
- restore/
- migration/
- migration/architecture-adapters/
- migration/device-adapters/
- migration/package-format/
- migration/wizard/
- licensing/
- licensing/inventory/
- licensing/activation/
- licensing/transfer/
- licensing/provider-adapters/
- credentials/
- security/tpm/
- security/secure-boot/
- personal-system-passport/
- recovery/backup/
- recovery/migration/
- recovery/licensing/
- control-center/backup/
- control-center/migration/
- control-center/licensing/
- tests/backup/
- tests/restore/
- tests/migration/
- tests/licensing/

Vermeide redundante Komponenten und passe die Struktur an die bereits vorhandene Architektur an.

## 62. Automatisierte Tests

Entwickle automatisierte Tests für:

- Vollbackup.
- Inkrementelles Backup.
- Verschlüsseltes Backup.
- Beschädigte Backup-Dateien.
- Fehlende Backup-Teile.
- Fehlende Wiederherstellungsschlüssel.
- Wiederherstellung auf identischer Hardware.
- Wiederherstellung auf abweichender Hardware.
- Intel-AMD-Migration.
- x86-ARM-Migration.
- ARM-x86-Migration.
- Raspberry-Pi-Migration.
- Orange-Pi-Migration.
- Mobile Migration.
- Desktop-Headless-Migration.
- Wiederherstellung persönlicher Einstellungen.
- Lizenzinventarisierung.
- Erkennung nicht übertragbarer Lizenzen.
- Erkennung hardwaregebundener Schlüssel.
- Schutz vertraulicher Informationen.
- Abgebrochene Migration.
- Fehlgeschlagene Wiederherstellung.
- Rollback.
- Erhalt des Quellsystems.
- Offline-Wiederherstellung.

Verwende ausschließlich Testlizenzen, Mock-Daten und autorisierte Testsysteme.

Keine automatisierten Aktivierungsvorgänge mit realen Produktschlüsseln ohne ausdrückliche Freigabe.

## 63. Erweiterter Zielzustand

Das Betriebssystem soll langfristig nicht ausschließlich an einen bestimmten Computer gebunden sein.

Der Benutzer soll seine persönliche Betriebssystemumgebung einschließlich seiner Daten, Anwendungen, Desktopkonfigurationen, Funktionsprofile und rechtmäßig übertragbaren Lizenzen sichern und auf einem anderen unterstützten Gerät wiederherstellen können.

Bei einem Wechsel von einem Intel Core i9 auf einen AMD Ryzen soll eine weitgehend automatisierte Hardwareanpassung möglich sein.

Bei einem Wechsel von einem AMD Ryzen auf einen Raspberry Pi, Orange Pi oder ein ARM-basiertes Smartphone soll eine architekturübergreifende Migration durchgeführt werden.

Hierbei wird ein zur Zielhardware passendes Basissystem bereitgestellt und anschließend die persönliche Umgebung aus dem Migrationsbackup wiederhergestellt.

Nicht kompatible Funktionen bleiben im persönlichen Systempass gespeichert und können später auf geeigneter Hardware erneut installiert werden.

Lizenzpflichtige Anwendungen werden ausschließlich über die offiziell zulässigen Aktivierungsverfahren reaktiviert.

Das ursprüngliche Betriebssystem bleibt bis zum erfolgreichen Abschluss der Migration erhalten.

Backup, Wiederherstellung, Lizenzverwaltung, Hardwaremigration, Self-Healing, Recovery, Live-Modus, RAM-Betrieb und ISO Image Studio bilden eine zusammenhängende Systemarchitektur.

Analysiere zunächst den vorhandenen Quellcode und die bisherigen Entwicklungsaufträge. Ergänze die Architektur, ROADMAP.md, AGENTS.md und die technische Dokumentation um diese Anforderungen.

Plane die Implementierung in nachvollziehbaren Entwicklungsphasen. Erstelle zunächst isolierte Prototypen und automatisierte Tests.

Verändere keine produktiven Datenträger, Bootloader, Verschlüsselungsschlüssel oder Lizenzaktivierungen ohne ausdrückliche Freigabe.

## **64. Wie die Hardwaremigration später funktionieren soll**

Geplanter Migrationsprozess. Die tatsächliche Wiederherstellbarkeit hängt von Hardware, Treibern, Verschlüsselung und Lizenzbedingungen ab.

## **65. Unterschiede bei einem Hardwarewechsel**

| Migration                    | Vollständiges Systemimage direkt verwendbar? | Empfohlenes Verfahren                        |
| ---------------------------- | -------------------------------------------- | -------------------------------------------- |
| Intel i9 → Intel i7          | Häufig möglich                               | Backup und Self-Healing                      |
| Intel i9 → AMD Ryzen         | Unter Umständen                              | Systemrestore und Treiberanpassung           |
| AMD Ryzen → AMD Threadripper | Häufig möglich                               | Backup und Hardwareanpassung                 |
| Raspberry Pi 4 → Pi 5        | Bedingt                                      | Kernel- und Firmwareanpassung                |
| Raspberry Pi → Orange Pi     | Meist nicht unverändert                      | Gerätespezifisches Basissystem und Migration |
| Intel i9 → Raspberry Pi      | Nein                                         | Architekturübergreifende Migration           |
| AMD Ryzen → Smartphone       | Nein                                         | Mobile Edition und Datenimport               |
| Smartphone → Notebook        | Nein, nicht allgemein                        | Basissystem und Profilwiederherstellung      |
| PC → Virtuelle Maschine      | Häufig möglich                               | P2V-Migration                                |
| Virtuelle Maschine → PC      | Bedingt                                      | V2P-Migration                                |

## **66. Zusammenspiel der neuen Systemkomponenten**

**Universal Backup & Migration Manager**

UBMM – Sichert Betriebssystem, Anwendungen und persönliche Daten.

**Universal License & Activation Manager**

ULAM – Verwaltet Produktschlüssel, Lizenznachweise und zulässige Aktivierungen.

**Universal Migration Package**

UMP – Transportiert die persönliche Systemumgebung zwischen Architekturen.

**Universal Personal System Passport**

UPSP – Bewahrt die persönlichen Einstellungen unabhängig vom Gerät.

**Universal System Checkpoint Manager**

USCM – Ermöglicht die Rückkehr zu einem vorherigen Systemzustand.

**Universal Hardware Migration & Self-Healing Engine**

UHMSE – Passt das Betriebssystem an die neue Hardware an.

**Universal Recovery Environment**

URE – Stellt die Wiederherstellung auch bei einem nicht startfähigen System sicher.

**Universal OS Image Studio**

UOIS – Erstellt getestete Installations-, Live- und Recovery-Images.

## **67. Besonders wichtig: Der persönliche Systempass**

Der persönliche Systempass wäre langfristig eine der wichtigsten Erweiterungen unseres Betriebssystems.

Stell dir beispielsweise vor, du verwendest folgende Geräte:


**Intel i9 / AMD Ryzen**

Vollständiger GODy Desktop, KI, Multimedia und Entwicklung.


**Raspberry Pi**

Minimales Betriebssystem, Headless oder Lightweight Desktop.


**Orange Pi**

ARM-System mit ausgewählten Desktop- und Serverfunktionen.


**Handy und Tablet**

Mobile GODy-Oberfläche mit Touchbedienung.

Alle Geräte könnten auf dieselbe persönliche Systemkonfiguration zurückgreifen, würden jedoch jeweils nur die Programme und Systemkomponenten installieren, die sie tatsächlich benötigen und unterstützen.

Damit wäre nicht mehr die einzelne Betriebssysteminstallation der Mittelpunkt, sondern deine **portable persönliche Betriebssystemumgebung**.

Ein Raspberry Pi müsste beispielsweise nicht sämtliche Programme deiner KI-Workstation installieren. Er würde aber weiterhin wissen, welche Programme zu deinem persönlichen Systemprofil gehören. Wechselst du später wieder auf einen leistungsfähigen AMD-Ryzen- oder Intel-i9-PC, könnten die fehlenden kompatiblen Funktionen erneut installiert werden.

**Technische Einschränkung:** Die neuen Modulnamen und das Migrationsformat sind Architekturvorschläge. Die verlinkten Open-Source-Projekte wurden nicht erneut live geprüft. Insbesondere die Wiederherstellung kommerzieller Produktaktivierungen und die Unterstützung mobiler Geräte müssen anhand der jeweiligen Herstellerbedingungen und tatsächlichen Hardwarekompatibilität implementiert und getestet werden.
