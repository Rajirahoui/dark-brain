"""Tests de l'écran géant : python3 -m unittest scripts/ecran/test_ecran.py"""
import os
import sys
import unittest
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calcul  # noqa: E402

UTC1 = timezone(timedelta(hours=1))
T = datetime(2026, 12, 4, 1, 0, tzinfo=UTC1)


def iss(n, labels, state="OPEN", reason="", who=(), title="t", created="2026-12-03T17:00:00Z"):
    return {"number": n, "title": title, "state": state, "stateReason": reason,
            "assignees": [{"login": w} for w in who], "labels": [{"name": l} for l in labels],
            "createdAt": created}


def src(issues=(), membres=(), plans=(), prs=(), retards=None):
    return {"membres": list(membres), "issues": list(issues), "prs": list(prs),
            "retards": retards or {}, "plans": list(plans)}


def profil(prenom, github, cerveau):
    return {"prenom": prenom, "github": github, "cerveau": cerveau}


def cerveau(data, id_):
    return next(c for c in data["cerveaux"] if c["id"] == id_)


class TestCalcul(unittest.TestCase):
    def test_lire_profil(self):
        texte = "---\nprenom: Léa\ngithub: lea99\ncerveau: 03_CERVEAU_FRONT\npole: front\n---\n"
        self.assertEqual(calcul.lire_profil(texte), profil("Léa", "lea99", "03_CERVEAU_FRONT"))
        self.assertEqual(calcul.lire_profil("---\nprenom: Tom\n---\n"), profil("Tom", None, None))

    def test_etapes_ignore_le_code(self):
        texte = "- [x] a\n- [ ] b\n```\n- [ ] code\n```\n  - [X] c\n"
        self.assertEqual(calcul.etapes(texte), (2, 3, ["b"]))

    def test_issue_du_plan(self):
        self.assertEqual(calcul.issue_du_plan("# T\n\nIssue: #12\n"), 12)
        self.assertEqual(calcul.issue_du_plan("**Issue:** #5"), 5)
        self.assertIsNone(calcul.issue_du_plan("# T\n- [ ] a\n"))
        self.assertIsNone(calcul.issue_du_plan("\n" * 25 + "Issue: #3"))

    def test_date_du_plan(self):
        self.assertEqual(calcul.date_du_plan("docs/superpowers/plans/2026-12-03-7-x.md"), date(2026, 12, 3))
        self.assertIsNone(calcul.date_du_plan("plans/x.md"))

    def test_fusion_garde_la_plus_cochee(self):
        plans = [("p.md", "- [ ] a\n- [ ] b"), ("p.md", "- [x] a\n- [ ] b")]
        self.assertEqual(calcul.fusionner_plans(plans), {"p.md": "- [x] a\n- [ ] b"})

    def test_est_tache(self):
        self.assertTrue(calcul.est_tache(iss(1, ["pole:front"])))
        self.assertTrue(calcul.est_tache(iss(1, ["defi:eco"])))
        self.assertFalse(calcul.est_tache(iss(1, ["sujet"])))
        self.assertFalse(calcul.est_tache(iss(1, [], title="Accès @lea99")))
        self.assertFalse(calcul.est_tache(iss(1, ["pole:front"], title="Idée Plus tard")))
        self.assertFalse(calcul.est_tache(iss(1, ["pole:front"], state="CLOSED", reason="NOT_PLANNED")))

    def test_defi_compte_dans_06_et_son_pole(self):
        self.assertEqual(calcul.cerveaux_de(iss(1, ["pole:back", "defi:eco"])), ["04", "06"])

    def test_avancement(self):
        plan = ("docs/superpowers/plans/2026-12-03-2-x.md", "# X\n\nIssue: #2\n\n- [x] a\n- [ ] b\n- [ ] c\n- [ ] d\n")
        issues = [iss(1, ["pole:front"], state="CLOSED", reason="COMPLETED"),
                  iss(2, ["pole:front"], who=["lea99"]), iss(3, ["pole:back"])]
        d = calcul.construire(src(issues, plans=[plan]), T)
        self.assertEqual(d["global"], 42)
        self.assertEqual(cerveau(d, "00")["pct"], 42)
        self.assertEqual(cerveau(d, "03")["pct"], 63)
        self.assertEqual(cerveau(d, "04")["pct"], 0)
        self.assertEqual(d["compte"], {"finies": 1, "en_cours": 1, "libres": 1})
        t2 = next(t for t in d["taches"] if t["num"] == 2)
        self.assertEqual((t2["pct"], t2["etapes"], t2["cerveau"]), (25, ["b", "c", "d"], "03"))

    def test_deux_plans_meme_issue(self):
        a = ("docs/superpowers/plans/a.md", "Issue: #2\n- [x] a1\n- [ ] a2\n")
        b = ("docs/superpowers/plans/b.md", "Issue: #2\n- [ ] b1\n- [x] b2\n")
        t = calcul.construire(src([iss(2, ["pole:front"])], plans=[b, a]), T)["taches"][0]
        self.assertEqual((t["pct"], t["etapes"]), (50, ["a2", "b1"]))

    def test_login_sans_profil(self):
        d = calcul.construire(src([iss(2, ["pole:front"], who=["inconnu42"])]), T)
        self.assertEqual(d["taches"][0]["qui"], ["inconnu42"])

    def test_ordre_taches(self):
        d = calcul.construire(src([iss(1, ["pole:back"]), iss(5, ["pole:front"], who=["lea99"])]), T)
        self.assertEqual([t["num"] for t in d["taches"]], [5, 1])

    def test_etats_et_responsables(self):
        membres = [profil("Léa", "lea99", "03_CERVEAU_FRONT"), profil("Raji", "raji1", "00_CERVEAU_MERE")]
        issues = [iss(1, ["pole:design"], state="CLOSED", reason="COMPLETED"),
                  iss(2, ["pole:infra"]), iss(3, ["pole:front"], who=["lea99"])]
        d = calcul.construire(src(issues, membres), T)
        self.assertEqual((cerveau(d, "03")["resp"], cerveau(d, "00")["resp"]), ("Léa", "Raji"))
        self.assertEqual(cerveau(d, "02")["etat"], "fini")
        self.assertEqual(cerveau(d, "05")["etat"], "personne")
        self.assertEqual((cerveau(d, "03")["etat"], cerveau(d, "03")["actifs"]), ("actif", ["Léa"]))
        self.assertEqual((cerveau(d, "07")["etat"], cerveau(d, "07")["pct"]), ("vide", None))

    def test_aucune_tache(self):
        d = calcul.construire(src(), T)
        self.assertIsNone(d["global"])
        self.assertEqual([c["etat"] for c in d["cerveaux"]], ["vide"] * 8)
        self.assertEqual(d["taches"], [])


if __name__ == "__main__":
    unittest.main()
