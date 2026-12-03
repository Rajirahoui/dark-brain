"""Tests de la répartition : python3 -m unittest scripts/test_repartition.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import repartition as r  # noqa: E402

PALIERS = {"v": "🟢 doit marcher à 23h", "j": "🟡 entre 23h et 4h", "r": "🔴 peut sauter à 4h"}


def issue(num, pole, palier="v", deps=(), titre=None, qui=(), defi=False, corps=""):
    labels = [{"name": f"pole:{pole}"}] + ([{"name": "defi:x"}] if defi else [])
    body = (f"**Palier :** {PALIERS[palier]}\n\n## À faire\n{corps}\n\n"
            f"**Dépend de :** {', '.join(f'#{d}' for d in deps) or 'rien'}\n")
    return {"number": num, "title": titre or f"tâche {num}", "labels": labels,
            "assignees": [{"login": q} for q in qui], "body": body}


def profil(login, pole="front", cerveau=None, forces=()):
    return {"github": login, "prenom": login.capitalize(), "pole": pole, "cerveau": cerveau, "forces": list(forces)}


def nums(prop):
    return [t["num"] for t in prop["taches"]]


class Lecture(unittest.TestCase):
    def test_profil_frontmatter(self):
        p = r.lire_profil("---\nprenom: Léa\ngithub: lea\ncerveau: 03_CERVEAU_FRONT\npole: front\n"
                          "forces: [HTML/CSS, UI/UX]\n---\n")
        self.assertEqual(p, {"prenom": "Léa", "github": "lea", "cerveau": "03_CERVEAU_FRONT",
                             "pole": "front", "forces": ["HTML/CSS", "UI/UX"]})

    def test_tache_palier_deps(self):
        t = r.tache(issue(12, "back", "j", deps=(9, 10)))
        self.assertEqual((t["num"], t["pole"], t["palier"], t["deps"]), (12, "back", "j", [9, 10]))

    def test_ignore_sujet_et_sans_pole(self):
        self.assertIsNone(r.tache({"number": 4, "title": "Sujet", "labels": [{"name": "sujet"}],
                                   "assignees": [], "body": ""}))
        self.assertIsNone(r.tache({"number": 3, "title": "Accès @x", "labels": [], "assignees": [], "body": ""}))

    def test_force_vers_poles(self):
        self.assertEqual(r.poles_des_forces(["JavaScript/TypeScript"]), {"front", "back"})
        self.assertEqual(r.poles_des_forces(["réseau/infra/déploiement"]), {"infra"})


class Quota(unittest.TestCase):
    def test_premier_arrive_38_taches_8_places(self):
        issues = [issue(n, "back", "v" if n < 27 else "j") for n in range(5, 43)]  # 22 vertes, 16 jaunes
        prop = r.proposer([profil("lea", "back")], issues, "lea")
        self.assertEqual(prop["quota"], 5)
        self.assertEqual(len(prop["taches"]), 5)
        self.assertLessEqual(sum(1 for t in prop["taches"] if t["palier"] == "v"), 3)

    def test_relance_ne_donne_pas_plus(self):
        issues = [issue(n, "back", qui=("lea",) if n < 10 else ()) for n in range(5, 43)]
        self.assertEqual(r.proposer([profil("lea", "back")], issues, "lea")["quota"], 0)

    def test_dernier_arrive_prend_le_reste(self):
        autres = [f"m{i}" for i in range(7)]
        issues = [issue(n, "front", "j", qui=(autres[n % 7],)) for n in range(1, 36)]
        issues += [issue(n, "front", "j") for n in range(36, 43)]
        prop = r.proposer([profil("zoe")], issues, "zoe")
        self.assertEqual(nums(prop), list(range(36, 43)))


class Choix(unittest.TestCase):
    def test_pole_avant_le_reste(self):
        issues = [issue(n, "front") for n in range(1, 6)] + [issue(n, "back") for n in range(6, 11)]
        prop = r.proposer([profil("tom", "back", forces=["back (Node, Python…)"])], issues, "tom")
        self.assertTrue(all(t["pole"] == "back" for t in prop["taches"][:3]))

    def test_responsable_du_cerveau_prioritaire(self):
        issues = [issue(1, "design", "j"), issue(2, "front", "j"), issue(3, "front", "j")]
        prop = r.proposer([profil("ana", "front", "02_CERVEAU_DESIGN")], issues, "ana", equipe=3)
        self.assertEqual(nums(prop), [1])

    def test_tache_du_proprietaire_reservee(self):
        corps = "créer le token SonarCloud (propriétaire du repo)"
        issues = [issue(7, "infra", corps=corps), issue(8, "infra"), issue(9, "infra")]
        self.assertNotIn(7, nums(r.proposer([profil("tom", "infra")], issues, "tom", equipe=1)))
        self.assertEqual(nums(r.proposer([profil(r.PROPRIETAIRE, "polyvalent")], issues, r.PROPRIETAIRE,
                                         equipe=3))[0], 7)

    def test_jalon_reserve_au_responsable(self):
        issues = [issue(6, "design", titre="Maquette des écrans clés"), issue(31, "design", "j")]
        membres = [profil("ana", "design", "02_CERVEAU_DESIGN"), profil("tom", "design")]
        self.assertNotIn(6, nums(r.proposer(membres, issues, "tom", equipe=1)))
        self.assertIn(6, nums(r.proposer(membres, issues, "ana", equipe=1)))

    def test_jalon_libre_sans_responsable(self):
        issues = [issue(6, "design", titre="Maquette des écrans clés")]
        self.assertEqual(nums(r.proposer([profil("tom", "design")], issues, "tom", equipe=1)), [6])

    def test_chaine_de_dependances_gardee(self):
        issues = [issue(14, "back"), issue(16, "back", deps=(14,)), issue(20, "back"), issue(21, "back"),
                  issue(30, "back"), issue(31, "back")]
        prop = r.proposer([profil("tom", "back")], issues, "tom", equipe=3)  # quota 2
        self.assertEqual(nums(prop), [14, 16])

    def test_raisons_lisibles(self):
        issues = [issue(14, "back"), issue(16, "back", deps=(14,))]
        prop = r.proposer([profil("tom", "back", "04_CERVEAU_BACK")], issues, "tom", equipe=1)
        raisons = {t["num"]: t["raison"] for t in prop["taches"]}
        self.assertIn("responsable BACK", raisons[14])
        self.assertIn("suite de #14", raisons[16])


if __name__ == "__main__":
    unittest.main()
