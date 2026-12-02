"""Tests des clips de voix : python3 -m unittest scripts/ecran/test_voix.py"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import voix  # noqa: E402

LEA = {"prenom": "Léa", "slug": "lea"}


class FausseSynthese:
    def __init__(self, panne_au=None):
        self.appels, self.panne_au = [], panne_au

    def __call__(self, texte, chemin):
        self.appels.append(texte)
        if self.panne_au and len(self.appels) == self.panne_au:
            raise RuntimeError("HeyGen non connecté")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(texte)


class TestVoix(unittest.TestCase):
    def dossier(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        return d

    def test_phrases_par_membre(self):
        p = voix.phrases([LEA])
        self.assertEqual(p["case-lea"], "Léa coche une étape !")
        self.assertEqual(p["push-lea"], "Léa envoie du code !")
        self.assertEqual(p["fusion-lea"], "Léa fusionne dans méïne !")
        self.assertEqual(p["tache-lea"], "Léa termine une tâche ! Bien joué !")

    def test_phrases_fixes(self):
        p = voix.phrases([])
        self.assertEqual(p["cerveau-03"], "Cerveau Front : terminé !")
        self.assertEqual(p["palier-100"], "Cent pour cent ! Projet complet !")
        self.assertEqual(p["palier-50"], "Le projet passe à 50 % !")
        self.assertEqual(p["jalon-en-ligne"], "Jalon tenu ! L'appli est en ligne !")
        self.assertEqual(p["rafale"], "Et ça continue !")
        self.assertEqual(p["fusion-_"], "Fusion dans méïne !")
        self.assertTrue(all(re.fullmatch(r"[a-z0-9_-]+", c) for c in voix.phrases([LEA])))

    def test_generer_seulement_les_manquants(self):
        d, s = self.dossier(), FausseSynthese()
        self.assertEqual(voix.generer(d, {"a": "un", "b": "deux"}, s), ["a", "b"])
        self.assertEqual(voix.generer(d, {"a": "un", "b": "deux"}, s), [])
        self.assertEqual(voix.generer(d, {"a": "un", "b": "DEUX"}, s), ["b"])
        with open(os.path.join(d, "index.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["b"], {"fichier": "b.mp3", "texte": "DEUX", "voix": None})

    def test_generer_regenere_si_voix_change(self):
        d, s = self.dossier(), FausseSynthese()
        voix.generer(d, {"a": "un", "b": "deux"}, s, voix="x")
        self.assertEqual(voix.generer(d, {"a": "un", "b": "deux"}, s, voix="y"), ["a", "b"])

    def test_generer_garde_le_travail_fait(self):
        d = self.dossier()
        with self.assertRaises(RuntimeError):
            voix.generer(d, {"a": "un", "b": "deux"}, FausseSynthese(panne_au=2))
        with open(os.path.join(d, "index.json"), encoding="utf-8") as f:
            self.assertEqual(list(json.load(f)), ["a"])

    def test_trouver_tts_version_la_plus_haute(self):
        d = self.dossier()
        self.assertIsNone(voix.trouver_tts(d))
        for v in ("0.8.9", "0.8.145"):
            s = os.path.join(d, v, "skills", "media-use", "audio", "scripts")
            os.makedirs(s)
            open(os.path.join(s, "heygen-tts.mjs"), "w").close()
        self.assertEqual(voix.trouver_tts(d), os.path.join(d, "0.8.145", "skills", "media-use", "audio", "scripts", "heygen-tts.mjs"))

    def test_choisir_voix_fr(self):
        sortie = "id1\tPierre\tEnglish\nid2\tAmélie\tFrench\nid3\tLuc\tfr-FR\n"
        self.assertEqual(voix.choisir_voix_fr(sortie), "id2")
        self.assertIsNone(voix.choisir_voix_fr("id1\tPierre\tEnglish\n"))

    def test_erreur_heygen_lisible(self):
        d = self.dossier()
        script = os.path.join(d, "faux.mjs")
        with open(script, "w") as f:
            f.write('console.error("no API key found"); process.exit(1);\n')
        with self.assertRaises(RuntimeError) as e:
            voix.synthese_heygen(script, None)("Bonjour", os.path.join(d, "x.mp3"))
        self.assertIn("heygen auth login --oauth", str(e.exception))


if __name__ == "__main__":
    unittest.main()
