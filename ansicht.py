"""Darstellung von Geldbeträgen, Karte, Kosten und Modellergebnissen.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
"""

import json
from html import escape

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from planung import HORIZONS, forecast, horizon_time, time_comparison
from projektpfade import PROJEKTORDNER


def number(value, digits=2):
    """Deutschsprachige Ausgabe ohne Abhängigkeit von installierten System-Locales."""
    return f"{value:.{digits}f}".replace(".", ",")


def money(value):
    return number(value) + " €"


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def facts(items):
    """Drei Kennzahlen mit Einheiten, auch auf kleinen Bildschirmen lesbar."""
    html(
        '<div class="tk-facts">'
        + "".join(
            f"<div><small>{escape(label)}</small><strong>{escape(value)}</strong></div>"
            for label, value in items
        )
        + "</div>"
    )


@st.cache_data(show_spinner=False)
def map_template():
    markup = (PROJEKTORDNER / "karte.html").read_text(encoding="utf-8")
    for marker, name in (("__LEAFLET_CSS__", "leaflet.css"), ("__LEAFLET_JS__", "leaflet.js")):
        markup = markup.replace(marker, (PROJEKTORDNER / name).read_text(encoding="utf-8"))

    def geometry(filename, default):
        path = PROJEKTORDNER / filename
        return json.loads(path.read_bytes()) if path.exists() else default

    return (
        markup,
        geometry("bodensee.json", {}),
        geometry("konstanz_strassen.json", []),
        geometry("konstanz_fluss.json", []),
    )


def show_map(snapshot, offers):
    template, lake, roads, river = map_template()
    payload = {
        "start": snapshot.start,
        "end": snapshot.end,
        "startName": snapshot.start_name,
        "endName": snapshot.end_name,
        "demo": snapshot.demo,
        "line": snapshot.line,
        "lake": lake if snapshot.demo else {},
        "roads": roads if snapshot.demo else [],
        "river": river if snapshot.demo else [],
        "stations": [
            {
                "rank": i,
                "coord": o.station.point,
                "name": o.station.name,
                "cost": number(o.total),
                "price": number(o.station.price, 3),
            }
            for i, o in enumerate(offers, 1)
        ],
    }
    safe = json.dumps(payload, allow_nan=False).replace("<", r"\u003c")
    components.html(template.replace("__PAYLOAD__", safe), height=309)


def comparison_view(offers, snapshot, car, unreachable):
    """Zeige Sieger, überprüfbare Rechnung und Aufschlüsselung jeder Station."""
    if not offers:
        if car.litres == 0:
            st.info("Dein Tank ist voll. Für diesen Vergleich beträgt die Tankmenge 0 Liter.")
        elif unreachable:
            st.warning(
                f"Keine der {unreachable} gerouteten Stationen ist mit dem angegebenen Restinhalt erreichbar."
            )
        else:
            st.info(
                "Keine offene Station mit passendem Preis und Fahrstrecke gefunden. Bitte den Suchradius prüfen."
            )
        return
    best = offers[0]
    cols = st.columns([0.95, 1.17], gap="medium")
    suffix = "Mehrweg" if snapshot.end else "Hin- und Rückfahrt"
    with cols[0]:
        gap = (
            f"{money(offers[1].total - best.total)} weniger als Rang 2"
            if len(offers) > 1
            else "Einzige erreichbare Station in der Auswahl"
        )
        html(
            f'<section class="tk-win"><div><div class="tk-label">Günstigster erreichbarer Stopp</div>'
            f'<h2>{escape(best.station.name)}</h2><div class="tk-place">{escape(best.station.address)}</div></div>'
            f'<div><div class="tk-money">{money(best.total)}</div><div class="tk-detail">Tanken und {suffix}</div></div>'
            f'<div class="tk-foot">{gap}</div></section>'
        )
    with cols[1]:
        show_map(snapshot, offers)
    facts(
        [
            ("Tankmenge", f"{number(car.litres, 1)} l"),
            ("Verbrauch", f"{number(car.rate, 1)} l/100 km"),
            ("Reichweite ab Start", f"ca. {number(car.range_km, 0)} km"),
        ]
    )
    st.subheader("Stationen im Vergleich")
    st.caption(
        f"{len(offers)} erreichbare Station(en) · {unreachable} ausser Reichweite · Rangfolge nach ungerundeten Gesamtkosten."
    )
    heads = ["Rang", "Station", "Preis je Liter¹", suffix, "Tankkosten", "Fahrtkosten", "Gesamt"]
    rows = []
    for rank, o in enumerate(offers, 1):
        basis = (
            f"Modell · {o.model_min} min"
            if o.model_min
            else ("Beispielpreis" if snapshot.demo else "Gemeldet")
        )
        rows.append(
            f"<tr><td>{rank}</td><td><b>{escape(o.station.name)}</b><small>{number(o.station.eta, 0)} min bis zur Säule</small></td>"
            f"<td>{number(o.priced_at, 3)} €<small>{basis}</small></td><td>{number(o.station.charge_km, 1)} km</td>"
            f"<td>{money(o.purchase)}</td><td>{money(o.travel)}</td><td><strong>{money(o.total)}</strong></td></tr>"
        )
    html(
        '<div class="tk-scroll"><table class="tk-table"><thead><tr>'
        + "".join(f"<th>{t}</th>" for t in heads)
        + "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )
    st.caption(
        "¹ Je nach Einstellung gilt der Ausgangspreis oder die geschätzte Preisbasis bei Ankunft. Angezeigte Teilbeträge sind einzeln gerundet."
    )
    with st.expander("Tankkauf und Fahrtkosten als Diagramm"):
        shown = offers[:10]
        chart_rows = [
            {"Station": f"{i}. {o.station.name}", "Anteil": name, "Euro": amount}
            for i, o in enumerate(shown, 1)
            for name, amount in [("Tankkauf", o.purchase), ("Fahrt", o.travel)]
        ]
        order = [f"{i}. {o.station.name}" for i, o in enumerate(shown, 1)]
        plot(
            alt.Chart(pd.DataFrame(chart_rows))
            .mark_bar()
            .encode(
                x=alt.X("Euro:Q", stack="zero", title="Geschätzte Kosten (€)"),
                y=alt.Y("Station:N", sort=order, title=None),
                color=alt.Color(
                    "Anteil:N",
                    scale=alt.Scale(domain=["Tankkauf", "Fahrt"], range=["#51774e", "#c7773b"]),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["Station", "Anteil", alt.Tooltip("Euro:Q", format=".2f")],
            )
            .properties(height=max(130, 26 * len(shown)))
        )
        if len(offers) > 10:
            st.caption("Das Diagramm zeigt die ersten zehn Stationen des vollständigen Rankings.")
    with st.expander("So entsteht der erste Rang"):
        st.write(
            f"**Tankkauf** · {number(car.litres, 1)} l × {number(best.priced_at, 3)} €/l = **{money(best.purchase)}**"
        )
        st.write(
            f"**Fahrt** · {number(best.station.charge_km, 1)} km × {number(car.rate, 1)} l/100 km ÷ 100 × {number(best.priced_at, 3)} €/l = **{money(best.travel)}**"
        )
        st.write(
            "Im Umkreis zählt die gesamte Hin- und Rückfahrt. Auf einer geplanten Route zählt die zusätzliche Strecke gegenüber der direkten Verbindung. Der Kraftstoff für die Fahrt wird zum selben Literpreis bewertet wie die Tankfüllung. Zeit, Parkkosten und Verschleiss sind ausgeklammert."
        )


def plot(chart):
    """Nutze lokale Vega-Ressourcen von Streamlit und beschrifte die Achsen mit Einheiten."""
    st.altair_chart(
        chart.configure_view(stroke=None)
        .configure_axis(gridColor="#e1e6dc", labelColor="#42594c", titleColor="#334c3f")
        .configure(background="#fbfbf5"),
        width="stretch",
        theme=None,
    )


def forecast_view(offers, snapshot, car, fuel, models, scores):
    st.subheader("Jetzt fahren oder später tanken?")
    if not offers:
        st.info("Für den Zeitvergleich braucht es eine erreichbare Station und eine positive Tankmenge.")
        return
    selected = st.selectbox(
        "Station für den Zeitvergleich", [o.station for o in offers], format_func=lambda s: s.name
    )
    rows = []
    for h in HORIZONS:
        p, model_h = forecast(models, fuel, selected.price, h, snapshot.when)
        if model_h:
            rows.append(
                {
                    "Minuten": h,
                    "Modellpreis": p,
                    "Uhrzeit": horizon_time(snapshot.when, h).strftime("%d.%m. %H:%M"),
                }
            )
    if not rows:
        st.info(
            "Das Modell wurde mit Startzeiten von 07:00 bis 18:30 Uhr trainiert. Zu diesem Preisstand zeigt die App nur den Ausgangspreis."
        )
        return
    future = [r["Minuten"] for r in rows if r["Minuten"] > selected.eta]
    if not future:
        st.info("Die direkte Ankunft liegt jenseits der verfügbaren Warteoptionen.")
        return
    hs = st.select_slider(
        "Verglichener Tankzeitpunkt ab Preisstand",
        future,
        value=120 if 120 in future else future[0],
        format_func=lambda h: f"{h} min",
    )
    result = time_comparison(selected, car, fuel, models, snapshot.when, hs)
    clock = horizon_time(snapshot.when, hs).strftime("%d.%m., %H:%M Uhr")
    reason = (
        "Der Tank ist zu weniger als 25 % gefüllt."
        if car.level < 25
        else "Der erwartete Vorteil liegt unter 1,00 €."
        if result["ersparnis"] < 1
        else "Der Tank ist zu mindestens 25 % gefüllt und der erwartete Vorteil erreicht 1,00 €."
    )
    title = "Später tanken" if result["warten"] else "Jetzt losfahren"
    err = scores[(scores.fuel == fuel) & (scores.horizon_min == hs)].iloc[0]
    if err.mae_7m_ct >= err.mae_basis_ct:
        title = "Keine Warteempfehlung"
        reason = "Bei diesem Zeithorizont war die Fortschreibung des Ausgangspreises im dokumentierten Test genauer."
    html(f'<div class="tk-callout"><strong>{title}</strong><p>{reason}</p></div>')
    facts(
        [
            ("Verglichene Ankunft", clock),
            ("Prognose je Liter", number(result["preis"], 3) + " €"),
            ("Vorteil gegenüber sofortiger Abfahrt", money(result["ersparnis"])),
        ]
    )
    chart = (
        alt.Chart(pd.DataFrame(rows))
        .mark_line(color="#366348", point=True, strokeWidth=3)
        .encode(
            x=alt.X(
                "Minuten:Q",
                title="Minuten ab Preisstand",
                scale=alt.Scale(type="sqrt"),
                axis=alt.Axis(values=[45, 120, 240, 360, 720, 1440]),
            ),
            y=alt.Y("Modellpreis:Q", title="Prognose (€/l)", scale=alt.Scale(zero=False)),
            tooltip=["Uhrzeit", "Minuten", alt.Tooltip("Modellpreis:Q", format=".3f")],
        )
    )
    baseline = (
        alt.Chart(pd.DataFrame({"Preis": [selected.price]}))
        .mark_rule(color="#bd733f", strokeDash=[5, 4])
        .encode(y="Preis:Q")
    )
    plot((chart + baseline).properties(height=220))
    st.caption(
        f"Grün: unabhängige Modellprognosen aus demselben Preisstand. Gestrichelt: Ausgangspreis {number(selected.price, 3)} €/l. "
        f"November-Test bei {hs} min: mittlerer Modellfehler {number(err.mae_7m_ct)} ct/l, Fortschreibung {number(err.mae_basis_ct)} ct/l. "
        "Der mittlere Fehler ist keine Garantie für eine einzelne Fahrt. Die spätere Öffnung ist unbekannt."
    )


def laboratory(fuel, scores, report):
    st.subheader("Was leisten die Modelle?")
    topic = st.radio("Experiment", ["Tankpreis", "Fahrzeugverbrauch"], horizontal=True, key="labor")
    if topic == "Tankpreis":
        st.markdown(
            "**Zielgrösse** · Die Änderung des Preises in €/l bis zur Ankunft. "
            "Für jede Kraftstoffsorte und jeden 15-Minuten-Horizont lernt ein Entscheidungsbaum aus Uhrzeit und aktuellem Preis."
        )
        subset = scores[scores.fuel.eq(fuel)]
        h = st.selectbox("Testhorizont in Minuten", subset.horizon_min, index=1)
        row = subset[subset.horizon_min.eq(h)].iloc[0]
        facts(
            [
                ("Preis fortschreiben", f"{number(row.mae_basis_ct)} ct/l"),
                ("Preisbaum · 7 Monate", f"{number(row.mae_7m_ct)} ct/l"),
                ("Testbeispiele", f"{int(row.n):,}".replace(",", " ")),
            ]
        )
        long = subset.melt(
            id_vars=["horizon_min"],
            value_vars=["mae_7m_ct", "mae_basis_ct"],
            var_name="Modell",
            value_name="MAE",
        )
        long["Modell"] = long.Modell.map(
            {"mae_7m_ct": "Preisbaum", "mae_basis_ct": "Preis fortschreiben"}
        )
        plot(
            alt.Chart(long)
            .mark_line(point=True, strokeWidth=2.5)
            .encode(
                x=alt.X(
                    "horizon_min:O",
                    title="Vorhersagehorizont (Minuten)",
                    sort=sorted(subset.horizon_min),
                ),
                y=alt.Y("MAE:Q", title="Mittlerer absoluter Fehler (ct/l)"),
                color=alt.Color(
                    "Modell:N",
                    scale=alt.Scale(
                        domain=["Preisbaum", "Preis fortschreiben"], range=["#375e40", "#ab5c2a"]
                    ),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["Modell", "horizon_min", alt.Tooltip("MAE", format=".2f")],
            )
            .properties(height=230)
        )
        st.write(
            "Der MAE ist der Durchschnitt der absoluten Abweichungen. Kleinere Werte sind besser. "
            "Trainiert wurde von April bis Oktober 2026. Für den Test stammen Ausgangs- und Zielpreise aus November. "
            "Bei 24 Stunden war die Fortschreibung bei allen drei Sorten genauer."
        )
        st.caption(
            "Die dargestellten 24 Messpunkte stammen aus der gespeicherten Ausgabe des Gruppen-Notebooks. Die Tagesarchive für eine vollständige Wiederholung werden separat benötigt."
        )
        with st.expander("Eine Preisreihe vor dem Training ansehen"):
            obs = pd.read_csv(PROJEKTORDNER / "bft_konstanz_e10.csv")
            obs["Zeit"] = pd.to_datetime(obs.zeit).dt.tz_localize(None)
            plot(
                alt.Chart(obs)
                .mark_line(interpolate="step-after", color="#375e40", point=True)
                .encode(
                    x=alt.X(
                        "Zeit:T",
                        title="12. Oktober 2026 · Ortszeit Konstanz",
                        axis=alt.Axis(format="%H:%M"),
                    ),
                    y=alt.Y("eur_l:Q", title="E10 (€/l)", scale=alt.Scale(zero=False)),
                    tooltip=[
                        alt.Tooltip("Zeit:T", format="%H:%M"),
                        alt.Tooltip("eur_l:Q", format=".3f"),
                    ],
                )
                .properties(height=180)
            )
            st.caption(
                "20 Meldungen einer BFT-Station aus eurem Notebook. Zwischen zwei Meldungen wird der letzte Preis fortgeschrieben. Ein einzelner Tag belegt kein allgemeines Tagesmuster."
            )
    else:
        st.markdown(
            "**Zielgrösse** · Kombinierter Normverbrauch in l/100 km. Wie in der Früchteübung suchen wir ähnliche Objekte. "
            "Bei der Regression mitteln wir den Verbrauch der Nachbarn. Der Median im Lernbestand dient als einfacher Vergleich."
        )
        facts(
            [
                ("Lernen · 1995–2019", str(report["train"])),
                ("Auswahl · 2020–2021", str(report["validation"])),
                ("Test · 2022–2024", str(report["test"])),
            ]
        )
        frame = pd.DataFrame(
            {"Verfahren": list(report["test_mae"]), "MAE": list(report["test_mae"].values())}
        )
        plot(
            alt.Chart(frame)
            .mark_bar(color="#547749", cornerRadiusEnd=4)
            .encode(
                x=alt.X("MAE:Q", title="Mittlerer absoluter Fehler (l/100 km)"),
                y=alt.Y("Verfahren:N", sort=alt.SortField("MAE"), title=None),
                tooltip=["Verfahren", alt.Tooltip("MAE:Q", format=".3f")],
            )
            .properties(height=145)
        )
        st.write(
            "MinMax-Skalierung bringt Hubraum, Zylinderzahl und Modelljahr auf vergleichbare Skalen. "
            "Klasse, Kraftstoffkategorie und Getriebeart werden als Indikatorspalten kodiert. "
            "Der Validierungsfehler entscheidet über k. Nach der Auswahl wird mit den Modelljahren bis 2021 neu trainiert."
        )
        with st.expander("Modellwahl und Grenzen"):
            st.table(
                pd.DataFrame(
                    [(name, number(val, 3)) for name, val in report["valid_mae"].items()],
                    columns=["Kandidat", "MAE auf Validierung (l/100 km)"],
                ).set_index("Kandidat")
            )
            st.write(
                f"Ausgewählt wurde **{report['wahl']}**. Im Zukunftstest lag der Fehler bei "
                f"**{number(report['test_mae'][report['wahl']])} l/100 km**. Diesel trägt nur {report['gruppen']['D']['n']} Testvarianten bei. "
                "Kanadische Modellvarianten und Prüfwerte können vom Fahrzeug und vom Alltagsverbrauch in Deutschland abweichen. "
                "Verwandte Modellreihen können in mehreren Jahrgängen vorkommen."
            )
