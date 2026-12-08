"""Überprüfe den regulären Einstieg und den sichtbaren Datenquellenwechsel.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «ein besseres Layout der Website».
"""

import unittest

from projektpfade import PROJEKTORDNER
from streamlit.testing.v1 import AppTest


def widget(elements, label):
    return next(w for w in elements if w.label == label)


class StreamlitTest(unittest.TestCase):
    def test_demo_and_lab(self):
        app = AppTest.from_file(str(PROJEKTORDNER / "app.py"), default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("72,02 €" in m.value for m in app.markdown))
        widget(app.slider, "Aktueller Füllstand (%)").set_value(80).run()
        self.assertTrue(any("20,86 €" in m.value for m in app.markdown))
        widget(app.selectbox, "Verbrauch ermitteln").select("Fahrzeugkatalog").run()
        self.assertFalse(app.exception)
        self.assertIn("Marke", [w.label for w in app.selectbox])
        widget(app.selectbox, "Verbrauch ermitteln").select("ML-Schätzung").run()
        widget(app.radio, "Ansicht").set_value("Kurslabor").run()
        widget(app.radio, "Experiment").set_value("Fahrzeugverbrauch").run()
        self.assertFalse(app.exception)
        widget(app.radio, "Ansicht").set_value("Tankvergleich").run()
        widget(app.radio, "Datenquelle").set_value("Live").run()
        self.assertFalse(app.exception)
        self.assertFalse(any('class="tk-win"' in m.value for m in app.markdown))
