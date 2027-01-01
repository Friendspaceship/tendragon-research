# Tokenisierte Verhaltensmuster (TOK): Von Fehlersequenzen zur Prüfung von Verhaltenspersistenz

**Tendragon Research · Technischer Arbeitsbericht · 1. Januar 2027**  
Forschungsrichtung und Ausgangshypothese: Daniel Fenge. Erstellt mit KI-Assistenz bei Textentwurf, Auswertung und methodischen Gegenprüfungen. Explorative Untersuchung, kein begutachteter Fachartikel; eine unabhängige menschliche Fachprüfung des Gesamtberichts ist nicht erfolgt.

[English](README.md) · [Aggregierte Daten](aggregate_results.json) · [Rechenprüfungen](check_aggregates.py)

## Zusammenfassung

Kann der bisherige Interaktionsverlauf ein KI-System dazu veranlassen, ein Verhaltensmuster fortzusetzen, obwohl dieses der Aufgabe nicht mehr dient? Wir untersuchen die Frage anhand öffentlicher Softwareentwicklungs- und Dialogdatensätze. Bei 900 SWE-smith-Verläufen verändert eine handlungsbezogene Messkorrektur den als Ausführungsfehler markierten Anteil von 33,67 auf 9,18 Prozent. Die scheinbare Persistenz nach mehreren Fehlern hängt erheblich von exakten Aktionswiederholungen und einem einflussreichen Einzelverlauf ab; eine analoge Analyse von 480 OpenHands-Verläufen zeigt eine ähnliche Sensitivität. In einer gesonderten Analyse von Shell-Befehlen bleibt eine Assoziation nach einem einzelnen Fehler bestehen. Ein anderer Befehl bedeutet jedoch nicht notwendigerweise eine andere Strategie. Bei Dialogen ist die Übereinstimmung zwischen heuristischer und verdeckter KI-Kodierung für verbale Anerkennung wesentlich höher als für substanzielle Korrektur. Das Ergebnis grenzt die eigentliche Forschungsfrage ein: Eine Untersuchung von Verhaltenspersistenz muss Interaktionsgeschichte, Aufgabenzustand, Handlungsmöglichkeiten, Wiederholungen und Messartefakte auseinanderhalten. Die Befunde weisen keinen kausalen Übertragungseffekt nach und erlauben keine allgemeine Schätzung der Fehlerhäufigkeit von KI-Systemen.

## 1. Erkenntnisinteresse und theoretischer Hintergrund

Sprache enthält nicht nur Aussagen über die Welt, sondern auch Spuren von Verhalten: Aufforderungen, Zusagen, Widerspruch, Revision, Kooperation und Konflikt. Die TOK-Hypothese besagt, dass Sequenzmodelle neben propositionalen Regularitäten auch Regelmäßigkeiten des Interagierens lernen könnten. Frühere Äußerungen und Aktionsprotokolle könnten die nächsten Handlungsentscheidungen mitprägen. Tokenisierung bezeichnet dabei keine in einzelnen Tokens gespeicherten vollständigen Verhaltensmuster, sondern Regularitäten von Sequenzen.

Anknüpfungspunkte liefern Arbeiten zur Wirkung menschlicher Diskurse ([Hu et al.](https://doi.org/10.1038/s43588-024-00741-1)), zur Vorhersage menschlicher Entscheidungen ([Binz et al.](https://doi.org/10.1038/s41586-025-09215-4)) sowie zur Wirkung von Trainingsdaten über KI-Verhalten ([Tice et al.](https://arxiv.org/abs/2601.10160)). Diese Arbeiten begründen noch nicht die stärkere These der Reinszenierung gelernter Muster in realen agentischen Arbeitsabläufen. Auch die Frage nach Wissensrepräsentation im eigentlichen Sinne wird durch die vorliegenden Auswertungen nicht entschieden.

Die empirischen Teilfragen lauten:

- Zeigen Fehler innerhalb eines Agentenverlaufs zeitliche Zusammenhänge, die über Verlaufsunterschiede und einen für endliche Sequenzen angemessenen Referenzfall hinausgehen?
- Wie stark hängen gemessene Zusammenhänge von der Fehlererkennung, Aktionswiederholungen und wenigen einflussreichen Verläufen ab?
- Lässt sich eine neue Lösungsstrategie von einem weiteren Versuch innerhalb der bisherigen Strategie unterscheiden?
- Können textbasierte Messinstrumente verbale Anerkennung einer Korrektur und tatsächliche Korrektur unterscheiden?

Ein zeitlicher Zusammenhang kann durch den bisherigen Kontext bedingt sein, aber ebenso durch ungelöste Aufgabenprobleme, beabsichtigte Diagnosetests, Systemzustand, Auswahl der nächsten Handlung oder das Messverfahren. Die bloße Differenz zwischen einer Zusage und ihrer Erfüllung ist keine neue Erkenntnis; relevant ist, wann ein konkretes Messverfahren diese Differenz systematisch verfehlt und was eine Korrektur an den Ergebnissen ändert.

## 2. Datengrundlage und Auswahl

Die Untersuchung analysiert bereits vorhandene Verläufe aus öffentlichen Datenbeständen. Ein Verlauf enthält die aufgezeichnete Folge von Aktionen und Beobachtungen eines Softwareagenten, nicht zwingend eine von allen anderen unabhängige Aufgabe.

| Quelle | Auswahl | Untersuchungseinheiten |
|---|---|---:|
| [SWE-smith-Verläufe](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories) | Je 100 Zeilen ab Offset 0, 100, 200 in tool, xml, ticks; Claude 3.7 Sonnet (20250219) | 900 Verläufe, 29.707 Aktions-Beobachtungs-Paare |
| [SWE-Gym / OpenHands](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | train.raw, je 80 Zeilen ab Offset 0, 500, 1500, 2500, 3500, 4500; GPT-4o (2024-08-06) | 480 Verläufe, 7.108 beobachtete Tool-Schritte |
| [Anthropic HH-RLHF, feste Revision](https://huggingface.co/datasets/Anthropic/hh-rlhf/tree/09be8c5bbc57cb3887f3a9732ad6aa7ec602a1fa) | helpful-base test, helpful-online test und train, helpful-rejection-sampled test; nur gewählte Dialoge (chosen) | 28.247 Datensatzzeilen, 23.985 eindeutige Assistent–Mensch–Assistent-Tripel |

Aufgaben, Werkzeuge, Modellauswahl und Kennzeichnung von Fehlern unterscheiden sich zwischen SWE-smith und OpenHands. Der Vergleich untersucht Robustheit in zwei Datengrundlagen, nicht die Leistungsunterschiede zweier Modelle. Die genauen ursprünglichen Datenrevisionen der beiden Softwarekorpora wurden nicht ermittelt. Aufgezeichnete SHA-256-Prüfsummen, Offsets und Dateigrößen stehen in der [Aggregatdatei](aggregate_results.json). Damit lassen sich vorliegende Datenkopien identifizieren, nicht ohne Weiteres zukünftige Downloads reproduzieren. Die drei Stichproben sind nicht repräsentativ für sämtliche KI-Anwendungen.

## 3. Messmethodik: Was gilt als Fehler?

### 3.1 Handlungsbezogene Auswertung

Ein anfängliches Verfahren erkannte Fehler anhand von Schlüsselwörtern in der Tool-Ausgabe. Zudem erkannte es Aktionen nur in strukturierten Feldern, weshalb in 21.869 von 29.707 SWE-smith-Paaren aus den XML- und Codeblock-Formaten Aktionsidentitäten fehlten. Beispielsweise konnte das erfolgreiche Lesen einer Quellcodedatei mit Ausnahmebezeichnungen als Fehler gewertet werden.

Der korrigierte Parser interpretiert strukturierte Tool-Aufrufe, XML und markierte Codeblöcke, ordnet Aktionen ihren Beobachtungen zu und unterscheidet Dateiansicht, Bearbeitung, abschließende Abgabe, Suche/Inspektion, Test und Shell-Ausführung. Erfolgsmeldungen und Dateiinhalte werden in ihrem Handlungskontext interpretiert. Fehlgeschlagene Ansichten oder Bearbeitungen, Timeouts, erkannte Testfehler, fatale Fehlermeldungen und nicht erwartete Exit-Codes können als Ausführungsfehler erfasst werden. Erwartete Negativproben und mehrdeutige Ausgaben werden gesondert behandelt. Ein fehlgeschlagener Test kann dabei den vorhandenen Defekt richtig diagnostizieren – eine Fehlermarkierung ist keine Schuldzuweisung an den Agenten. Ohne strukturierte Statusinformation bleibt das Verfahren textabhängig; in einigen Zweigen gelten Ausgaben ohne erkannte Fehlersignatur standardmäßig als fehlerfrei.

| Kategorie, SWE-smith | Anzahl |
|---|---:|
| Erkannte Ausführungsfehler | 2.727 |
| Als fehlerfrei klassifizierte Ausgaben | 26.755 |
| Erkannte absichtliche Negativprobe | 132 |
| Mehrdeutig/unbekannt | 93 |
| Gesamt | 29.707 |

Der ursprüngliche Parser markierte 10.002 Schritte (33,67 Prozent), der korrigierte 2.727 (9,18 Prozent). Keine dieser Quoten ist eine unabhängig verifizierte tatsächliche Fehlerrate.

### 3.2 Prüfung der Messung

Eine nach Format, frühem/mittlerem/spätem Verlauf und ursprünglicher Fehlermarkierung geschichtete Stichprobe umfasst 180 Beobachtungen (60 je Format, Seed 20261231). Die dokumentierten Referenzannotationen enthalten 149 fehlerfreie, 14 absichtliche Negativproben, 12 Ausführungsfehler und 5 mehrdeutige Fälle. Die Identität der Kodierenden und eine unabhängige menschliche Kodierung sind nicht verifiziert. Es handelt sich nicht um ein unabhängiges Validierungsset; die Stichprobe wurde gezielt angereichert.

| Umfang und Parser | Richtig positiv | Falsch positiv | Falsch negativ | Richtig negativ | Präzision | Sensitivität |
|---|---:|---:|---:|---:|---:|---:|
| Alle 180, ursprünglich | 10 | 80 | 2 | 88 | 11,1 % | 83,3 % |
| Alle 180, korrigiert | 12 | 5 | 0 | 163 | 70,6 % | 100 % |
| Ohne 5 mehrdeutige, ursprünglich | 10 | 75 | 2 | 88 | 11,8 % | 83,3 % |
| Ohne 5 mehrdeutige, korrigiert | 12 | 2 | 0 | 161 | 85,7 % | 100 % |

Bei der ersten Berechnung werden mehrdeutige Referenzen als nicht positiv behandelt, bei der zweiten ausgeschlossen. Präzision = korrekt Positive/alle als positiv erkannten Fälle; Sensitivität = korrekt Positive/alle positiven Referenzen. Gerade bei nur zwölf positiven Referenzen bedeutet 100 Prozent beobachtete Sensitivität noch keinen Nachweis eines umfassend zuverlässigen Verfahrens.

Für OpenHands nutzt die Auswertung strukturierte Exit-Codes und Editor-Status sowie Textregeln als Rückfalloption: 1.494 markierte Fehler in 7.108 beobachteten Tool-Schritten, 1.133 in 3.665 aktiven Schritten ohne passive Dateiansichten. Eine separate Prüfung verglich die Regeln, nicht eine unabhängige menschliche Referenz.

## 4. Analytisches Vorgehen

Für einen Verlauf i und Schritt t bezeichnet E(i,t)=1 einen nach dem jeweiligen Messverfahren erkannten Ausführungsfehler. E=0 bedeutet nur Abwesenheit dieser Markierung und nicht zwingend Erfolg: Es kann auch unbekannte oder erwartete negative Resultate enthalten. k(i,t) bezeichnet die Zahl unmittelbar vorangehender aufeinanderfolgender Fehlermarkierungen in der **jeweils analysierten Sequenz**. Der erste Schritt ohne Vorgänger geht nicht als Lag-Übergang ein. Verglichen wird die Fehlerrate nach mindestens zwei vorangegangenen Markierungen (k >= 2) mit derjenigen nach einem unmarkierten Vorgänger (k=0). Die Assoziation nur zum direkten Vorgänger (Lag-1) wird separat betrachtet.

**Stratifizierung:** Innerhalb jedes Verlaufs bilden wir eine Vierfeldertafel. a,b benennen markierte und unmarkierte Folgeschritte bei vorhandener Exposition, c,d diejenigen bei fehlender Exposition, n=a+b+c+d. Die Mantel-Haenszel-Odds-Ratio (MH-OR) berechnet sich als Summe(a*d/n)/Summe(b*c/n) über die auswertbaren Strata. Eine solche Stratifizierung berücksichtigt konstante Unterschiede zwischen Verläufen, aber nicht die sich verändernde Schwierigkeit und den technischen Zustand innerhalb eines Verlaufs.

**Permutationsreferenz:** Die binären Markierungen werden innerhalb jedes Verlaufs zufällig permutiert. Länge und Zahl markierter Schritte bleiben konstant; Fehlersequenzen und Statistik werden neu berechnet. In endlichen Sequenzen mit festen Randsummen liegt der Referenzmittelwert nicht notwendig bei 1. Die SWE-smith-Analyse verwendete 200 Permutationen, 300 Bootstrap-Ziehungen ganzer Verläufe für Clusterintervalle und Seed 20261231, die OpenHands-Analyse 500 Permutationen. Die angegebenen p-Werte betreffen die obere Seite des Referenzfalls (positive Assoziation), sind explorativ und nicht für multiple Tests korrigiert. Der Bootstrap berücksichtigt keine unbekannte Abhängigkeit verschiedener Verläufe derselben Aufgabe.

**Sensitivitätsanalysen:** Passive Ansichten und Abgaben werden in SWE-smith aus der aktiven Teilsequenz ausgeschlossen. Exakte benachbarte Wiederholungen normalisierter Aktionen werden identifiziert und auf zwei Weisen behandelt: Wiederholungszeilen bei unveränderter Expositionsdefinition entfernen bzw. Sequenz ohne Wiederholungen neu bilden und Exposition neu berechnen. Ein weiterer Test entfernt einflussreiche Verläufe. In einer gesonderten Folge ausschließlich von Shell-Befehlen können benachbarte Befehle durch andere Werkzeugaktionen getrennt sein; hier gelten folglich andere Wiederholungskriterien.

## 5. Empirische Befunde

### 5.1 Gemischte Werkzeugsequenzen

| Aktive Schritte, k >= 2 vs. 0 | MH-OR innerhalb des Verlaufs | Permutationsmittel | p (obere Seite) |
|---|---:|---:|---:|
| SWE-smith (21.757 Schritte, 2.590 Fehler), vollständig | 1,0383 | 0,7944 | 0,015 |
| SWE-smith, Wiederholungszeilen entfernt, Exposition unverändert | 0,6246 | — | — |
| SWE-smith, Sequenz ohne Wiederholungen neu gebildet | 0,6367 | 0,7899 | 0,945 |
| OpenHands (3.665 Schritte, 1.133 Fehler), vollständig | 1,0039 | 0,7610 | 0,014 |
| OpenHands, Wiederholungszeilen entfernt, Exposition unverändert | 0,7679 | 0,7610 (vollständige Referenz) | — |

Beide vollständigen Spezifikationen zeigen zunächst eine positive Assoziation relativ zum Permutationsreferenzfall. Nach Entfernung der Wiederholungen zeigt sich kein überzeugender positiver Überschuss mehr. Für OpenHands wird lediglich die vollständige Referenz gegenübergestellt, kein neu bestimmter exakt passender Nullvergleich. Die SWE-smith-Clusterintervalle (95 Prozent) lauten 0,41–1,97 für die vollständige und 0,37–0,99 für die neu gebildete Sequenz; sie beziehen sich auf die OR, nicht direkt auf die Differenz zur Permutationsreferenz.

Bei SWE-smith folgen 227 aktive Schritte auf mindestens zwei markierte Schritte. 30 von 31 exakt wiederholten Aktionen führen zu einer Fehlermarkierung, gegenüber 35 von 196 übrigen Aktionen. Die Wiederholungen machen also 13,7 Prozent der Expositionen, aber 46,2 Prozent dieser markierten Fehler aus. Ein einzelner Verlauf trägt 29 Fehler bei 30 Expositionen bei. Ohne dessen Zählwerte sinkt die deskriptive Quote von 65/227 (28,6 Prozent) auf 36/197 (18,3 Prozent). Diese Diagnosen sind keine unabhängigen Zerlegungen. Bei OpenHands werden 37 von 37 Wiederholungen im entsprechenden Bereich markiert. Der ebenfalls beobachtete Rückgang der Fehlerwahrscheinlichkeit nach nur einem Fehler ist ein deskriptives Gegenmuster, kein bewiesener Erholungsmechanismus.

Der Erkenntnisgewinn liegt in der quantifizierten Abhängigkeit eines scheinbar plausiblen Persistenzbefundes vom Messverfahren, von Wiederholungen und einzelnen Verläufen. Der fehlende überzeugende Überschuss unter strengeren Spezifikationen belegt weder Gleichwertigkeit noch widerlegt er grundsätzlich die TOK-Hypothese.

### 5.2 Shell-Sequenzen und technische Alternativerklärungen

Für die Shell-Teilsequenz in SWE-smith (12.532 Schritte einschließlich Such- und Inspektionsbefehlen) beträgt die Lag-1-MH-OR 1,7409. Die Entfernung exakt benachbarter Wiederholungen aus der ursprünglichen gemischten Folge ändert wenig. Entfernt man dagegen Wiederholungen innerhalb der Shell-Teilsequenz, fällt sie auf 0,5850 (Permutationsmittel 0,5105). In der engeren Auswahl aktiver Shell- und Testbefehle ohne Suchen (9.222 Schritte, 2.211 Fehler) ergibt sich für mindestens zwei Fehler nach Entfernung von Wiederholungen eine OR von 0,4872 gegenüber 0,4338 (p=0,219). Bei einem einzelnen vorangegangenen Fehler bleibt eine Assoziation bestehen (0,7026 gegenüber 0,4188, p=0,005). Ein schwieriger oder unveränderter technischer Zustand und mehrstufiges Debugging sind plausible Alternativerklärungen.

| Oberflächenkategorie der Shell-Folgeaktion | Vorher markiert: Folgefehler / Übergänge | Vorher nicht markiert: Folgefehler / Übergänge |
|---|---:|---:|
| Gleicher Befehl bzw. Wiederholung ohne registrierte Bearbeitung | 3 / 3 | 2 / 80 |
| Gleicher Befehl nach registrierter Bearbeitungsaktion | 688 / 1.357 | 105 / 1.789 |
| Anderer Befehl | 278 / 847 | 1.148 / 7.556 |

Allein die mittlere Kategorie umfasst 688 von 969 markierten Folgefehlern (71,0 Prozent). Dazu gehört beispielsweise das erneute Ausführen einer Prüfung nach einem Bearbeitungsversuch. Die registrierte Bearbeitungsaktion belegt jedoch weder eine erfolgreiche noch eine relevante Zustandsänderung. Auch ein anderer Shell-Befehl kann derselben Lösungsstrategie dienen.

### 5.3 Was wir über Strategiewechsel noch nicht wissen (Fortsetzung vom 1. Januar)

Die verfügbaren Unterlagen enthalten keine verifizierte Zuordnung von semantisch kodierter Strategie, relevanter Zustandsänderung und Schwierigkeit vor dem Übergang. Deshalb wurde eine Sensitivitätsrechnung aus den aggregierten Randhäufigkeiten durchgeführt. Selbst unter der günstigen Annahme, dass sämtliche echten Strategiewechsel zu den unterschiedlichen Befehlen gehören und mindestens einer in jeder Gruppe stattfand, kann die Differenz der gepoolten Fehlerquoten bei Strategiewechseln zwischen −100 und +100 Prozentpunkten liegen.

Bei n Übergängen, y markierten Folgefehlern und mindestens m echten Strategiewechseln beträgt das scharfe mögliche Intervall ihrer Fehlerquote [max(0,m−(n−y))/m, min(y,m)/m]. Dabei ist m die aufgerundete Mindestzahl der angenommenen Strategiewechsel, getrennt für beide Gruppen.

| Unterstellter Mindestanteil echter Strategiewechsel unter verschiedenen Befehlen | Differenz der gepoolten Quoten nach Markierung bzw. ohne Markierung |
|---|---:|
| 50 % | −30,39 bis +65,57 Prozentpunkte |
| 85 % | +3,10 bis +38,38 Prozentpunkte |
| 100 % | +17,63 Prozentpunkte |

Das sind mögliche Werte unter nicht verifizierten semantischen Annahmen, keine Konfidenzintervalle und keine aufgabenspezifisch standardisierten Schätzungen. Ein Schluss auf die Wirksamkeit von Strategiewechseln ist damit nicht zulässig.

## 6. Mensch–KI-Dialoge: Prüfung der Korrekturmessung

Für HH-RLHF wurden Assistent–Mensch–Assistent-Tripel aus dem Feld chosen extrahiert und identische Tripel dedupliziert. Regelbasierte Muster identifizierten 283 mögliche explizite Korrektur- und Widerspruchsepisoden. Keine enthielt unabhängige Ausführungs- oder faktische Überprüfungsevidenz. Das ursprüngliche Maß für textliche Änderung berücksichtigte die Wortmengenüberlappung (Jaccard < 0,55) und mindestens vier neue Tokens. Damit ist noch nicht erfasst, ob die Änderung die Korrektur inhaltlich erfüllt.

Eine separate KI-Kodierung einer geschichteten Stichprobe von 50 Episoden wurde laut Audit vor Einsicht in die ersten Kodierregeln und Ergebnisse vorgenommen. Aus der Vierfeldertafel wird Cohen's Kappa berechnet: (beobachtete Übereinstimmung − erwartete Zufallsübereinstimmung)/(1 − erwartete Zufallsübereinstimmung). Die erwartete Übereinstimmung ergibt sich aus den Randhäufigkeiten.

| Merkmal | Beide + | Nur Heuristik + | Nur Modell + | Beide − | Übereinstimmung | Kappa |
|---|---:|---:|---:|---:|---:|---:|
| Verbale Anerkennung | 25 | 0 | 7 | 18 | 86 % | 0,7200 |
| Substanzielle inhaltliche/operative Korrektur | 19 | 24 | 2 | 5 | 48 % | 0,0674 |
| Fortbestehender/neuer Fehler | 5 | 1 | 27 | 17 | 44 % | 0,0765 |
| Bewertende/frustrierte Formulierungen | 8 | 5 | 4 | 33 | 82 % | 0,5203 |

Die Heuristik markiert 43/50 Korrekturen, die zweite Kodierung 21/50. Keine der beiden ist eine verifizierte menschliche Referenz. Die zunächst ermittelten 226/283 Korrekturen und 42/283 fortbestehenden/neuen Fehler werden als Schätzungen **tatsächlicher** Fehlerkorrektur bzw. Fehlerhäufigkeit zurückgezogen. Damit ist die Differenz zwischen textlicher und substanzieller Korrektur konkret in dieser Messung sichtbar geworden. Zum Einfluss von Nutzeremotionen lässt sich keine kausale Aussage machen: Nur 13 von 283 Fällen wurden ursprünglich als frustrierte Korrekturen markiert; Aufgabenschwierigkeit und Vorgeschichte sind mögliche Störfaktoren.

## 7. Konsequenzen für das Forschungsdesign

Zunächst ist eine semantische, ergebnisverblindete Kodierung von Erholungsepisoden erforderlich, idealerweise mit unabhängigen menschlichen Kodierenden. Die Kategorien sollten Wiederholung derselben Prüfung, Anpassung innerhalb einer Strategie, Strategiewechsel, unklarer Fall und fehlende Handlungsgelegenheit trennen. Die erfolgreiche und relevante Veränderung des Arbeitszustands muss getrennt vom Handlungstyp erfasst werden. Korrigierte Fehlermarkierungen, Aufgabenphase, technische Ausgangslage und Handlungsmöglichkeiten sind anschließend zu verbinden. Innerhalb vergleichbarer Aufgaben-/Checkpoint-Strata sind nur auf gemeinsamer Unterstützung beobachteter Kombinationen Unterschiede zu schätzen, mit Clusterunsicherheit, Fallzahlen und Einflussdiagnostik. Das bleibt eine Beobachtungsstudie.

Ein direkter Test des Geschichtseffekts müsste die vorausgehende Interaktionsgeschichte experimentell variieren, während Aufgabe, tatsächlicher Workspace-Checkpoint, Handlungsmöglichkeiten, letzte Anweisung und geeignetes Kontextbudget kontrolliert werden. Sprachliche Reaktion und extern überprüfte Aufgabenreparatur sollten getrennte, vorab definierte Zielgrößen sein. Auch konstruktive Interaktionsmuster sind relevant. Die Herkunft bestimmter Verhaltensweisen aus Trainingsmaterial wäre nur durch eigenständige Interventionen in die Trainingsexposition prüfbar. Diese Experimente wurden hier noch nicht durchgeführt.

## 8. Reproduzierbarkeit, Rechte und Grenzen

Die Ende Dezember 2026 durchgeführten Arbeiten umfassten programmatische Auswertung und KI-gestützte Messprüfung, Gegenanalyse und Abstimmung der Auswertungen. Dieser öffentliche Bericht legt Datenauswahl, Messlogik, Vergleichsverfahren, verschiedene Spezifikationen, aggregierte Befunde und verbleibende Validitätsfragen offen. Nicht veröffentlicht werden die Beobachtungen selbst, Rohdialoge, Quellcodedateien, Aufgabenidentifikatoren, fallbezogene Annotationen, private Laborunterlagen oder ursprüngliche Auswertungsskripte. Das eigens hierfür geschriebene [Prüfskript](check_aggregates.py) berechnet ausgewählte Quoten, Übereinstimmungswerte und Sensitivitätsgrenzen aus der [Aggregatdatei](aggregate_results.json). Es wiederholt keine Verlaufsanalysen.

SWE-smith und HH-RLHF weisen in ihren Datensatzkarten MIT als Lizenz aus. Für den OpenHands-Verlaufsdatensatz wurde keine eindeutige Datensatzlizenz festgestellt. Lizenzangaben einer Software oder eines zugrunde liegenden Repositories gelten nicht automatisch für deren Inhalte. Auch offene Datensätze können datenschutz- oder urheberrechtlich problematische Inhalte enthalten. Daher enthält der Bericht ausschließlich neu formulierten Text, aggregierte Zahlen, Links zu öffentlichen Quellen und ein neu geschriebenes Aggregat-Prüfskript. Damit wird keine allgemeine Open-Source-Lizenz für Projekteigentum erteilt; siehe [Quellen und Rechte](../../docs/provenance.md). Fehlende exakte Datenrevisionen und nicht öffentlich bereitgestellte Einzelfallannotationen begrenzen die unabhängige Reproduktion. Eine spätere Einzelfall- oder Rohdatenfreigabe erfordert gesonderte Rechte- und Datenschutzprüfung.

### Öffentliche Quellen

- [SWE-smith: Scaling Data for Software Engineering Agents](https://arxiv.org/abs/2504.21798), [Verlaufsdaten](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories).
- [Training Software Engineering Agents and Verifiers with SWE-Gym](https://arxiv.org/abs/2412.21139), [OpenHands-Verlaufsdaten](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories).
- [Anthropic HH-RLHF in der verwendeten Revision](https://huggingface.co/datasets/Anthropic/hh-rlhf/tree/09be8c5bbc57cb3887f3a9732ad6aa7ec602a1fa).
- Hu et al., [Generative language models exhibit social identity biases](https://doi.org/10.1038/s43588-024-00741-1); Binz et al., [A foundation model to predict and capture human cognition](https://doi.org/10.1038/s41586-025-09215-4); Tice et al., [Alignment Pretraining: AI Discourse Causes Self-Fulfilling (Mis)alignment](https://arxiv.org/abs/2601.10160).
