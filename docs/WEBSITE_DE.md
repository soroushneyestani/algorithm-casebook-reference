# Algorithm Casebook

## Von der Aufgabenstellung zum überprüfbaren Lösungsweg

Ein korrektes Ergebnis für ein einzelnes Beispiel sagt wenig darüber aus, ob ein Algorithmus den ganzen Eingabevertrag erfüllt. Algorithm Casebook macht den Weg zur Lösung nachvollziehbar. Sechs eigenständig formulierte Fälle verbinden synthetische Beispiele, einen expliziten Eingabevertrag, ausführbare Referenz- und optimierte Lösungen, Korrektheitsargumente, Komplexitätsanalysen und Tests. Die Aufgaben sind für die technische Interviewvorbereitung und die gemeinsame Besprechung von Lösungswegen gedacht.

Jeder Fall beginnt mit einer einfachen Referenzlösung. Ihr Aufwand ist an kleinen Beispielen gut nachvollziehbar. Darauf folgt eine Optimierung, die eine Eigenschaft der Eingabe nutzt, weniger Zustand speichert oder überflüssige Arbeit vermeidet. Beide Ansätze erfüllen denselben Vertrag. Die Falltexte begründen auch, wann eine andere Methode sinnvoll sein könnte, und enthalten Übungen, mit denen man den Lösungsweg erklären und Varianten selbst entwickeln kann. [Fallübersicht](CASEBOOK_INDEX.md) · [Übungen zur technischen Verteidigung](ENGINEERING_DEFENSE.md)

## Sechs Fälle mit unterschiedlichen Entscheidungen

Die Tabelle nennt pro Lösung erst die Laufzeit und dann den zusätzlichen Speicherbedarf. Die Grenzen berücksichtigen die Eingabeprüfung und gegebenenfalls das Sortieren. Die Größe der Eingabe ist `n`. Beim Graphen sind `V` die Knoten und `E` die Adjazenzeinträge, einschließlich Mehrfachkanten. Für die Stapelaufteilung bezeichnet `p` die kleinere Zahl aus Eingabelänge und Stapellimit, `S` die Gesamtlast und `M` die größte Einzellast.

| Fall | Referenz | Optimierung |
| --- | --- | --- |
| [Kalibrierpaare zählen](../cases/charge_pairs.md) | Alle Indexpaare prüfen. `Θ(n²)`, `O(1)` | Zwei Zeiger zählen für je einen Grenzwert. `Θ(n)`, `O(1)` |
| [Aufnahmefenster auswählen](../cases/clean_span.md) | Von jedem Start aus bis zur nächsten Budgetüberschreitung suchen. Im ungünstigsten Fall `Θ(n²)`, `O(1)` | Gleitendes Fenster mit fortlaufender Flag-Zählung. `Θ(n)`, `O(1)` |
| [Kapazität für Archivstapel bestimmen](../cases/batch_capacity.md) | Dynamische Programmierung über mögliche letzte Schnitte. `O(p n²)`, `O(n)` | Binäre Suche über ganzzahlige Kapazitäten mit Greedy-Machbarkeitsprüfung. `O(n (1 + log(S - M + 1)))`, `O(1)` |
| [Kürzeste Relaiskette bestimmen](../cases/signal_hops.md) | Erreichbarkeit rundenweise um eine Kante erweitern. `O(V(V + E))`, `O(V)` | Breitensuche mit Warteschlange. `O(V + E)`, `O(V)` |
| [Kalibriertermine planen](../cases/audit_slots.md) | Sortieren und kompatible Vorgängerketten vergleichen. `O(n²)`, `O(n)` | Nach Endzeit sortieren und jeweils den frühesten kompatiblen Abschluss wählen. `O(n log n)`, `O(n)` |
| [Minimalen Energieaufwand einer Messroute berechnen](../cases/battery_route.md) | Optimale Teilkosten in einer Tabelle speichern. `O(n)`, `O(n)` | Dieselbe Rekurrenz mit zwei laufenden Zuständen auswerten. `O(n)`, `O(1)` |

Die Route zeigt, dass sich eine Optimierung beim Speicherbedarf lohnen kann, auch wenn die Laufzeitklasse gleich bleibt. Die Terminplanung zeigt, warum der Sortieraufwand in der Analyse bleibt, selbst wenn die anschließende Auswahl in einem einzigen Durchlauf gelingt. Alle Grenzen beziehen sich auf die dokumentierten Verträge. Sie sind keine gemessenen Geschwindigkeitsvergleiche.

## Beispiel für eine Herleitung mit zwei Zeigern

Ein Prüfstand liefert die nicht absteigend sortierten Sensorabweichungen `[-8, -3, -3, 4, 9]`. Gesucht ist die Anzahl der Paare verschiedener Indizes, deren Summe im geschlossenen Intervall `[1, 6]` liegt. Das Ergebnis ist `5`. `-8` und `9` ergeben `1`. Jeder der beiden Einträge `-3` ergibt mit `4` ebenfalls `1` und mit `9` den Wert `6`. Gleiche Werte an verschiedenen Positionen zählen separat.

Die Referenz prüft jedes Paar `i < j`. Die optimierte Lösung führt `C(t)` ein, die Anzahl der Paare mit Summe höchstens `t`. Für ganzzahlige Summen gilt `C(high) - C(low - 1)`. Im Beispiel sind das `C(6) = 9` und `C(0) = 4`.

Für die Berechnung von `C(t)` liegen zwei Zeiger an den Rändern des noch offenen Bereichs. Erfüllt die Summe der beiden Randwerte die Schranke, bilden `right - left` spätere Positionen mit dem linken Wert gültige Paare. Der linke Zeiger kann anschließend vorrücken. Scheitert der Vergleich, scheitert jeder andere noch offene Partner des rechten Werts ebenfalls. Der rechte Zeiger kann zurückrücken. In jedem Schritt wird ein Rand entfernt und alle zugehörigen noch offenen Paare sind entschieden. Daher benötigt jeder der beiden Durchläufe höchstens `n - 1` Zeigerbewegungen.

Die sortierte Eingabe ist Voraussetzung für dieses Argument und wird in linearer Zeit geprüft. Die Werte sind vorzeichenbehaftete 32-Bit-Zahlen, die Intervallgrenzen vorzeichenbehaftete 64-Bit-Zahlen. Python stellt unter anderem `low - 1` unterhalb der kleinsten 64-Bit-Zahl exakt dar. Eine Eingabe mit weniger als zwei Werten liefert `0`. Ein Band `[0, 0]` zählt bei vier Nullwerten sechs Paare. Der Test für 100.000 Nullwerte prüft ein Ergebnis von `4.999.950.000`, das nicht in eine vorzeichenbehaftete 32-Bit-Zahl passt. [Fallstudie mit Code und Tests](../cases/charge_pairs.md)

## Aufbau und reproduzierbare Prüfung

Das Casebook verwendet CPython 3.13 und ausschließlich die Standardbibliothek. `catalog.json` ordnet einer stabilen Fall-ID Titel, Muster und Schwierigkeitsgrad zu. Zu jeder ID gehören ein Markdown-Text unter `cases/`, ein Modul mit den Funktionen `baseline` und `optimized` unter `casebook/solutions/` und ein Testmodul unter `tests/`. Die Algorithmen lassen sich unabhängig vom CLI importieren. Der Validator überprüft unter anderem die Eindeutigkeit der IDs, Inventar und Fallstruktur, statisch erkennbare Einstiegspunkte, lokale Markdown-Verweise und die Zuordnung zu den Übungsblättern. Er führt dazu keine Implementierung aus.

Aus dem Stammverzeichnis des Quellpakets sind die Fälle direkt ausführbar.

```sh
python -B -m casebook list --by pattern
python -B -m casebook list --by difficulty
python -B -m casebook test charge_pairs
python -B -m casebook test
python -B -m casebook validate
python -B scripts/verify.py
```

Die Tests kombinieren fest erwartete Ergebnisse, Grenzwerte und ungültige Eingaben mit Vergleichen gegen die Referenz. Feste Zufallsseeds ermöglichen reproduzierbare generierte Tests. Kleine Eingaberäume werden in mehreren Fällen vollständig durchlaufen. Da beide Lösungen eines Falls dieselbe Validierung nutzen, sind Tests mit unabhängig formulierten Erwartungen wichtig. Ein erfolgreicher Vergleich deckt nur die geprüften Eingaben ab. Die Invarianten und Begründungen im Falltext tragen den allgemeinen Korrektheitsanspruch.

Der GitHub-Actions-Workflow ist auf saubere Checkouts unter Windows und Ubuntu ausgelegt und verwendet Leserechte für den Repository-Inhalt. Er führt die Verifikation aus, kontrolliert das Quellarchiv gegen den zugehörigen Git-Commit und hält die erzeugten Prüfbelege als Artefakte fest. Das Quellpaket kann lokal mit seiner SHA-256-Prüfsumme kontrolliert werden. Für den zusätzlichen Vergleich des Archivinhalts mit den Git-Objekten ist der vollständige Quell-Commit nötig. [Architektur](ARCHITECTURE.md) · [Testanleitung](TESTING.md) · [Versionshinweise](releases/v0.1.0.md)

## Üben unter Zeitvorgabe und Belege richtig einordnen

Eine automatisierte Demonstration startet die gebündelten `unittest`-Tests eines Falls als separaten Prozess und speichert einen JSON-Beleg.

```sh
python -B -m casebook practice demo charge_pairs --out bin/practice/charge-demo.json
python -B -m casebook practice worksheet charge_pairs --out bin/practice/charge-notes.json
python -B -m casebook practice record charge_pairs --notes bin/practice/charge-notes.json --out bin/practice/charge-session.json --minutes 25 --role learner --tool editor --tool Python
```

Der Demobeleg enthält unter anderem UTC-Zeitpunkte, eine gemessene monotone Laufzeit, den Testbefehl und sein Ergebnis. Die Laufzeit umfasst Prozessstart und Testausführung. Sie eignet sich weder als isolierter Mikrobenchmark des Algorithmus noch als Maß für die Zeit, die jemand beim Herleiten einer Lösung benötigt. Die gebündelten Lösungen und Erläuterungen wurden KI-unterstützt erstellt.

Für eine eigene Übung legt die teilnehmende Person vorher Zeitbudget und Regeln für Hilfsmittel, Dokumentation, Internet und KI fest. Im Übungsblatt hält sie den Ansatz, eigene Testergebnisse, Fehler, eine Komplexitätserklärung und Hinweise zur Besprechung fest. Der Recorder misst und speichert das beobachtete Intervall und kennzeichnet deklarierte KI-Nutzung entgegen der vereinbarten Regel. Er überwacht weder andere Programme noch die Einhaltung der Regeln und führt den Versuchscode nicht aus. Die Angaben und Bewertungen bleiben Selbstdeklarationen, bis reale Belege überprüft werden.

Die Bewertungsmatrix berücksichtigt Problemverständnis, Korrektheit, Algorithmuswahl, Komplexität, Randfälle, Kommunikation und Zeiteinteilung. Ohne Beleg bleibt eine Dimension unbewertet. Die automatisierte Demonstration vergibt keine Punkte. Es liegen keine verifizierten unabhängigen menschlichen Interviewleistungen vor. Das Projekt ist eine lokal ausführbare Lernsammlung mit begrenzten synthetischen Testfällen und bietet keine Online-Auswertung fremden Codes. [Übungsprotokoll](PRACTICE_PROTOCOL.md) · [Bewertungsmatrix](ASSESSMENT_RUBRIC.md)
