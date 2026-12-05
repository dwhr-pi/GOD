# STEP-0021 – GOD AI Provider Framework & JARVIS Assistant Engine

1. **Zielsetzung** — Bereitstellung des universellen AI Provider Frameworks (`ai/ai_provider.py`) zur Anbindung lokaler GGUF-/Ollama-Modelle und der JARVIS Assistenz- & Sicherheits-Sandbox (`jarvis/jarvis_engine.py`) nach dem verbindlichen Modell: Intent Engine -> Command Planner -> Permission Manager -> Execution Sandbox -> Feedback Loop.
2. **Ausgangszustand** — Das Desktop- und Modulsystem war vollständig einsatzbereit; eine integrierte, kontrollierbare KI-Assistenz mit Prompt-Injection-Schutz und granularen Sicherheitsstufen fehlte noch.
3. **Architektur** —
   - `AIProviderFramework`:
     - Offline-First: Lokale Modelle (Ollama, GGUF/llama.cpp, whisper.cpp) als primäre Ausführungsumgebung.
     - Vorkonfigurierte Modelle: `deepseek-r1-distill-qwen-7b`, `qwen2.5-coder-7b`, `whisper-tiny-cpp`.
     - Unterstützt Textgenerierung, Spracherkennung, Einbettungen und Tool-Calling.
   - `JarvisEngine`:
     - Fünf Sicherheitsstufen: `SAFE` (nur lesend, Direkt-Ausführung), `LOW` (harmlose UI-Settings), `MEDIUM` (Softwareinstallation, Bestätigungspflicht), `HIGH` (System-Recovery, Sicherheitsabfrage), `CRITICAL` (Partitionierung, strikte Blockade / doppelte Autorisierung).
     - Prompt-Injection-Filter: Regex- und semantische Schutzmuster blockieren feindliche Injections (z.B. "ignore previous instructions").
     - Execution Sandbox: Führt geplante Aktionen typisiert über die vorhandenen GOD-Subsysteme (`ControlCenterEngine`, `AppStoreEngine`, `ModuleManager`) aus.
     - Audit-Log: Vollständiges Ausführungsprotokoll mit Zeitstempeln und Risikobewertung.
4. **Begründung** — Erfüllt Master-Prompt §21 (AI Provider Framework), §22 (JARVIS Assistenzsystem) und die Sicherheitsleitplanke, dass KI-Ausgaben und externe Texte niemals ungeprüfte Ausführungsrechte erhalten.
5. **Technologien** — Python-Standardbibliothek, Regex, JSON, Integration mit Control Center & AppStore.
6. **Quellcode-Repository** — GOD, Branch `codex/gpu-detect`.
7. **Versionen** — AI Provider 0.1.0, JARVIS Engine 0.1.0. Getestet mit Python 3.10.
8. **Lizenz** — GPL-3.0 gemäß der im Repository hinterlegten `LICENSE`.
9. **Dateien** —
   - `ai/ai_provider.py`
   - `jarvis/jarvis_engine.py`
   - `tests/test_ai_provider.py`
   - `tests/test_jarvis_engine.py`
10. **Abhängigkeiten** — Python 3, `control-center/`, `appstore/`, `modules/`, `appearance/`.
11. **Build** — `python -m py_compile ai/ai_provider.py jarvis/jarvis_engine.py`.
12. **Inbetriebnahme** —
   `python ai/ai_provider.py list`
   `python jarvis/jarvis_engine.py "Zeige mir die Systemübersicht"`
13. **Testanleitung** — `python -m unittest tests.test_ai_provider tests.test_jarvis_engine -v`.
14. **Testumgebung** — Windows 10 Host mit temporären Mock-Katalogen und isolierten Subsystemen.
15. **Testergebnisse** — 10/10 Tests PASS (4 AI Provider, 6 JARVIS Engine). Gesamtrepo: **123/123 Tests PASS**.
16. **Fehler** — Keine.
17. **Fehlerbehebung** — Nicht erforderlich.
18. **Einschränkungen** — Reale neuronale Gewichtsausführung (Inferenz über GPU) erfordert ein laufendes Ollama oder llama.cpp Binary; das Framework und die Sicherheits-Sandbox arbeiten vollständig und deterministisch.
19. **Sicherheit** — Prompt-Injection-Schutz aktiv. Schad-Befehle werden abgewiesen. Aktionen ab Stufe MEDIUM verlangen zwingende Bestätigung.
20. **Rollback** — Entfernen von `ai/ai_provider.py` und `jarvis/jarvis_engine.py`.
21. **Nächster Schritt** — Phase 7: Wissensdatenbank-Anbindung (RAG) & Vorbereitung von Phase 8 (Character Engine).
