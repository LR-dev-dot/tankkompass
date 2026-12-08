"""Prüft die beiden Fälle, die beim Einzeldatei-Upload und beim ersten Start wichtig sind.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag «das ganze Projekt mit dem korrigierten code».
"""

import unittest
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from fahrzeuge import profiles
from packaging.requirements import Requirement
from projektpfade import PROJEKTORDNER


class ProjektTest(unittest.TestCase):
    def test_webpakete_lassen_sich_ohne_zweite_paketliste_laden(self):
        text = (PROJEKTORDNER / "requirements.txt").read_text(encoding="utf-8")
        pakete = [
            Requirement(zeile)
            for zeile in text.splitlines()
            if zeile.strip() and not zeile.lstrip().startswith("#")
        ]
        self.assertIn("streamlit", {paket.name for paket in pakete})
        for paket in pakete:
            with self.subTest(paket=paket.name):
                self.assertIn(version(paket.name), paket.specifier)

    def test_neues_profil_wird_beim_ersten_speichern_angelegt(self):
        with TemporaryDirectory() as ordner:
            datei = Path(ordner) / "data" / "eigene_profile.sqlite"
            self.assertEqual(profiles(path=datei), [])
            self.assertFalse(datei.parent.exists())
            profil = ("Kursauto", 6.4, 42.0, "e10")
            self.assertEqual(profiles(profil, datei), [profil])
            self.assertEqual(profiles(path=datei), [profil])
