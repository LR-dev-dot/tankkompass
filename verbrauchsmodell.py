"""Kursversuch zur Schätzung eines unbekannten Fahrzeugverbrauchs mit Regression.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «mehr auf die Theorie des Kurses eingehen».
"""

import json

import joblib
import pandas as pd
from fahrzeuge import read_ratings
from projektpfade import PROJEKTORDNER
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from threadpoolctl import threadpool_limits

NUM = ["jahr", "hubraum", "zylinder"]
CAT = ["klasse", "sorte", "getriebeart"]
FEATURES = NUM + CAT


def features(rows):
    """Stadt-, Autobahnverbrauch und CO₂ hängen direkt vom Ziel ab und bleiben ausgeschlossen."""
    return rows.assign(getriebeart=rows.getriebe.str.extract(r"^([A-Z]+)", expand=False))[FEATURES]


def pipeline(estimator):
    """Beide Transformationen lernen ihre Parameter ausschliesslich beim Fit auf Lerndaten."""
    prep = ColumnTransformer(
        [
            ("zahlen", MinMaxScaler(), NUM),
            ("gruppen", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT),
        ]
    )
    return make_pipeline(prep, estimator)


def experiment(rows):
    """Wähle k auf Modelljahren 2020/21. Erst nach der Auswahl folgt der Zukunftstest."""
    x, y = features(rows), rows.verbrauch
    train, valid, test = rows.jahr.le(2019), rows.jahr.between(2020, 2021), rows.jahr.ge(2022)
    candidates = {"Median": DummyRegressor(strategy="median"), "Lineare Regression": LinearRegression()}
    for k in (3, 7, 15):
        candidates[f"k-NN (k={k})"] = KNeighborsRegressor(n_neighbors=k, algorithm="brute")
    validation, results = {}, {}
    for name, estimator in candidates.items():
        model = pipeline(estimator).fit(x[train], y[train])
        validation[name] = float(mean_absolute_error(y[valid], model.predict(x[valid])))
    selected = min(validation, key=validation.get)
    best_knn = min((name for name in candidates if name.startswith("k-NN")), key=validation.get)
    # Die drei vorab definierten Modellfamilien bekommen denselben finalen Test.
    for name in ["Median", "Lineare Regression", best_knn]:
        model = pipeline(candidates[name]).fit(x[train | valid], y[train | valid])
        predicted = model.predict(x[test])
        results[name] = float(mean_absolute_error(y[test], predicted))
        if name == selected:
            winner = model
            errors = pd.DataFrame({"sorte": rows.sorte[test], "fehler": abs(y[test] - predicted)})
    groups = errors.groupby("sorte").fehler.agg(["size", "mean"])
    report = {
        "train": int(train.sum()),
        "validation": int(valid.sum()),
        "test": int(test.sum()),
        "valid_mae": validation,
        "test_mae": results,
        "wahl": selected,
        "gruppen": {
            k: {"n": int(row["size"]), "mae": float(row["mean"])} for k, row in groups.iterrows()
        },
        "klassen": sorted(x.klasse.unique()),
        "getriebe": sorted(x.getriebeart.unique()),
    }
    return winner, report


def train():
    """Speichere Modell und Messwerte aus demselben Lauf, damit die App beides zeigen kann."""
    with threadpool_limits(limits=1):
        model, report = experiment(read_ratings())
    joblib.dump(model, PROJEKTORDNER / "verbrauch.joblib", compress=3)
    (PROJEKTORDNER / "verbrauchstest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in report.items() if k not in ("klassen", "getriebe")}, indent=2))


if __name__ == "__main__":
    train()
