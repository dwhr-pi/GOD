# ADR-0001 – Lizenzentscheidung für GOD

- **Status:** PROPOSED (Entscheidung durch Benutzer ausstehend)
- **Datum:** 2026-12-04
- **Entscheider:** Benutzer / Projektverantwortlicher
- **Verwandte Anforderungen:** REQ-0001

## Kontext

GOD ist ein Open-Source-first-Betriebssystem, das viele bestehende
Open-Source-Komponenten integriert (siehe Technologie-/Lizenzmatrix). Für den
eigenen Code muss eine Lizenz gewählt werden, die mit den verwendeten Komponenten
kompatibel ist und die Projektgrundsätze (Offenheit, Reproduzierbarkeit,
Nutzerkontrolle) widerspiegelt.

## Optionen

1. **GPL-3.0** – stark copyleft; passt zu GRUB, GnuPG, ClamAV, Waydroid, Darling,
   Ollama (MIT, kompatibel), Linux-Kernel-Module.
2. **Apache-2.0** – permissiv, mit Patentklausel; gut für breite Wiederverwendung.
3. **LGPL-2.1** – für Bibliotheken, die in fremde (auch proprietäre) Systeme
   eingebettet werden sollen.

## Empfehlung

**GPL-3.0** für den GOD Core und die meisten GOD-Komponenten, da:
- viele zentrale Abhängigkeiten bereits GPL sind,
- Copyleft die Offenheit und Nutzerkontrolle langfristig sichert,
- permissive Komponenten (MIT/Apache/BSD) damit kompatibel eingebunden werden können.

Für als Bibliothek gedachte Schnittstellen kann fallweise LGPL erwogen werden.

## Konsequenzen

- `LICENSE` wird nach Freigabe mit dem vollständigen GPL-3.0-Text befüllt.
- SPDX-Kennzeichnung je Datei/Komponente.
- Kompatibilitätsprüfung mit jeder neuen Abhängigkeit (Technologie-Lizenzmatrix).

## Entscheidung

_Ausstehend – Benutzerentscheidung erforderlich._