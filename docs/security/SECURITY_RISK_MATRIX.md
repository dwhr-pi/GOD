# GOD Sicherheits- und Risikomatrix (Security & Risk Matrix) – Phase 0

Zentrales Sicherheitskonzept (REQ-0062) und Risikobewertung.
Wird vom Sicherheitsarchitekten gepflegt und bei jeder Phase fortgeschrieben.

## Sicherheitsziele

- Secure Boot, TPM 2.0, Datenträgerverschlüsselung (LUKS2)
- Least Privilege, App-Sandboxing, Firewall (nftables)
- Signierte Pakete/Module, Integritätsprüfung, SBOM, Audit-Logs
- Sichere Recovery, Secrets Management, Supply-Chain-Security
- KI-Berechtigungen: Aktionen klassifiziert SAFE/LOW/MEDIUM/HIGH/CRITICAL

## Risikomatrix (Auswahl)

| ID | Risiko | Betroffen | Eintrittswkt | Auswirkung | Maßnahme |
|---|---|---|---|---|---|
| R-001 | Prompt Injection in JARVIS | AI/JARVIS | hoch | hoch | Intent/Permission/Sandbox; KI-Ausgaben nie vertrauen (REQ-0112) |
| R-002 | Datenverlust bei Partitionierung | Installer | mittel | kritisch | Bestätigung + betroffene Datenträger anzeigen; Backup-Pflicht |
| R-003 | EFI-/Bootloader-Überschreibung | Boot Manager | mittel | hoch | Vorher sichern; nie ungefragt überschreiben (REQ-0054) |
| R-004 | Supply-Chain (kompromittiertes Paket) | Mini-GOD/AppStore | mittel | hoch | GPG/Checksummen/Commit-Pin/SBOM (REQ-0042) |
| R-005 | Vergessenes Passwort / Datenverlust | Identity | mittel | hoch | Recovery-Schlüssel; keine Hintertür (REQ-0061) |
| R-006 | Schreibender Hardwarezugriff | Debugging | niedrig | hoch | Default nur lesend; Freigabe für Schreibzugriff/Flash (REQ-0121) |
| R-007 | Unautorisierte Online-Recovery | Identity | niedrig | hoch | Verschlüsselung, starke Auth, Rate-Limit, Replay-Schutz (REQ-0061) |
| R-008 | Altersbeschränkte Inhalte sichtbar | Characters | mittel | mittel | Getrennte, standardmäßig deaktivierte Kategorie (REQ-0092) |
| R-009 | Screensaver umgeht Sperre | Screensaver | niedrig | hoch | Technisch getrennt; keine sensiblen Daten (REQ-0093) |
| R-010 | Lizenz-/Rechtsproblem (ROMs/Assets) | Kompatibilität | mittel | mittel | Nur rechtmäßige Assets; kennzeichnen (REQ-0131) |
| R-011 | Ungeeignete/veraltete Komponente | gesamt | mittel | mittel | Pflege-/Lizenzprüfung (Technologie-Lizenzmatrix) |
| R-012 | Geheimnisse im Git | gesamt | niedrig | hoch | .gitignore, keine Keys committen (AGENTS.md §4) |

## Technologien (Plattform passend wählen, REQ-0062)

AppArmor/SELinux · nftables · ClamAV · Lynis · Trivy · Syft · Grype · LUKS2 ·
TPM2-TSS · libfido2 · OpenSSH · GnuPG.

> Keine unnötigen, sich gegenseitig behindernden Sicherheitskomponenten installieren
> (z. B. AppArmor und SELinux nicht gleichzeitig aktiv erzwingen).

## Teststrategie Sicherheit

- Sicherheitstests im Testframework (REQ-0163), u. a. Trivy/Syft/Grype-Scans,
  Lynis-Audit, Verifikation signierter Pakete, Rollback-/Recovery-Tests.