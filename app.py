"""Tankkompass – Streamlit-Webanwendung für Tankfahrten in Deutschland.
OpenAI ChatGPT (Codex), 07.12.2026. Wörtlicher Auftragsauszug: «Mehr Dokumentation, ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
Grundlage sind die Anwendung, das Preismodell und die Kursmaterialien der Gruppe. Siehe Beitraege.md.
"""

import json
import os
import sqlite3
from html import escape

import joblib
import pandas as pd
import streamlit as st
from ansicht import comparison_view, forecast_view, html, laboratory, number
from demo import demo_snapshot
from dienste import ServiceError, fetch_snapshot
from fahrzeuge import FUELS, GRADES, catalog, profiles
from planung import Car, compare
from projektpfade import PROJEKTORDNER
from threadpoolctl import threadpool_limits

TRANSMISSIONS = {
    "A": "Automatik",
    "AM": "Automatisiertes Schaltgetriebe",
    "AS": "Automatik mit Schaltmodus",
    "AV": "Stufenlose Automatik",
    "M": "Schaltgetriebe",
}
CLASS_NAMES = {
    "Compact": "Kompaktklasse",
    "Mid-size": "Mittelklasse",
    "Full-size": "Oberklasse",
    "Subcompact": "Kleinwagen",
    "Minicompact": "Kleinstwagen",
    "Two-seater": "Zweisitzer",
    "Sport utility vehicle": "SUV",
    "Sport utility vehicle: Small": "SUV, klein",
    "Sport utility vehicle: Standard": "SUV, Standard",
    "Station wagon: Small": "Kombi, klein",
    "Station wagon: Mid-size": "Kombi, mittel",
}


@st.cache_resource
def models():
    """Die App liest nur fest mitgelieferte, vom Projektteam ausgewählte Modellartefakte."""
    return joblib.load(PROJEKTORDNER / "THE_MODEL.joblib"), joblib.load(PROJEKTORDNER / "verbrauch.joblib")


@st.cache_data
def reports():
    return pd.read_csv(PROJEKTORDNER / "preisfehler_november.csv"), json.loads(
        (PROJEKTORDNER / "verbrauchstest.json").read_bytes()
    )


@st.cache_data(show_spinner=False)
def query(sql, params=()):
    return catalog(sql, params)


@st.cache_data(ttl=300, show_spinner=False, max_entries=96)
def live(address, destination, radius, fuel, limit, ors, tank):
    """Preisstand und Abrufzeit werden gemeinsam fünf Minuten zwischengespeichert."""
    return fetch_snapshot(address, destination, radius, fuel, limit, ors, tank)


def secret(name):
    """Lokal funktionieren Umgebungsvariablen und Streamlit Secrets mit denselben Namen."""
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, "")
    except FileNotFoundError:
        return ""


def vehicle_rate(fuel, model, report):
    """Katalogwert, eigene Messung oder klar gekennzeichnete ML-Schätzung."""
    saved = [p for p in profiles() if p[3] == fuel]
    methods = ["Eigener Wert", "Fahrzeugkatalog", "ML-Schätzung"] + (
        ["Gespeichertes Profil"] if saved else []
    )
    method = st.selectbox("Verbrauch ermitteln", methods)
    cap = 50.0
    if method == "Eigener Wert":
        rate = st.number_input("Verbrauch (l/100 km)", 0.5, 60.0, 7.0, 0.1, key="manual_rate")
    elif method == "Gespeichertes Profil":
        p = st.selectbox("Fahrzeugprofil", saved, format_func=lambda v: v[0])
        rate, cap = p[1:3]
    elif method == "Fahrzeugkatalog":
        grades = ("D", "D") if fuel == "diesel" else ("X", "Z")
        makes = query(
            "SELECT DISTINCT marke FROM fahrzeug WHERE sorte IN (?,?) ORDER BY marke", grades
        ).marke.tolist()
        make = st.selectbox(
            "Marke", makes, index=makes.index("Volkswagen") if "Volkswagen" in makes else 0
        )
        names = query(
            "SELECT DISTINCT modell FROM fahrzeug WHERE marke=? AND sorte IN (?,?) ORDER BY modell",
            (make, *grades),
        ).modell.tolist()
        name = st.selectbox("Modell", names, index=names.index("Golf") if "Golf" in names else 0)
        variants = query(
            "SELECT * FROM fahrzeug WHERE marke=? AND modell=? AND sorte IN (?,?) ORDER BY jahr DESC, hubraum, getriebe, verbrauch",
            (make, name, *grades),
        )
        year = st.selectbox("Modelljahr", variants.jahr.unique())
        records = variants[variants.jahr.eq(year)].to_dict("records")
        chosen = st.selectbox(
            "Motor und Getriebe",
            records,
            format_func=lambda v: (
                f"{number(v['hubraum'], 1)} l · {v['getriebe']} · {v['sorte']} · {number(v['verbrauch'], 1)} l/100 km"
            ),
        )
        rate = chosen["verbrauch"]
        st.caption(
            "Kombinierter kanadischer Prüfwert. Tankgrösse bitte selbst angeben. Benzinkategorie und E10-Freigabe laut Fahrzeughandbuch prüfen."
        )
    else:
        grade = (
            "D"
            if fuel == "diesel"
            else st.selectbox("Benzinkategorie laut Fahrzeugdaten", ["X", "Z"], format_func=GRADES.get)
        )
        year = st.number_input("Modelljahr", 1995, 2024, 2018)
        engine = st.number_input("Hubraum (l)", 0.6, 8.4, 2.0, 0.1)
        cyl = st.selectbox("Zylinder", [3, 4, 5, 6, 8, 10, 12, 16], index=1)
        cl = st.selectbox(
            "Fahrzeugklasse",
            report["klassen"],
            index=report["klassen"].index("Compact"),
            format_func=lambda k: CLASS_NAMES.get(k, k),
        )
        tr = st.selectbox("Getriebeart", report["getriebe"], format_func=TRANSMISSIONS.get)
        frame = pd.DataFrame(
            [
                {
                    "jahr": year,
                    "hubraum": engine,
                    "zylinder": cyl,
                    "klasse": cl,
                    "sorte": grade,
                    "getriebeart": tr,
                }
            ]
        )
        with threadpool_limits(limits=1):
            rate = float(model.predict(frame)[0])
        st.caption(
            f"ML-Schätzung · {number(rate, 1)} l/100 km. Modelltest und Vergleichswerte stehen im Kurslabor."
        )
    return rate, cap, method


def location_input(source, planned, radius, fuel):
    """Neue Live-Suchen nur auf Knopfdruck. Veraltete Eingaben erzeugen kein falsch beschriftetes Ergebnis."""
    if source == "Demo":
        return demo_snapshot(fuel, planned, radius)
    with st.form("live_search"):
        address = st.text_input("Startadresse in Deutschland", value="Konstanz").strip()
        dest = st.text_input("Zieladresse in Deutschland", value="Singen").strip() if planned else ""
        limit = st.selectbox(
            "Zu routende Stationen",
            [0, 10, 25],
            format_func=lambda n: (
                "Alle mit Preis und geöffnet" if n == 0 else f"{n} tiefste Literpreise"
            ),
        )
        go = st.form_submit_button("Live-Preise abrufen", type="primary")
    signature = address, dest, radius, fuel, limit, planned
    if go:
        st.session_state.pop("last_live", None)
        if not address or (planned and not dest):
            st.warning("Bitte die Adressfelder ausfüllen.")
        elif not (secret("ORS_API_KEY") and secret("TANKERKOENIG_API_KEY")):
            st.warning(
                "Die Live-Suche braucht zwei Schlüssel. Wer die Website betreut, trägt sie einmal in Streamlit unter Settings → Secrets ein. Für Beispielpreise wähle links Demo."
            )
        else:
            try:
                with st.spinner("Preise und Strassenverbindungen werden abgerufen …"):
                    snap = live(
                        address,
                        dest,
                        radius,
                        fuel,
                        limit,
                        secret("ORS_API_KEY"),
                        secret("TANKERKOENIG_API_KEY"),
                    )
                st.session_state.last_live = (signature, snap)
            except ServiceError as e:
                st.error(str(e))
    previous = st.session_state.get("last_live")
    return previous[1] if previous and previous[0] == signature else None


def main():
    st.set_page_config(
        page_title="Tankkompass · Tankstellen vergleichen", layout="wide", initial_sidebar_state="auto"
    )
    html("<style>" + (PROJEKTORDNER / "stil.css").read_text(encoding="utf-8") + "</style>")
    trees, consumption_model = models()
    scores, report = reports()
    with st.sidebar:
        html(
            '<div class="tk-brand"><span class="tk-mark" aria-hidden="true"><i></i></span>Tankkompass</div>'
        )
        st.subheader("Fahrt einstellen")
        source = st.radio("Datenquelle", ["Demo", "Live"], horizontal=True)
        kind = st.selectbox("Suchart", ["Im Umkreis", "Entlang einer Route"])
        planned = kind == "Entlang einer Route"
        fuel = st.radio("Kraftstoff", list(FUELS), format_func=FUELS.get, horizontal=True)
        radius = st.slider("Suchradius (km)", 1, 25, 5)
        st.caption(
            ("Beispielroute Konstanz → Singen" if planned else "Beispielstandort Konstanz")
            if source == "Demo"
            else "Suche nach geöffneten und erreichbaren Stationen mit Preisangabe."
        )
        snap = location_input(source, planned, radius, fuel)
        st.subheader("Fahrzeug und Tank")
        level = st.slider("Aktueller Füllstand (%)", 0, 100, 30, 5)
        with st.expander("Verbrauch und Tankgrösse"):
            rate, cap, method = vehicle_rate(fuel, consumption_model, report)
            capacity = st.number_input(
                "Tankgrösse (l)", 5.0, 200.0, float(cap), 1.0, key=f"cap_{method}_{cap}"
            )
            if method == "Eigener Wert":
                with st.form("save_profile"):
                    label = st.text_input("Profilname (optional)", max_chars=55)
                    st.caption(
                        "Gespeicherte Fahrzeugprofile sind für alle Nutzer dieser Installation sichtbar."
                    )
                    if st.form_submit_button("Profil speichern"):
                        try:
                            profiles((label, rate, capacity, fuel))
                            st.success("Fahrzeugprofil gespeichert.")
                        except sqlite3.IntegrityError:
                            st.warning("Dieser Profilname ist bereits vergeben.")
                        except (OSError, ValueError, sqlite3.OperationalError) as e:
                            st.warning(str(e))
        arrival = st.checkbox(
            "Preis bei Ankunft berücksichtigen",
            value=True,
            help="Ab 45 Minuten Fahrzeit, bis 24 Stunden und nur bei Startzeiten im Trainingsbereich.",
        )
        st.caption(f"{method} · {number(rate, 1)} l/100 km · {number(capacity, 0)}-Liter-Tank")
    car = Car(rate, capacity, level)
    place = (snap.start_name + (" → " + snap.end_name if planned else "")) if snap else "Deutschland"
    badge = "Demo · fiktive Preise" if source == "Demo" else "Live-Suche"
    html(
        f'<header class="tk-head"><div class="tk-line"><span class="tk-eyebrow">{escape(place)} · {FUELS[fuel]}</span>'
        f'<span class="tk-source"><i></i>{badge}</span></div><h1>Tankstellen vergleichen</h1>'
        "<p>Welche Station kostet dich mit Anfahrt am wenigsten?</p></header>"
    )
    with st.container(key="tk_navigation"):
        view = st.radio(
            "Ansicht",
            ["Tankvergleich", "Preisprognose", "Kurslabor"],
            horizontal=True,
            label_visibility="collapsed",
            key="view",
        )
    if view == "Kurslabor":
        laboratory(fuel, scores, report)
    elif snap is None:
        st.info(
            "Gib links eine Adresse ein und starte die Live-Suche. In der Demo kannst du sofort vergleichen."
        )
    else:
        offers, unreachable = compare(snap, car, fuel, trees, arrival)
        for note in snap.notes:
            st.info(note)
        if view == "Tankvergleich":
            comparison_view(offers, snap, car, unreachable)
        else:
            forecast_view(offers, snap, car, fuel, trees, scores)
        origin = (
            "Fiktive Stationen, Preise und Fahrwege für die Demo"
            if snap.demo
            else "Tankerkönig-Abruf · Strassenwege von HeiGIT"
        )
        st.caption(f"{origin} · Preisstand {snap.when:%d.%m.%Y, %H:%M} Uhr (Deutschland).")
    st.divider()
    st.caption(
        "Preisdaten: [Tankerkönig](https://www.tankerkoenig.de/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de) · "
        "Routen: [HeiGIT / openrouteservice](https://openrouteservice.org/) und [OpenStreetMap](https://www.openstreetmap.org/copyright) · "
        "Fahrzeugwerte: [Natural Resources Canada](https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64)"
    )


if __name__ == "__main__":
    main()
