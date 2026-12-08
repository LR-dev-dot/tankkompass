# Tankkompass

Tankkompass beantwortet zwei Fragen für Autofahrende in Deutschland. Welche erreichbare Station kostet inklusive Anfahrt am wenigsten? Und lohnt es sich nach der Preisprognose, dort später zu tanken? Die deutschsprachige Streamlit-App startet mit einem durchspielbaren Beispiel in Konstanz.

## Die gemeinsame Website starten

Alle Dateien aus **Tankkompass-Komplett.zip** gehören direkt nebeneinander. Der Einstieg ist `app.py`. Die gleich daneben liegende `requirements.txt` enthält die vollständige Paketliste für die Website. `START_HIER.pdf` führt auf zwei Seiten durch den Upload und die erste Live-Suche.

1. Die neue ZIP im Finder unter **Downloads** doppelklicken und den frisch entpackten Ordner **Tankkompass-Komplett** öffnen. Wenn Safari ihn bereits entpackt hat, direkt den Ordner öffnen.
2. In eurem GitHub-Projekt **Add file → Upload files → choose your files** öffnen. Im entpackten Ordner eine Datei einmal anklicken und **⌘ + A** drücken. Unter Windows gilt **Strg + A**. Auf **Öffnen** klicken. Alle ausgewählten Dateien sind gewöhnliche Einzeldateien. [Upload für euer Repository](https://github.com/LR-dev-dot/tankkompass/upload/main)
3. Alle Dateien zusammen auf `main` mit **Commit changes** speichern. Gleichnamige Projektdateien erhalten damit die neue Fassung. Streamlit erkennt die Änderung und startet die bestehende App neu. [Eure Website](https://lr-dev-dot-tankkompass-app-dwbeib.streamlit.app) · [Wie Streamlit Aktualisierungen übernimmt](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
4. Bei einem neuen Streamlit-Projekt mit dem GitHub-Konto anmelden und **Create app → Yup, I have an app** wählen. Für eure Gruppe gelten **Repository** `LR-dev-dot/tankkompass`, **Branch** `main` und **Main file path** `app.py`. Unter **Advanced settings** Python **3.12** wählen und das Feld **Secrets** für den Demostart leer lassen. **Save → Deploy**. [Streamlit Community Cloud](https://share.streamlit.io/)
5. Sobald die Seite **Tankstellen vergleichen** zeigt, lässt sich die Demo testen. Mit **Share → Copy link** erhaltet ihr den Gruppenlink. Für eine private Website in den App-Einstellungen unter **Sharing** die Sichtbarkeit **Only specific people can view this app** wählen und die Gruppenmitglieder über **Share → Invite** einladen. [Streamlit-Hilfe zum Teilen](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)

## Auf dem eigenen Mac mit Conda starten

Für die gemeinsame Website reichen die obigen Schritte. Für eine lokale Vorführung zuerst den entpackten Projektordner im Terminal öffnen. Dazu `cd` und ein Leerzeichen tippen, den Ordner aus dem Finder ins Terminal ziehen und erst dann **Enter** drücken. `ls app.py requirements.txt` zeigt im richtigen Ordner beide Dateien an.

Auf einem Mac mit Conda diese Befehle nacheinander ausführen. Wenn die Umgebung `tankkompass` bereits Python 3.12 enthält, mit `conda activate tankkompass` beginnen.

```bash
conda create -n tankkompass python=3.12 pip -y
conda activate tankkompass
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Das Terminal gibt die lokale Adresse aus, meist `http://localhost:8501`. Mit **Control + C** lässt sich die lokale App beenden. Bei späteren Starts genügen der Wechsel in den Projektordner, das Aktivieren der Umgebung und der letzte Startbefehl.

**Windows mit Python 3.12.** Im entpackten Projektordner in PowerShell ausführen.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Die Installation benötigt Internet. Die lokale Demo verwendet mitgelieferte Preise, Modelle, Kartenlinien und den Fahrzeugkatalog.

### Ein Experiment für die Vorführung

1. Lasst **Demo**, **Im Umkreis**, **Super E10** und **5 km** eingestellt. Das Beispielfahrzeug hat einen 50-Liter-Tank und verbraucht 7 l/100 km. Bei 30 % Füllstand kauft ihr 35 l.
2. **Seerhein liegt mit 72,02 € auf Rang 1.** In Wollmatingen ist der Liter 2 Cent günstiger. Der längere Rundweg macht den Einkauf dort insgesamt 0,31 € teurer. Öffnet die Rechnung unter der Tabelle.
3. Erhöht den Füllstand auf **80 %**. Bei 10 l gewinnt **Paradies mit 20,86 €**. Die Anfahrt kostet dort rund 0,17 €. Stellt den Füllstand für den Zeitvergleich wieder auf 30 %.
4. Öffnet **Preisprognose**. Für Seerhein um 16:00 Uhr, zwei Stunden nach dem fiktiven Preisstand um 14:00 Uhr, beträgt der geschätzte Vorteil rund **1,68 €** gegenüber sofortiger Abfahrt. Die Empfehlung setzt mindestens 25 % Tankinhalt und 1 € Vorteil voraus. Den späteren Öffnungsstatus kennt die App nicht.
5. Wechselt ins **Kurslabor** und vergleicht beim Tankpreis 60 mit 1440 Minuten. Probiert beim Fahrzeug unter **Verbrauch und Tankgrösse** den **Fahrzeugkatalog** oder die **ML-Schätzung** aus.

### Live-Suche einrichten

Für aktuelle Preise trägt die Person, die die Website betreut, zwei Zugangsschlüssel ein. Alle Besucher können die fertig eingerichtete Live-Suche benutzen. Die Demo verwendet die mitgelieferten Beispieldaten.

- **Tankerkönig** liefert aktuelle Preise und Öffnungsstatus in Deutschland. Im Antrag die Kategorie **Forschung/Lehre**, den Projektzweck und die Website-Adresse angeben. Der Anbieter prüft den Antrag und schickt den Schlüssel per E-Mail. [Schlüssel beantragen](https://onboarding.tankerkoenig.de/)
- **HeiGIT** liefert Koordinaten und Fahrwege über Pelias und openrouteservice. Nach der Registrierung den vollständigen API-Schlüssel im Dashboard kopieren. [Konto erstellen](https://account.heigit.org/signup) · [Dashboard](https://account.heigit.org/)

In der Streamlit-Übersicht bei der App auf **⋮ → Settings → Secrets** klicken. Die beiden folgenden Zeilen einsetzen und die Platzhalter zwischen den geraden Anführungszeichen ersetzen. Echte Schlüssel bleiben in diesem geschützten Feld. [Streamlit-Übersicht](https://share.streamlit.io/)

```toml
ORS_API_KEY = "HIER_HEIGIT_EINFUEGEN"
TANKERKOENIG_API_KEY = "HIER_TANKERKOENIG_EINFUEGEN"
```

**Save** klicken. Auf der Website **Live → Im Umkreis → Super E10** wählen, **Konstanz** eingeben und **Live-Preise abrufen** anklicken. Die App zeigt die Abrufzeit in deutscher Ortszeit. Gleiche Suchen werden fünf Minuten zwischengespeichert. Lokale Installationen können auch die gleichnamigen Umgebungsvariablen oder eine private Streamlit-Secrets-Datei verwenden.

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

| Datei | Wofür ihr sie braucht |
|---|---|
| `app.py` | Eingaben, Suchablauf, Zustandsverwaltung und Streamlit-Oberfläche |
| `planung.py` und `demo.py` | Kostenformeln, Reichweite, Preis- und Warteentscheidung, nachvollziehbares Beispielszenario |
| `dienste.py` | Standort, Suchkreise, Stationsfilter und gerichtete Routenmatrix |
| `fahrzeuge.py` | Einheitliche CSV-Spalten, SQLite-Katalog und lokale Fahrzeugprofile |
| `verbrauchsmodell.py` | Training, Validierung und Test der Verbrauchsschätzung |
| `ansicht.py`, `stil.css` und `karte.html` | Ergebnisansicht, lokale interaktive Karte und Diagramme |
| `*.csv`, `fahrzeuge.sqlite`, `verbrauchstest.json` und `*.joblib` | Zwei Original-Fahrzeugdateien, SQLite-Katalog, veröffentlichte Messpunkte der Notebook-Ausgabe, Modelle |
| `Kurslabor.ipynb` | Vollständig mitgelieferter Versuch mit k-NN, linearer Regression und Median |
| `Preisprognose.ipynb` | Aufbereitete Endfassung der ursprünglichen Trainingszellen mit optionalem Archivdownload |
| `Projektleitfaden.pdf` | Rechenbeispiel, Lernziele, Modelltests und Vorschlag für die Videodemo |
| `Beitraege.md` | Ausfüllbare Beitragsmatrix, KI-Nachweis, Abgabe und Quellen |
| `test_*.py` | Wiederholbare Prüfungen des Rechenkerns, der API-Verträge und des App-Einstiegs |

## Daten, Training und Übertragbarkeit

**Verbrauch.** Die Fahrzeug-CSVs umfassen 27 913 Zeilen für Modelljahre 1995–2024. Die Sortencodes X, Z und D ergeben 26 776 passende Zeilen. Nach Entfernung von identischen Varianten bleiben 26 770. Der Katalog enthält kombinierte Prüfverbräuche. Tankgrösse, aktueller Füllstand und E10-Freigabe stehen dort nicht. Ein Katalogtreffer verwendet den publizierten Wert. Bei der ML-Schätzung sind die sechs Eingaben Modelljahr, Hubraum, Zylinder, Klasse, Kraftstoffkategorie und Getriebeart. Stadtverbrauch, Autobahnverbrauch, mpg und CO₂ sind eng mit der Zielgrösse verknüpft und werden ausgeschlossen.

Die Modellwahl erfolgt auf späteren Jahrgängen. Bis 2019 werden die Kandidaten trainiert, 2020–2021 entscheiden über das Verfahren und k. Danach werden die drei Modellfamilien auf den Jahrgängen bis 2021 neu gefittet und einmal auf 2022–2024 verglichen. Skalierung und One-Hot-Kodierung werden innerhalb der Pipeline gelernt. In diesem Test steht das spätere Modelljahr im Mittelpunkt. Ein Test mit komplett neuen Modellfamilien wäre eine andere Aufgabe.

**Spritpreis.** Der Gruppenexport umfasst 288 Entscheidungsbäume, einen pro Kraftstoff und 15-Minuten-Horizont von 15 Minuten bis 24 Stunden. Jeder Baum lernt die Änderung in €/l aus Abfahrtsminute und Ausgangspreis. Abfahrten im Trainingscode liegen von 07:00 bis 18:30 Uhr deutscher Ortszeit im Halbstundenraster. Unter 45 Minuten übernimmt die Anwendung den Ausgangspreis. Auch nach 24 Stunden oder ausserhalb dieses Tageszeitbereichs verwendet sie den Ausgangspreis. Innerhalb der Zeitspanne sind Minuten zwischen den Trainingszeitpunkten Näherungen.

April–Oktober 2026 lieferten die Lernbeispiele. Der Test betrifft November 2026. Jeder Zielzeitpunkt bleibt innerhalb des jeweiligen Abschnitts. Die Preisfortschreibung setzt die Änderung gleich null. Die App zeigt 24 im Notebook gespeicherte Fehlerwerte-Gruppen für acht ausgewählte Horizonte und drei Sorten. Die archivierten Rohdateien der 244 Tage wurden nicht mitgeliefert. Die Zahlen aus dem Preistest stammen deshalb aus der ursprünglichen Notebook-Ausgabe. Das vollständige Neutraining ist im zweiten Notebook beschrieben. Das frühere Notebook nutzt November auch für mehrere explorative Vergleiche. Ein weiterer unberührter Monat wäre ein strengerer Abschlusstest. Ein an der November-Auswertung orientierter Verzicht auf Warteempfehlungen bei schwachen Horizonten ist eine Produktregel. Ihre Entscheidungsqualität ist separat auf einem weiteren Zeitraum zu testen.

### Befehle für die Reproduktion

Im aktivierten Projektumfeld, vom Hauptordner aus.

```bash
python -m unittest discover -v
python -m fahrzeuge
python -m verbrauchsmodell
```

Der Katalogaufbau ersetzt die erzeugte Katalogdatei. Bei der ersten Speicherung eines Fahrzeugprofils legt die App den Ordner `data` an. Eigene Fahrzeugprofile werden in `data/eigene_profile.sqlite` gespeichert und sind innerhalb derselben Installation sichtbar. Der Verbrauchslauf erstellt `verbrauch.joblib` und `verbrauchstest.json` neu. Die ausgelieferte App verwendet bereits trainierte Modelle. Die scikit-learn-Version passt zum Gruppenexport.

Für Jupyter installiert ihr zusätzlich `python -m pip install -r notebook-pakete.txt` und startet `python -m jupyter lab`. Im Preisnotebook ist der Archivordner konfigurierbar. Bei vorhandenen Tagesdateien ist kein Download erforderlich. Die 244 historischen Tankerkönig-Tagesdateien können separat in `preisarchiv/` bereitgestellt werden. Ein Neulauf schreibt in `preistraining_ergebnis/`. Die App nutzt weiterhin den mitgelieferten Gruppenexport, bis ihr gezielt ein neues Modell samt passender Evaluation übernehmt.

## Kursunterlagen und Bewertungsnachweis

Die Zuordnung zu konkreten Kursfolien, die Ergebnisinterpretation und die Videodemo stehen im Projektleitfaden. Die Beiträge und der Einsatz von GenAI müssen den tatsächlichen Arbeiten der Gruppe entsprechen. Quellen, Nachweisvorlage und die noch persönlich zu erbringenden Abgabeteile findet ihr unter [Beiträge und Quellen](Beitraege.md).
