# Beiträge, Hilfsmittel und Abgabe

## Was liegt vor?

Die Gruppe hat unter anderem die erste Streamlit-Anwendung, das Trainings-Notebook `testing_ml.ipynb`, den exportierten Satz von 288 Preisbäumen und die beiden NRCan-Fahrzeugdateien bereitgestellt. Welches Mitglied welche Arbeit geleistet hat, geht aus den Materialien nicht eindeutig hervor. Tragt hier die tatsächlichen Namen, Aufgaben und Belege ein. Geplante Rollen aus dem Projektplan beschreiben Zuständigkeiten für die Zukunft und eignen sich erst nach Prüfung als Leistungsnachweis.

| Tatsächlicher Arbeitsbeitrag | Federführung | Mitarbeit | Beleg, z. B. Commit, Notebook-Zelle oder eigene Prüfung |
|---|---|---|---|
| Problemdefinition und Auswahl der Kostengrössen | | | |
| Ursprünglicher Fahrzeugdialog, Live-Suche und Routing | | | |
| Preisarchiv, Gruppenmodelle und ursprüngliche Testauswertung | | | |
| Prüfung und Anpassung der überarbeiteten App und Kursmethoden | | | |
| Fremdtest, Dokumentation, Video und Abgabe | | | |

## GenAI-Nachweis für diese Überarbeitung

**Hilfsmittel und Datum.** OpenAI ChatGPT (Codex), 7. Dezember 2026. Ausgangsmaterial waren die von der Gruppe bereitgestellte Anwendung, das Modell, die Daten und die Kursunterlagen. Die frühere `app.py` und Teile des Gruppen-Notebooks tragen bereits ChatGPT-Vermerke. [OpenAI ChatGPT](https://chatgpt.com/)

**Wörtlicher Ausschnitt aus dem Auftrag.** «Mehr Dokumentation, ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen sodass man auch sagen kann man hat Sachen welche man im Kurs gesehen hat angewendet.»

| Verwendung von GenAI | Konkretes Ergebnis | Was die Gruppe selbst nachprüfen und im Video reflektieren kann |
|---|---|---|
| Überarbeitung der Anwendung | Generierter Python-Code für UI, Kostenrechnung, Datenzugriff, Tests sowie HTML und CSS für die Ansichten | Am Beispiel Seerhein beide Kostenanteile selbst nachrechnen. Erklären, welche Änderungen ihr übernommen oder angepasst habt. |
| Übertragung der Kursmethoden | Generierter Trainingscode und neuer Modellvergleich für Fahrzeugverbrauch mit den gelieferten CSVs | Notebook ausführen, Testjahre benennen, k-Auswahl und ausgeschlossene Eingaben erklären. |
| Aufbereitung der vorhandenen Preisarbeit | Ursprünglicher Modell-Export übernommen, 24 Kennzahlengruppen und die BFT-Zeitreihe aus gespeicherten Ausgaben extrahiert, letzte Trainingszellen portabel gemacht | Im Original-Notebook E10 bei 60 und 1440 Minuten nachschlagen und die Interpretation prüfen. |
| Dokumentation und Darstellung | Entwürfe für README, Projektleitfaden, Quellenverzeichnis und diese Vorlage | Fehler, eigene Änderungen und Grenzen festhalten. Video mit eigenen Stimmen und tatsächlichen Beiträgen aufnehmen. |

Die neuen eigenen Quellmodule, die Kursnotebooks und die gestalteten Oberflächendateien tragen einen Vermerk mit Werkzeug, Datum und Auftragsauszug. Der unveränderte Leaflet-Drittcode hat seine eigene Lizenz. Schreibt eure weiteren Prompts und eigenen Änderungen bei der betroffenen Datei oder Zelle dazu. Ergänzt tatsächlich verwendete weitere Werkzeuge.

Für die korrigierte Downloadfassung lautete der zusätzliche Auftrag «mach mir nochmal das ganze Projekt mit dem korrigierten code». Codex hat die Dateiablage, Python-Importe, Paketlisten, Startanleitung und die zugehörigen Tests für den Upload einzelner Dateien angepasst.

## Was der Kurs verlangt

| Kriterium gemäss Group Project, Folie 4 | Zeigbarer Nachweis |
|---|---|
| 1 · Problem | Rankingwechsel zwischen 35 l und 10 l für dieselbe Startadresse |
| 2 · API oder Datenbank | Live-Preisabruf und gerichtete Strassenmatrix oder Fahrzeugauswahl per SQLite |
| 3 · Visualisierung | Nummerierte Karte, gestapelter Kostenvergleich, Preisprognose und Modellfehler |
| 4 · Interaktion | Füllstand ändern, Route wechseln, Kraftstoff und Fahrzeugdaten wählen |
| 5 · Eigenes ML trainieren und nutzen | Preisbäume aus der Gruppenarbeit, im Planer verwendet. Zusätzlich lokal reproduzierbarer Verbrauchsversuch. KI-Anteil konkret benennen. |
| 6 · Dokumentierter Code | Modulbeschreibungen, kommentierte Fachlogik, README, Notebook-Erklärungen und Tests |
| 7 · Beiträge und GenAI | Diese Matrix mit tatsächlichen Leistungen vervollständigen und im Video zeigen. Eigene Reflexion ergänzen. |
| 8 · Video | Bis zu vier Minuten mit kurzer Demo und echten Stimmen der Gruppe aufnehmen. |

Laut Gruppenauftrag lädt die Gruppe bis **Donnerstag, 10. Dezember 2026, 23:59 Uhr** den lauffähigen, dokumentierten Quellcode samt Ressourcen, das Video und eine gemeinsame Eigenständigkeitserklärung als Dateien in Canvas hoch. Prüft die Angaben in eurem eigenen Canvas-Kurs. Für die Erklärung die offizielle Kursvorlage verwenden. Der Leitfaden enthält einen zeitlich gegliederten Vorschlag für das Video.

## Daten- und Softwarequellen

- **Kursunterlagen.** Stephan Aier, Bernhard Bermeitinger und Simon Mayer, HSG, *Fundamentals and Methods of Computer Science*. *Group Project*, Folien 3–4 und 8–10. *Week 10 – Machine Learning 1*, Folien 14–17 (Evaluation), 29, 34–37 (Aufgabentyp, Repräsentation und Workflow), 42–43 (Datenteilung), 52–56 und 60–64 (k-NN und Skalierung), 65–69 (lineare Regression). Zugehörige Notebooks `FCS-BWL-10-MachineLearning-0-F.ipynb`, `FCS-BWL-10-MachineLearning-1-Fruits.ipynb` und `FCS-BWL-10-Cliffhanger-Amazon-AI.ipynb`.
- **Gruppenunterlagen.** `Projektplan_Tankstellen-Finder.pdf`, Stand 18.11.2026, besonders Abschnitte 1, 4 und 7. Ausgangscode `app.py`, `Vehicle_setup.py`, `tank_stop_planner_ors.py` und `tankerkönig_ml.py`. Gruppenmodell `THE_MODEL.joblib`. `testing_ml.ipynb`, Zelle 2 für die E10-Meldungen sowie Zellen 24–27 für den finalen Preistest und den Export (Python-Indizes ab 0).
- **Kraftstoffpreise.** Tankerkönig, Live- und historische Daten unter CC BY 4.0. Die CSV mit Preisfehlern fasst die Modellausgabe der Gruppe zusammen. Die BFT-CSV enthält die 20 im Notebook gezeigten Meldungen. Preise und Stationsbezeichnungen der Vergleichsdemo sind fiktiv. [Tankerkönig](https://www.tankerkoenig.de/) · [API und Nutzungsbedingungen](https://creativecommons.tankerkoenig.de/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de)
- **Routing und Geocoding.** HeiGIT openrouteservice und Pelias auf Basis von OpenStreetMap. Die App verwendet die aktuellen Dienstpfade unter `api.heigit.org`. In der lokalen Demo sind Routen und Distanzen illustrative Vorgaben. [HeiGIT API](https://api.heigit.org/) · [Dokumentation der Dienstpfade](https://ask.openrouteservice.org/t/deprecating-api-openrouteservice-org-in-favour-of-api-heigit-org/7912/)
- **Fahrzeugdaten.** Natural Resources Canada, *Fuel consumption ratings*, Modelljahre 1995–2014 (5-cycle) und 2015–2024. Beide Originaldateien liegen neben `app.py`. Der Katalog und die Verbrauchsschätzung leiten sich davon ab. Enthält Informationen, die unter der Open Government Licence – Canada bereitgestellt wurden. [Datensatz](https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64) · [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada)
- **Karte.** Geodaten © OpenStreetMap-Mitwirkende, ODbL. Die abgeleiteten Dateien `konstanz_strassen.json` und `konstanz_fluss.json` enthalten über die OSM-API ausgewählte Linien um Konstanz, ohne Tags und auf fünf Nachkommastellen gerundet. Diese Datenauszüge stehen unter ODbL 1.0 und liegen in maschinenlesbarer Form bei. Die generalisierte Bodensee-Kontur stammt aus *Natural Earth 1:10m Lakes*, Public Domain. [OpenStreetMap](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Natural Earth](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/)
- **Software.** Streamlit, scikit-learn, pandas, NumPy, Altair, Joblib und Requests gemäss `requirements.txt`. Leaflet 1.9.4 wird für die lokale Karte mitgeliefert, Lizenztext in `Leaflet-Lizenz.txt`. [Streamlit](https://streamlit.io/) · [scikit-learn](https://scikit-learn.org/) · [Leaflet](https://leafletjs.com/)
