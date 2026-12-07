# IDEA-0011 – Startanzeige und Bootprotokoll

Status: geplant. Herkunft der GOD-Integration: SOURCE BUILD.

- **Stiller Start** zeigt einen schlichten Startbildschirm ohne laufende
  Terminalausgabe. Diagnoseprotokolle bleiben standardmäßig erhalten.
- **Diagnosestart** zeigt Startmeldungen und ist im Bootmenü einmalig
  auswählbar. Bei einem Fehler bleiben ein verständlicher Hinweis und ein
  Weg zur Diagnose oder Recovery erreichbar.
- **Bootprotokoll nur für diese Sitzung** ist separat wählbar. Wo der
  Bootadapter es unterstützt, bleiben die von GOD verwalteten Startprotokolle
  im flüchtigen Speicher. Firmware, Bootloader und Fremddienste können
  eigene Protokolle führen. Frühere Protokolle werden durch die Wahl nicht gelöscht.

Die bevorzugte Anzeige lässt sich dauerhaft einstellen. Eine einmalige
Bootmenü-Auswahl ändert den Standard nicht. Die Auswahl muss auch ohne
grafischen Startbildschirm erreichbar bleiben. Bei unbeaufsichtigtem und
Headless-Start darf die Einstellung keine Eingabe erzwingen.

Abnahme zunächst in einer VM mit normalem und absichtlich fehlerhaftem Start.
Sichtbarkeit, einmaliger Diagnosestart, persistente Voreinstellung,
flüchtiges Protokoll nach Neustart und Recovery-Zugang getrennt prüfen.
