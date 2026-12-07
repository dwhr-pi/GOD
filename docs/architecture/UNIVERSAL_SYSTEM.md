# Universelle GOD-Systemplattform

**Stand** 2026-12-07 · Konzept und Bestandsaufnahme · keine Freigabe für Zielgeräte

Die Erweiterungsaufträge §§1–39 und §§40–58 gehören zu IDEA-0005 und IDEA-0006.
Das bestehende Alpha-Referenzsystem bleibt die Ausgangsbasis. Die folgenden
Schnittstellen sind Entwurfsentscheidungen. Die Nachweisanforderungen stehen
im Testplan und in der Hardwarematrix.

## Bestand und Wiederverwendung

| Bereich | Vorhanden | Nächster Nachweis |
| --- | --- | --- |
| Boot, Erkennung und Profile | Mini-GOD mit acht Detektoren, Boot- und Storage-Planer, Hardwareprofil | Bootfähiges Image auf konkreter Maschine, Treiber und Board-Firmware. |
| Basissystem und Funktionen | Modulmanager mit Abhängigkeiten, AppStore-Planung, Installer und Release-Engine | Einzelne Funktion trocken planen, nachinstallieren, auf Fehler zurückrollen und deinstallieren. |
| Desktop und Headless | Control Center, Appearance, LiveDesktop, Liquid Black Gold, Headless-Manager und xRDP-Target | Nativer Sitzungswechsel, Greeter, Offline-Headless-Betrieb und xRDP nach echtem Upgrade. |
| Recovery | Recovery-Engine mit Diagnose, Plan, Freigabe und Test in temporären Staging-Bäumen | Von unabhängigem Medium booten und ein Backup auf einen neuen virtuellen Datenträger wiederherstellen. |
| Ausgabe und Distribution | Release-Engine mit ISO-Layout, Build-Kommando, Prüfsummen und reproduzierbarem Archivtest | Echte Multi-Arch-Images bauen, booten und gerätespezifisch abnehmen. |
| KI-Setup | Im lokalen Ultimate-Setup (`4e85ed5`) existieren Inventar-Export, getrennte verschlüsselte Zugangsdaten-Sicherung, Backup- und Restore-Test-Skripte, Modellkatalog und Qwen-Integration | Inventar- und Exitcode-Muster übernehmen. Externe Skripte und Zugangsdaten bleiben außerhalb des GOD-Core. Private Statusdateien waren für die Analyse nicht erforderlich. |

## Schichten und Verträge

1. **Hardware und Boot:** Ein versioniertes Hardwareprofil trägt Architektur,
   SoC, Board-Revision, Firmware, Bootverfahren, Kernel/DTB, Ressourcen und
   separat belegte Fähigkeiten. Ein BSP beschreibt exakt ein unterstütztes
   Board oder eine nachgewiesene Variantenfamilie.
2. **Minimal Core:** Boot, Storage, Offline-Paketbasis, Konfiguration,
   Diagnose, Recovery-Zugang und Schlüsselübergabe an native Dienste.
3. **Funktionsverwaltung:** Der geplante Feature Manager löst deklarative
   Modul- und Paketabhängigkeiten auf. Ein Plan zeigt Paketquellen, Herkunft,
   Lizenzklasse, Konflikte, Speicherbedarf, Schreibziele und Rollback.
   Distributionsadapter nutzen zunächst das Paketmanagement der Zielbasis.
   Offline-Caches brauchen signierte, gepinnte Quellen und passende ABI.
4. **Präsentation:** Desktop-, Touch-, Mobile- und Headless-Sitzungen verwenden
   gemeinsame Konfigurations- und Berechtigungsdienste. Ein Profilwechsel
   erzeugt eine Vorschau und erhält persönliche Einstellungen. Das
   Liquid-Black-Gold-Theme bleibt optional. Nativer Locker und Greeter
   sind eigene Adapter. Der Headless-Pfad muss ohne GUI bedienbar bleiben.
5. **Profile und Anwendungen:** Installierte und gewünschte Funktionen werden
   getrennt erfasst. Der UPSP beschreibt Präferenzen, Sprache, Barrierefreiheit,
   Datenstruktur und Funktionswünsche. Netzwerk, KI-Provider, Backups, Lizenzen
   und Zugangsdaten werden über getrennte, kontrollierte Referenzen eingebunden.
   Synchronisation ist optional.

| Profil | Abhängigkeiten und Umfang |
| --- | --- |
| Minimal Core | Hardwareprofil, Bootadapter, Paketbasis, Recovery-Zugang. |
| Headless Server | Core, CLI, optionale Netzwerkdienste mit expliziter Aktivierung. |
| GODy Desktop / Lightweight | Core, native Sitzung, Login/Locker und Darstellung. Animation und KI optional. |
| Mobile / Workstation | Core, passendes BSP, Eingabe- und Energieadapter. Touch/Rotation bzw. Ressourcenprofile. |
| Recovery / Live / Custom | Core, eigener Boot- und Imageplan, optionale Tools aus dem geprüften Katalog. |

## Backup, Migration und Lizenzen

UBMM unterscheidet Datenträger-, System-, Daten-, Konfigurations-, Lizenz- und
Migrationsbackups. Ein lokaler Snapshot hilft beim Rollback. Die Freigabe für
eine Migration mit Schreibzugriff erfordert zusätzlich ein unabhängiges Backup.
Bei einer architekturübergreifenden Migration ist außerdem ein geprüftes
Migrationspaket mit Wiederherstellungstest Voraussetzung. Vorher prüft der
Plan Zielmedium, Platz, Mounts, Bootverfahren, Schlüsselverfügbarkeit und
Fähigkeiten. Erst nach geprüfter Wiederherstellung und ausdrücklicher
Bestätigung dürfen Quelldaten entfernt werden.

| Artefakt | Vorgesehener Inhalt und Abnahme |
| --- | --- |
| Checkpoint / Last Known Good | Konsistenter Zustand von Paketmanifest, Konfiguration und Bootzuordnung. Freigabestatus erst nach Gesundheitscheck aktualisieren. Rollback vor Freigabe auf einem Testabbild üben. |
| Unabhängiges Backup | Dateiliste, Integritätsnachweis und getrennte Schlüsselreferenzen. Voll-, inkrementelle, differenzielle und zeitgesteuerte Strategien je Adapter. 3-2-1 als Dokumentationsziel. |
| UMP | Versioniertes Manifest, Quelle/Ziel-Architektur, Hardware- und Funktionsinventar, portierbare Daten und Konfiguration, getrennte verschlüsselte Geheimnisse, relative Pfade, Prüfsummen und Migrationsbericht. Signatur und Schlüsselprüfung gehören zum späteren Importvertrag. |
| UPSP | Portable Präferenzen und Funktionswünsche. Auf dem Ziel nicht passende Funktionen bleiben im Profil und werden als ausgelassen gemeldet. |
| ULAM | Verschlüsseltes Inventar über Lizenznachweis, bekannte Übertragbarkeit, Bindung und zuletzt beobachtete Aktivierung. Unbekannte Werte bleiben unbekannt. Offizielle Wiederregistrierung/Reaktivierung erfordert bei Bedarf Nutzerfreigabe. |

GOD-Kern, Boot, Backup, Recovery und Datenrettung bleiben ohne verpflichtende
Aktivierung nutzbar. Fremdlizenzen und optionale kommerzielle Bausteine haben
eigene Richtlinien. ULAM umgeht keine Lizenzbindung; Produktschlüssel und
Konto- oder TPM-Geheimnisse gelangen weder in Git noch in Protokolle.
Nicht exportierbare Schlüssel werden über offizielle Verfahren neu
registriert. Secure Boot und Verschlüsselung bleiben Teil der Zielprüfung.

Für die erste Restore-Stufe sind unabhängige lokale Ziele und temporäre Bäume
vorgesehen. NAS/SMB/NFS, SFTP, WebDAV, S3, optional verschlüsselte Cloud und
mehrteilige Medien erhalten Adapter mit Integritäts- und Kapazitätsprüfung.
Optische Medien gelten erst nach Prüfung des Mediums und Rücklesen eines
Abbilds als geeignet. Status bleiben getrennt: erstellt, unvollständig,
integritätsgeprüft, teilweise/vollständig wiederhergestellt, virtuell oder
physisch gestartet, beschädigt und nicht wiederherstellbar.

## Recovery, Live, RAM und Image-Studio

URE startet unabhängig vom Hauptsystem. Selbstheilung folgt Diagnose → Plan →
Backup und Nachweis → Freigabe → begrenzte Änderung → Retest → Bericht.
Bei gleicher Architektur werden ABI, Bootkette und Treiber neu bewertet. Bei
Architekturwechsel installiert das Ziel seine eigenen Pakete, Kernel und
Bootloader; portable Daten und geprüfte Einstellungen werden importiert.

Das Notfallmedium ermöglicht zunächst Offline-Diagnose und lesende Rettung.
Schreibende Reparaturen laufen zuerst gegen Kopien. Für die spätere
Sicherheitsdiagnose sind signierte Werkzeuge und Quarantäne vorgesehen.
Live-Profile unterscheiden stateless, read-only, persistent, verschlüsselt,
Recovery, portablen Desktop und Headless. RAM-Betrieb wird nur bei
nachgewiesenem Platz angeboten; sonst folgt Teil-RAM- oder Live-Modus.

Image Studio plant Auswahl, isoliertes Staging, Konfiguration und Bereinigung
privater Daten, Vorabprüfung, VM-Test, Funktionsabnahme, Build, Image-Test und
Freigabe. Ausgabeformat folgt der Zielplattform. Virtuelle Datenträger,
USB/SSD/SD und optische Medien werden je Image separat verifiziert.
Ein reproduzierbares Tar-Archiv ist ein anderer Nachweis als ein bootfähiges ISO.

## Abhängigkeiten und Kandidaten

| Bedarf | Kandidat und Integrationsgrenze |
| --- | --- |
| Pakete und Offline-Spiegel | Ziel-Distribution und vorhandener Mini-GOD-Cache. Signatur und ABI vor Installation prüfen. |
| VM, Boot und Upgrade | QEMU oder vorhandenes VirtualBox für dedizierte Test-Images. Boards und Mobilfunk brauchen reale Zielhardware. [QEMU](https://www.qemu.org/docs/master/system/introduction.html) |
| Live und Image | Debian Live als Referenz für Live- und Persistenzkonfiguration. Release-Engine für Artefaktmetadaten und Hashes wiederverwenden. [Debian Live](https://live-team.pages.debian.net/live-manual/html/live-manual/index.en.html) |
| Unabhängiges Backup | Restic als erster Kandidat für Dateirepository, Integritätscheck und Restore. Die bestehende Inventarstruktur des KI-Setups bleibt eine separate Eingabe. [Restic](https://restic.readthedocs.io/en/stable/) |
| Rettung vom Datenträger | Blockkopie mit Protokoll und dedizierter Kopie. Werkzeuge wie GNU ddrescue werden erst in einem isolierten Image geprüft. |
| Sitzungen und KI | Bestehende Appearance-, LiveDesktop- und Headless-Schichten. Qwen/JARVIS optional mit lesendem Standard und getrenntem Änderungsplan. Kein Agent entscheidet über die Freigabe. |

Für die nächste Implementierungsphase wird genau ein read-only Feature-Planer
für Minimal Core und Headless vorgesehen. Die bestehende VM-Abnahme von xRDP
und Release-ISO bleibt ein eigener offener Prüfstrang. Siehe [Roadmap](../development/ROADMAP.md).

## Feature-Planer für Minimal Core und Headless

Die Vorschau aus dem Repository-Stamm ausführen. Die Zielparameter
beschreiben die geplante Installation und können von der Host-Plattform
abweichen.

```sh
python -B -m modules.feature_planner minimal-core --distribution dietpi --architecture arm64
python -B -m modules.feature_planner headless --distribution debian --architecture amd64 --feature SSH-Server
```

Der [Katalog](../../modules/feature_catalog.json) enthält die verfügbaren
Schritte, Herkunft und direkten Paketnamen. Headless plant den Server
Manager ein. SSH ist separat auswählbar. Das JSON-Ergebnis listet
Abhängigkeiten vor den abhängigen Funktionen. Unbekannte Funktionen
oder Zielplattformen, Zyklen und deklarierte Konflikte führen zu
`BLOCKED` und Exitcode 1. `PLANNED` (Exitcode 0) bedeutet, dass die
geprüften Deklarationen für einen Plan ausreichen. Fehler beim Einlesen
eines Inventars ergeben Exitcode 2.

Mit `--offline-inventory <datei>` kann eine JSON-Liste lokal verfügbarer
Paketnamen geprüft werden, etwa `["python3"]`. Der Headless-Plan mit SSH
meldet dann das fehlende `openssh-server`. Die Prüfung erfasst Namen aus dem
bereitgestellten Inventar. Paketversionen, Signaturen, ABI und die transitiven
APT-Abhängigkeiten werden erst in einem späteren Staging-Schritt geprüft.
Der Planer ruft keine Paketverwaltung auf und führt keine Installation,
Dienstaktivierung oder Änderung an der Modulregistrierung aus.

## Isolierte APT-Quellenprüfung

Der Paketplan kann unter Linux oder Ubuntu WSL gegen einen **lokalen,
signierten APT-Spiegel** geprüft werden. Der Spiegel benötigt die
Indexstruktur für den gewählten Codename und die Zielarchitektur. Der
Archivschlüssel muss aus einer separat verifizierten Quelle stammen.

```sh
python3 -B -m modules.feature_planner headless --distribution debian --architecture amd64 > god-plan.json
python3 -B -m modules.apt_staging god-plan.json --mirror /pfad/zum/spiegel --keyring /pfad/zum/debian-archiv.gpg --codename bookworm
```

Der Adapter verwendet einen temporären Paketlisten- und Cache-Baum mit
leerer dpkg-Statusdatei. Pro Aufruf ist genau eine lokale Quelle erlaubt.
APT kontrolliert die Signatur und Prüfsummen der Paketindizes. Anschließend
prüft der Adapter Herkunft, Codename, Komponente und Zielarchitektur.
Bei DietPi wird in dieser Stufe ausschließlich die Debian-Basis betrachtet.
Der Solver führt eine Installation im Simulationsmodus ohne Empfehlungen
durch. Ausgabe sind aufgelöste Paketnamen, Versionen und Architekturen.
Die Simulation liest keinen installierten Paketbestand des Hosts.

`STAGED` bestätigt nur diesen Plan gegen den lokalen, mit dem angegebenen
Schlüssel authentifizierten Index. Paketdateien, Maintainer-Skripte,
Installierbarkeit auf einem Zielsystem und ABI-Kompatibilität werden hier
noch nicht geprüft. Bei ungültiger Signatur, falscher Quelle, fehlenden
Paketen oder fehlerhaftem Plan folgt `BLOCKED` und Exitcode 1.
[APT-Archivsignaturen](https://manpages.debian.org/trixie/apt/apt-secure.8.en.html) ·
[APT-Quellkonfiguration](https://manpages.debian.org/unstable/apt/sources.list.5.en.html)

`python3 -m unittest tests.test_apt_staging -v` erzeugt einen temporären
signierten Testspiegel. Die Tests verwenden echte APT- und GnuPG-Werkzeuge,
synthetische Indexeinträge und keine externen Paketserver.

## Verbindlicher Migrationsvertrag

Die [Ergänzung §§40–67](../requirements/BACKUP_MIGRATION_SPEC.md) spezifiziert
Sicherungsarten, Schutzregeln, Lizenzinventar und grafischen sowie
textbasierten Assistenten. Referenzwerkzeuge der Spezifikation sind Kandidaten.
Ihre Herkunft, Lizenz und Eignung werden vor der jeweiligen Integration geprüft.

Der Assistent zeigt Quelle, Ziel, Architekturen, Sicherungsnachweise,
Speicherbedarf, Treiberlücken, Anwendungen, Lizenzstatus, benötigte
Wiederherstellungsschlüssel und Risiken. Vor einer Schreibfreigabe zeichnet
er eine ausdrückliche Bestätigung für den konkreten Plan auf. Bei einer
Planänderung sind Nachweise und Bestätigung erneut zu prüfen. Das Ziel bleibt
bis zum Abschluss isoliert. Bei Abbruch bleibt die Quelle erhalten.

Der persönliche Systempass bewahrt Funktionswünsche auch dann, wenn ein
Zielgerät sie nicht ausführen kann. Das Ziel installiert seine eigenen
kompatiblen Programme. Der Systempass führt nur Referenzen auf Geheimnisse.
Recovery muss offline nutzbar sein. Öffentliche Images schließen private
Profile, Backups, Lizenzdaten und Zugangsdaten aus. Private Recovery-Images
werden separat verschlüsselt verwaltet.

### Isolierter Vorprüfungsprototyp

`migration.preflight.assess_migration` bewertet synthetische Quell-, Ziel-
und Backup-Nachweise und liefert Gründe für eine Sperre. Geprüft werden
Quellzuordnung, unabhängiges integritätsgeprüftes Backup, Zielkompatibilität,
Kapazität, erforderlicher Wiederherstellungsschlüssel und bei Architekturwechsel
ein integritätsgeprüftes Migrationspaket mit Wiederherstellungstest.
Ein leeres Ergebnis erlaubt die weitere Prüfung des Plans. Der Prototyp
übernimmt Nachweise aus dem Aufrufer und verifiziert selbst weder Geräte,
Signaturen, Schlüssel noch Sicherungsinhalte. Er ist mit keinem schreibenden
Ablauf verbunden. Herkunft SOURCE BUILD.
