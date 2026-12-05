# POSIX (IEEE 1003.1-2024) Konformitäts- & Standardmatrix für GOD

- **Standard** IEEE Std 1003.1-2024 (POSIX.1-2024 / The Open Group Base Specifications Issue 8)
- **Status** Normative Referenz für GOD Core, Subsysteme und Pure Assembler Edition
- **Geltungsbereich** `GOD` und `GODy`

---

## 1. Grundsatz und Ausrichtung

GOD (General Operation Device) ist von Grund auf als **POSIX-orientiertes Betriebssystem** konzipiert.
Sämtliche Kernkomponenten, Skripte, Dateisystemstrukturen, Pfadkonventionen und Prozessschnittstellen
folgen der IEEE 1003.1-2024 Spezifikation.

Für die geplante **GOD Pure Assembler Edition** (REQ-0170 / IDEA-0002) dient diese Matrix als verbindliche
Schnittstellen- und Syscall-Referenz.

---

## 2. POSIX-Konformitätsbereiche

| Bereich | POSIX-Abschnitt | GOD-Umsetzung | Status |
|---|---|---|---|
| **Dateisystemhierarchie** | Base Definitions §4.13 (Pathnames) | Deterministische Pfade (`/bin`, `/sbin`, `/etc`, `/var`, `/tmp`, `/dev`), keine proprietären Pfadtrenner | **PASS** |
| **Dateiberechtigungen** | General Concepts §4.5 (File Permissions) | POSIX 9-Bit Mode (`rwxr-xr-x` = 0755 für Binaries/Verzeichnisse, `rw-r--r--` = 0644 für Daten) | **PASS** |
| **Prozesssteuerung & Signale** | System Interfaces (fork, execve, waitpid, kill) | Standard-Signale (SIGTERM=15, SIGKILL=9, SIGINT=2, SIGHUP=1, SIGCHLD=17); saubere Child-Ernte | **PASS** |
| **Exit-Codes** | Shell & Utilities §2.8.2 | Exit 0 = Erfolg; >0 = Fehler; 127 = Command Not Found; 126 = Not Executable; 128+N = Signal N | **PASS** |
| **Standard-Ein-/Ausgabe** | Base Definitions §3.385 (Standard I/O Streams) | stdin (0), stdout (1), stderr (2); deterministische Trennung von Nutzdaten und Diagnosen | **PASS** |
| **Umgebungsvariablen** | Base Definitions §8 (Environment Variables) | Großbuchstaben-Konvention (`PATH`, `HOME`, `LANG=C.UTF-8`, `SOURCE_DATE_EPOCH`, `TMPDIR`) | **PASS** |
| **Zeichensatz & Lokalisierung** | Base Definitions §7 (Locale) | Standardmäßig `C.UTF-8` bzw. `de_DE.UTF-8`; Byte-Identität für ASCII-Subset (0x00–0x7F) | **PASS** |
| **Reproduzierbarkeit** | IEEE 1003.1 / Reproducible Builds | Normalisierte Timestamps (`SOURCE_DATE_EPOCH`), feste UID/GID 0 (root) in Release-Archiven | **PASS** |

---

## 3. Standard-Utilities & CLI-Schnittstellen

Sämtliche internen GOD-Befehle implementieren POSIX-konforme CLI-Flags:
- `-h`, `--help` für Hilfe
- `-v`, `--version` für Versionsangaben
- Deterministische Parameter-Parsung via `getopt` / `argparse`
- Keine interaktiven Blockaden ohne `--confirm` bzw. non-interactive Fallback

---

## 4. Syscall-Konformität für GOD Pure Assembler Edition

Für die zukünftige Assembler-Edition (x86_64 NASM/FASM, ARM64 GAS, RISC-V) werden die folgenden
POSIX-Kern-Syscalls direkt über Registeraufrufe implementiert:

| Syscall | x86_64 RAX | ARM64 X8 | RISC-V A7 | Beschreibung |
|---|---|---|---|---|
| `sys_read` | 0 | 63 | 63 | Liest Bytes aus Filedeskriptor |
| `sys_write` | 1 | 64 | 64 | Schreibt Bytes auf Filedeskriptor |
| `sys_openat` | 257 | 56 | 56 | Öffnet Datei relativ zu Verzeichnisdeskriptor |
| `sys_close` | 3 | 57 | 57 | Schließt Filedeskriptor |
| `sys_fstat` | 5 | 80 | 80 | Ermittelt Datei-Metadaten |
| `sys_exit` | 60 | 93 | 93 | Beendet Prozess mit POSIX Exit-Code |
| `sys_getpid` | 39 | 172 | 172 | Ermittelt Prozess-ID |
| `sys_clone` / `sys_fork` | 56 | 220 | 220 | Erzeugt Kindprozess |
| `sys_execve` | 59 | 221 | 221 | Führt ELF-Binary aus |

---

## 5. Audit & Verifikation

- Die POSIX-Matrix wird im Rahmen der automatisierten Test-Suite (`tests/`) verifiziert.
- Keine proprietären Erweiterungen verletzen das POSIX-Basissystem.
