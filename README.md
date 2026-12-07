# Tankkompass

Tankkompass beantwortet zwei Fragen für Autofahrende in Deutschland. Welche erreichbare Station kostet inklusive Anfahrt am wenigsten? Und lohnt es sich nach der Preisprognose, dort später zu tanken? Die deutschsprachige Streamlit-App startet mit einem durchspielbaren Beispiel in Konstanz.

## In drei Minuten zur Demo

Entpackt den Projektordner vollständig. Öffnet ein Terminal in dem Ordner, in dem `app.py` und `requirements.txt` liegen. Getestet mit Python 3.12. Die Installation benötigt Internet, der anschliessende Demobetrieb funktioniert lokal.

**macOS und Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Öffnet die von Streamlit angezeigte lokale Adresse. Normalerweise ist das `http://localhost:8501`. Die Startansicht enthält vier fiktive Stationen mit Beispielpreisen. Der eingezeichnete Strassenausschnitt ist echtes Kartenmaterial. Die Demo-Entfernungen und die Beispielroute sind für den Unterricht vorgegeben.

### Ein Experiment für die Vorführung

1. Lasst **Demo**, **Im Umkreis**, **Super E10** und **5 km** eingestellt. Das Beispielfahrzeug hat einen 50-Liter-Tank und verbraucht 7 l/100 km. Bei 30 % Füllstand kauft ihr 35 l.
2. **Seerhein liegt mit 72,02 € auf Rang 1.** In Wollmatingen ist der Liter 2 Cent günstiger. Der längere Rundweg macht den Einkauf dort insgesamt 0,31 € teurer. Öffnet die Rechnung unter der Tabelle.
3. Erhöht den Füllstand auf **80 %**. Bei 10 l gewinnt **Paradies mit 20,86 €**. Die Anfahrt kostet dort rund 0,17 €. Stellt den Füllstand für den Zeitvergleich wieder auf 30 %.
4. Öffnet **Preisprognose**. Für Seerhein um 16:00 Uhr, zwei Stunden nach dem fiktiven Preisstand um 14:00 Uhr, beträgt der geschätzte Vorteil rund **1,68 €** gegenüber sofortiger Abfahrt. Die Empfehlung setzt mindestens 25 % Tankinhalt und 1 € Vorteil voraus. Den späteren Öffnungsstatus kennt die App nicht.
5. Wechselt ins **Kurslabor** und vergleicht beim Tankpreis 60 mit 1440 Minuten. Probiert beim Fahrzeug unter **Verbrauch und Tankgrösse** den **Fahrzeugkatalog** oder die **ML-Schätzung** aus.

### Live-Suche einrichten

Für aktuelle Preise werden ein persönlicher Tankerkönig-Schlüssel und ein HeiGIT-Schlüssel für Pelias und openrouteservice benötigt. Registrierungs- und API-Informationen stehen bei [Tankerkönig](https://creativecommons.tankerkoenig.de/) und [HeiGIT](https://api.heigit.org/).

Kopiert `.streamlit/secrets.toml.example` nach `.streamlit/secrets.toml`. Tragt die Schlüssel rechts in die Anführungszeichen ein. Derselbe Name funktioniert als Umgebungsvariable oder in den Streamlit-Cloud-Secrets.

```toml
ORS_API_KEY = ""
TANKERKOENIG_API_KEY = ""
```

Startet die App nach dem Einrichten neu. Wählt **Live**, gebt Start und gegebenenfalls Ziel in Deutschland ein und klickt auf **Live-Preise abrufen**. Der angezeigte Preisstand ist die Abrufzeit. Gleiche Suchen bleiben fünf Minuten im Cache. Ein Ergebnis bleibt beim Einstellen des Fahrzeugs mit seinem ursprünglichen Zeitstempel sichtbar. Eine erneute Suche aktualisiert es nach Ablauf des Caches. Der Demo- und der Live-Modus haben getrennte Datenquellen.

Die Live-Suche verwendet gerichtete Strassenmatrizen. Standardmässig werden alle gefundenen offenen Stationen mit gültigem Preis der gewählten Sorte geroutet. Eine Begrenzung auf die günstigsten 10 oder 25 Literpreise ist wählbar. Bei langen Routen kann es zwischen den maximal acht Suchkreisen Lücken geben. Ausfälle und die gewählte Vorauswahl werden über der Ergebnistabelle angezeigt. Bei einem falschen Schlüssel oder ausgeschöpftem Kontingent erscheint eine Meldung. Für die Präsentation steht die lokale Demo bereit. Die Projektfassung wurde mit lokalen API-Testantworten geprüft. Ein Ende-zu-Ende-Abruf mit persönlichen Schlüsseln steht für eure Installation aus.

## Wie wird gerechnet?

| Grösse | Rechnung |
|---|---|
| Restreichweite in km | Tankgrösse × (Füllstand in % / 100) × 100 / Verbrauch |
| Geplante Tankmenge in l | Tankgrösse × (1 − Füllstand in % / 100) |
| Fahrstrecke im Umkreis | Hinfahrt + Rückfahrt, einschliesslich Einbahnstrassen |
| Fahrstrecke auf einer Route | max(0, Strecke Start → Station → Ziel − direkte Strecke Start → Ziel) |
| Gesamtkosten in € | (Tankmenge + Fahrstrecke × Verbrauch / 100) × Preisbasis |

Die Reichweite entscheidet anhand der **Hinfahrt bis zur Zapfsäule**. Die Tankmenge bezieht sich auf den eingegebenen Ausgangsfüllstand. Die Fahrkosten bewerten den zusätzlich verbrauchten Kraftstoff mit dem Preis der jeweiligen Station, wie im Projektplan vorgesehen. Dies unterscheidet sich von der gemeinsamen Median-Preisbasis der vorherigen App. Die Rechnung schätzt die wirtschaftlichen Kosten der Fahrt. Zeit, Verschleiss und weitere Stopps sind ausgeklammert. Angezeigte Eurobeträge sind gerundet. Rang und Summe verwenden die ungerundeten Werte.

Als Preisbasis gilt der Ausgangspreis. Bei aktivierter Ankunftsprognose gilt innerhalb des Einsatzbereichs die Modellschätzung. Für die direkte Ankunft wird auf das vorige 15-Minuten-Modell abgerundet. Das Ranking kennzeichnet die verwendete Basis pro Zeile. Der eigene Ansichtsteil für den Zeitvergleich vergleicht unabhängig von diesem Ranking-Schalter die modellierten Ankünfte an derselben Station.

## Wo findet ihr was?

| Datei oder Ordner | Wofür ihr ihn braucht |
|---|---|
| `app.py` | Eingaben, Suchablauf, Zustandsverwaltung und Streamlit-Oberfläche |
| `tankkompass/planung.py` und `demo.py` | Kostenformeln, Reichweite, Preis- und Warteentscheidung, nachvollziehbares Beispielszenario |
| `tankkompass/dienste.py` | Standort, Suchkreise, Stationsfilter und gerichtete Routenmatrix |
| `tankkompass/fahrzeuge.py` | Einheitliche CSV-Spalten, SQLite-Katalog und lokale Fahrzeugprofile |
| `tankkompass/verbrauchsmodell.py` | Training, Validierung und Test der Verbrauchsschätzung |
| `tankkompass/ansicht.py` und `assets/` | Ergebnisansicht, lokale interaktive Karte und Diagramme |
| `data/` und `modelle/` | Zwei Original-Fahrzeugdateien, SQLite-Katalog, veröffentlichte Messpunkte der Notebook-Ausgabe, Modelle |
| `training/Kurslabor.ipynb` | Vollständig mitgelieferter Versuch mit k-NN, linearer Regression und Median |
| `training/Preisprognose.ipynb` | Aufbereitete Endfassung der ursprünglichen Trainingszellen mit optionalem Archivdownload |
| `dokumentation/Projektleitfaden.pdf` | Rechenbeispiel, Lernziele, Modelltests und Vorschlag für die Videodemo |
| `dokumentation/Beitraege.md` | Ausfüllbare Beitragsmatrix, KI-Nachweis, Abgabe und Quellen |
| `tests/` | Wiederholbare Prüfungen des Rechenkerns, der API-Verträge und des App-Einstiegs |

## Daten, Training und Übertragbarkeit

**Verbrauch.** Die Fahrzeug-CSVs umfassen 27 913 Zeilen für Modelljahre 1995–2024. Die Sortencodes X, Z und D ergeben 26 776 passende Zeilen. Nach Entfernung von identischen Varianten bleiben 26 770. Der Katalog enthält kombinierte Prüfverbräuche. Tankgrösse, aktueller Füllstand und E10-Freigabe stehen dort nicht. Ein Katalogtreffer verwendet den publizierten Wert. Bei der ML-Schätzung sind die sechs Eingaben Modelljahr, Hubraum, Zylinder, Klasse, Kraftstoffkategorie und Getriebeart. Stadtverbrauch, Autobahnverbrauch, mpg und CO₂ sind eng mit der Zielgrösse verknüpft und werden ausgeschlossen.

Die Modellwahl erfolgt auf späteren Jahrgängen. Bis 2019 werden die Kandidaten trainiert, 2020–2021 entscheiden über das Verfahren und k. Danach werden die drei Modellfamilien auf den Jahrgängen bis 2021 neu gefittet und einmal auf 2022–2024 verglichen. Skalierung und One-Hot-Kodierung werden innerhalb der Pipeline gelernt. In diesem Test steht das spätere Modelljahr im Mittelpunkt. Ein Test mit komplett neuen Modellfamilien wäre eine andere Aufgabe.

**Spritpreis.** Der Gruppenexport umfasst 288 Entscheidungsbäume, einen pro Kraftstoff und 15-Minuten-Horizont von 15 Minuten bis 24 Stunden. Jeder Baum lernt die Änderung in €/l aus Abfahrtsminute und Ausgangspreis. Abfahrten im Trainingscode liegen von 07:00 bis 18:30 Uhr deutscher Ortszeit im Halbstundenraster. Unter 45 Minuten übernimmt die Anwendung den Ausgangspreis. Auch nach 24 Stunden oder ausserhalb dieses Tageszeitbereichs verwendet sie den Ausgangspreis. Innerhalb der Zeitspanne sind Minuten zwischen den Trainingszeitpunkten Näherungen.

April–Oktober 2026 lieferten die Lernbeispiele. Der Test betrifft November 2026. Jeder Zielzeitpunkt bleibt innerhalb des jeweiligen Abschnitts. Die Preisfortschreibung setzt die Änderung gleich null. Die App zeigt 24 im Notebook gespeicherte Fehlerwerte-Gruppen für acht ausgewählte Horizonte und drei Sorten. Die archivierten Rohdateien der 244 Tage wurden nicht mitgeliefert. Die Zahlen aus dem Preistest stammen deshalb aus der ursprünglichen Notebook-Ausgabe. Das vollständige Neutraining ist im zweiten Notebook beschrieben. Das frühere Notebook nutzt November auch für mehrere explorative Vergleiche. Ein weiterer unberührter Monat wäre ein strengerer Abschlusstest. Ein an der November-Auswertung orientierter Verzicht auf Warteempfehlungen bei schwachen Horizonten ist eine Produktregel. Ihre Entscheidungsqualität ist separat auf einem weiteren Zeitraum zu testen.

### Befehle für die Reproduktion

Im aktivierten Projektumfeld, vom Hauptordner aus.

```bash
python -m unittest discover -s tests -v
python -m tankkompass.fahrzeuge
python -m tankkompass.verbrauchsmodell
```

Der Katalogaufbau ersetzt die erzeugte Katalogdatei. Eigene Fahrzeugprofile werden getrennt in `data/eigene_profile.sqlite` gespeichert und sind innerhalb derselben Installation sichtbar. Der Verbrauchslauf erstellt `modelle/verbrauch.joblib` und `data/verbrauchstest.json` neu. Die ausgelieferte App verwendet bereits trainierte Modelle. Die scikit-learn-Version passt zum Gruppenexport.

Für Jupyter installiert ihr zusätzlich `python -m pip install -r training/requirements.txt` und startet `python -m jupyter lab`. Im Preisnotebook ist der Archivordner konfigurierbar. Bei vorhandenen Tagesdateien ist kein Download erforderlich. Ein Neulauf schreibt in `training/neulauf/`. Die App nutzt weiterhin den mitgelieferten Gruppenexport, bis ihr gezielt ein neues Modell samt passender Evaluation übernehmt.

## Kursunterlagen und Bewertungsnachweis

Die Zuordnung zu konkreten Kursfolien, die Ergebnisinterpretation und die Videodemo stehen im Projektleitfaden. Die Beiträge und der Einsatz von GenAI müssen den tatsächlichen Arbeiten der Gruppe entsprechen. Quellen, Nachweisvorlage und die noch persönlich zu erbringenden Abgabeteile findet ihr unter [Beiträge und Quellen](dokumentation/Beitraege.md).
