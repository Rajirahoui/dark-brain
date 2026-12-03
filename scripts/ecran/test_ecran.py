"""Tests de l'écran géant : python3 -m unittest scripts/ecran/test_ecran.py"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calcul  # noqa: E402
import serveur  # noqa: E402

UTC1 = timezone(timedelta(hours=1))
T = datetime(2026, 12, 4, 1, 0, tzinfo=UTC1)


def iss(n, labels, state="OPEN", reason="", who=(), title="t", created="2026-12-03T17:00:00Z"):
    return {"number": n, "title": title, "state": state, "stateReason": reason,
            "assignees": [{"login": w} for w in who], "labels": [{"name": l} for l in labels],
            "createdAt": created}


def src(issues=(), membres=(), plans=(), prs=(), retards=None, commits=None):
    return {"membres": list(membres), "issues": list(issues), "prs": list(prs),
            "retards": retards or {}, "plans": list(plans), "commits": commits or {}}


def profil(prenom, github, cerveau, slug=None):
    p = {"prenom": prenom, "github": github, "cerveau": cerveau}
    if slug:
        p["slug"] = slug
    return p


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


def h(jour, heure, minute=0):
    return datetime(2026, 12, jour, heure, minute, tzinfo=UTC1)


class TestAlertes(unittest.TestCase):
    def test_taches_libres(self):
        deux = calcul.alertes(src([iss(21, ["pole:front"]), iss(18, ["pole:pitch"])]), T)
        self.assertIn("2 tâches libres : #18, #21", deux)
        self.assertIn("1 tâche libre : #18", calcul.alertes(src([iss(18, ["pole:pitch"])]), T))

    def test_membre_sans_tache(self):
        membres = [profil("Yanis", "yan7", "07_CERVEAU_PITCH"), profil("Léa", "lea99", "03_CERVEAU_FRONT")]
        a = calcul.alertes(src([iss(3, ["pole:front"], who=["lea99"])], membres), T)
        self.assertIn("Yanis : aucune tâche en cours", a)
        self.assertNotIn("Léa : aucune tâche en cours", a)

    def test_responsables(self):
        membres = [profil("Léa", "lea99", "03_CERVEAU_FRONT"), profil("Tom", "tom7", "03_CERVEAU_FRONT")]
        a = calcul.alertes(src(membres=membres), T)
        self.assertIn("cerveau 03 FRONT revendiqué par Léa et Tom", a)
        self.assertIn("cerveau 07 PITCH sans responsable", a)

    def test_branche_en_retard(self):
        a = calcul.alertes(src(retards={"malik": 12, "lea": 10}), T)
        self.assertIn("branche malik : 12 commits de retard sur main", a)
        self.assertFalse([x for x in a if x.startswith("branche lea")])

    def test_maquette_apres_18h(self):
        s = src([iss(2, ["pole:design"], title="Maquette des écrans clés (/maquette)")])
        self.assertNotIn("Maquette pas finie (jalon 18h)", calcul.alertes(s, h(3, 17, 59)))
        self.assertIn("Maquette pas finie (jalon 18h)", calcul.alertes(s, h(3, 18)))

    def test_mise_en_ligne_apres_20h(self):
        s = src([iss(1, ["pole:infra"], title="Mise en ligne : déployer une page vide depuis main")])
        self.assertNotIn("Mise en ligne pas finie (jalon 20h)", calcul.alertes(s, h(3, 19, 59)))
        self.assertIn("Mise en ligne pas finie (jalon 20h)", calcul.alertes(s, h(3, 20)))

    def test_tache_apres_gel(self):
        s = src([iss(24, ["pole:front"], created="2026-12-04T02:10:00Z"),
                 iss(23, ["pole:front"], created="2026-12-04T01:50:00Z")])
        a = calcul.alertes(s, h(4, 4))
        self.assertIn("#24 créée après le gel de 3h", a)
        self.assertNotIn("#23 créée après le gel de 3h", a)

    def test_pr_ouvertes_fin(self):
        une = src(prs=[{"number": 30, "state": "OPEN", "mergedAt": None}])
        trois = src(prs=[{"number": n, "state": "OPEN", "mergedAt": None} for n in (30, 31, 32)])
        self.assertNotIn("1 PR ouverte à moins de 2 h de la fin", calcul.alertes(une, h(4, 5, 59)))
        self.assertIn("1 PR ouverte à moins de 2 h de la fin", calcul.alertes(une, h(4, 6, 30)))
        self.assertIn("3 PR ouvertes à moins de 2 h de la fin", calcul.alertes(trois, h(4, 6, 30)))

    def test_fusion_apres_gel_final(self):
        apres = src(prs=[{"number": 30, "state": "MERGED", "mergedAt": "2026-12-04T06:50:00Z"}])
        avant = src(prs=[{"number": 30, "state": "MERGED", "mergedAt": "2026-12-04T06:40:00Z"}])
        self.assertIn("PR #30 fusionnée après le gel de 7h45", calcul.alertes(apres, h(4, 8)))
        self.assertNotIn("PR #30 fusionnée après le gel de 7h45", calcul.alertes(avant, h(4, 8)))

    def test_plan_sans_issue(self):
        vieux = src(plans=[("docs/superpowers/plans/2026-11-24-x.md", "- [ ] a")])
        neuf = src(plans=[("docs/superpowers/plans/2026-12-03-x.md", "- [ ] a")])
        self.assertFalse([x for x in calcul.alertes(vieux, T) if x.startswith("plan sans")])
        self.assertIn("plan sans « Issue: » : 2026-12-03-x.md", calcul.alertes(neuf, T))

    def test_rien_avant_17h15(self):
        s = src([iss(18, ["pole:front"])], [profil("Yanis", "yan7", "07_CERVEAU_PITCH")])
        a = calcul.alertes(s, h(3, 17))
        self.assertFalse([x for x in a if x.startswith("1 tâche libre") or x.startswith("Yanis :")])

    def test_andon_en_premier(self):
        rouge = dict(src(), ci_app={"status": "completed", "conclusion": "failure"})
        self.assertEqual(calcul.alertes(rouge, T)[0], calcul.ANDON)
        for ci in (None, {"status": "completed", "conclusion": "success"}):
            self.assertNotIn(calcul.ANDON, calcul.alertes(dict(src(), ci_app=ci), T))

    def test_charge_par_membre(self):
        # 8 tâches ouvertes assignées pour une équipe de 8 : moyenne 1 ; Léa en a 3 (≥ 1 + 2), Tom 2.
        issues = [iss(n, ["pole:front"], who=["lea99"]) for n in (1, 2, 3)]
        issues += [iss(n, ["pole:back"], who=["tom7"]) for n in (4, 5)]
        issues += [iss(n, ["pole:back"], who=["sam"]) for n in (6, 7, 8)]
        a = calcul.alertes(src(issues, [LEA, TOM]), T)
        self.assertIn("Léa : 3 tâches, 2 de plus que la moyenne", a)
        self.assertFalse([x for x in a if x.startswith("Tom : 2 tâches")])

    def test_branche_appli_en_retard(self):
        a = calcul.alertes(dict(src(retards={"lea": 12}), retards_app={"lea": 11, "tom": 10}), T)
        self.assertIn("branche appli lea : 11 commits de retard sur main", a)
        self.assertIn("branche lea : 12 commits de retard sur main", a)
        self.assertFalse([x for x in a if x.startswith("branche appli tom")])

    def test_pr_appli_comptent_et_gel(self):
        s = dict(src(prs=[{"number": 30, "state": "OPEN", "mergedAt": None}]),
                 prs_app=[{"number": 30, "state": "OPEN", "mergedAt": None},
                          {"number": 31, "state": "MERGED", "mergedAt": "2026-12-04T06:50:00Z"}])
        self.assertIn("2 PR ouvertes à moins de 2 h de la fin", calcul.alertes(s, h(4, 6, 30)))
        a = calcul.alertes(s, h(4, 8))
        self.assertIn("PR appli #31 fusionnée après le gel de 7h45", a)
        self.assertNotIn("PR #31 fusionnée après le gel de 7h45", a)

    def test_construire_contient_les_alertes(self):
        self.assertIn("cerveau 00 MÈRE sans responsable", calcul.construire(src(), T)["alertes"])


def du_type(evts, type_):
    return [e for e in evts if e["type"] == type_]


LEA = profil("Léa", "lea99", "03_CERVEAU_FRONT", slug="lea")
TOM = profil("Tom", "tom7", "04_CERVEAU_BACK", slug="tom")
RAJI = profil("Raji", "raji1", "00_CERVEAU_MERE", slug="rajirahoui")
PLAN = "docs/superpowers/plans/2026-12-03-7-ecran.md"


class TestEvenements(unittest.TestCase):
    def test_premiere_collecte_rien(self):
        self.assertEqual(calcul.evenements(None, src(), T, set()), [])

    def test_case_cochee(self):
        avant = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, "Issue: #7\n- [ ] brancher la liste sur l'API\n")])
        apres = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, "Issue: #7\n- [x] brancher la liste sur l'API\n")])
        self.assertEqual(du_type(calcul.evenements(avant, apres, T, set()), "case"),
                         [{"type": "case", "rang": 1, "texte": "Léa a coché : brancher la liste sur l'API", "cles": [], "clip": "case-lea"}])

    def test_case_etapes_au_texte_identique(self):
        avant = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, "Issue: #7\n- [x] Step 5: Commit\n- [ ] Step 5: Commit\n")])
        apres = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, "Issue: #7\n- [x] Step 5: Commit\n- [x] Step 5: Commit\n")])
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, apres, T, set()), "case")],
                         ["Léa a coché : Step 5: Commit"])

    def test_case_sans_markdown_coupee_au_mot(self):
        etape = "**Step 4: GREEN** — `python3 -m unittest scripts/ecran/test_ecran.py` → `OK` puis on relance toute la suite"
        avant = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, f"Issue: #7\n- [ ] {etape}\n")])
        apres = src([iss(7, ["pole:front"], who=["lea99"])], [LEA], [(PLAN, f"Issue: #7\n- [x] {etape}\n")])
        texte = du_type(calcul.evenements(avant, apres, T, set()), "case")[0]["texte"]
        self.assertNotIn("*", texte)
        self.assertNotIn("`", texte)
        detail = texte.split(" : ", 1)[1]
        self.assertTrue(detail.endswith("…") and len(detail) <= 81)
        self.assertIn(detail[:-1].split(" ")[-1], etape.replace("`", "").replace("*", "").split(" "))

    def test_tache_finie_raison_vide_ou_doublon(self):
        avant = src([iss(7, ["pole:front"], who=["lea99"], title="écran")], [LEA])
        for raison in (None, "DUPLICATE"):
            apres = src([iss(7, ["pole:front"], state="CLOSED", reason=raison, who=["lea99"], title="écran")], [LEA])
            self.assertEqual(len(du_type(calcul.evenements(avant, apres, T, set()), "tache")), 1, raison)

    def test_case_deux_assignes(self):
        avant = src([iss(7, ["pole:front"], who=["lea99", "tom7"])], [LEA, TOM], [(PLAN, "Issue: #7\n- [ ] a\n")])
        apres = src([iss(7, ["pole:front"], who=["lea99", "tom7"])], [LEA, TOM], [(PLAN, "Issue: #7\n- [x] a\n")])
        texte = du_type(calcul.evenements(avant, apres, T, set()), "case")[0]["texte"]
        self.assertTrue(texte.startswith("Léa et Tom ont coché : "))

    def test_push_ignore_les_plans(self):
        avant = src(membres=[TOM])
        deux = src(membres=[TOM], commits={"tom": ["feat: x", "plan: avancement p", "fix: y"]})
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, deux, T, set()), "push")],
                         ["Tom a poussé 2 commits sur sa branche"])
        self.assertEqual(du_type(calcul.evenements(avant, src(membres=[TOM], commits={"tom": ["plan: avancement p"]}), T, set()), "push"), [])
        self.assertEqual(du_type(calcul.evenements(avant, src(membres=[TOM], commits={"main": ["feat"]}), T, set()), "push"), [])

    def test_fusion(self):
        pr = {"number": 30, "state": "OPEN", "mergedAt": None, "author": {"login": "raji1"}, "headRefName": "rajirahoui", "title": "x"}
        avant = src(membres=[RAJI], prs=[pr])
        apres = src(membres=[RAJI], prs=[dict(pr, state="MERGED", mergedAt="2026-12-04T00:10:00Z")])
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, apres, T, set()), "fusion")],
                         ["Raji a fusionné dans main"])

    def test_push_et_fusion_appli(self):
        pr = {"number": 30, "state": "OPEN", "mergedAt": None, "author": {"login": "tom7"}, "headRefName": "tom", "title": "x"}
        fusionnee = dict(pr, state="MERGED", mergedAt="2026-12-04T00:10:00Z")
        # Même numéro dans les deux repos : seule la PR appli vient d'être fusionnée.
        avant = dict(src(membres=[TOM], prs=[fusionnee]), prs_app=[pr])
        apres = dict(src(membres=[TOM], prs=[fusionnee]), prs_app=[fusionnee], commits_app={"tom": ["feat: a", "fix: b"]})
        evts = calcul.evenements(avant, apres, T, set())
        self.assertEqual([e["texte"] for e in du_type(evts, "fusion")], ["Tom a fusionné dans main de l'appli"])
        self.assertEqual([(e["texte"], e["clip"]) for e in du_type(evts, "push")],
                         [("Tom a poussé 2 commits sur l'appli", "push-tom")])

    def test_tache_finie(self):
        avant = src([iss(7, ["pole:front"], who=["lea99"], title="écran d'accueil")], [LEA])
        finie = src([iss(7, ["pole:front"], state="CLOSED", reason="COMPLETED", who=["lea99"], title="écran d'accueil")], [LEA])
        abandon = src([iss(7, ["pole:front"], state="CLOSED", reason="NOT_PLANNED", who=["lea99"], title="écran d'accueil")], [LEA])
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, finie, T, set()), "tache")],
                         ["Léa a fini la tâche 7, écran d'accueil"])
        self.assertEqual(du_type(calcul.evenements(avant, abandon, T, set()), "tache"), [])

    def test_cerveau_100(self):
        avant = src([iss(1, ["pole:front"])])
        apres = src([iss(1, ["pole:front"], state="CLOSED", reason="COMPLETED")])
        self.assertEqual(du_type(calcul.evenements(avant, apres, T, set()), "cerveau"),
                         [{"type": "cerveau", "rang": 5, "texte": "Cerveau FRONT terminé !", "cles": ["cerveau:03"], "clip": "cerveau-03"}])
        self.assertEqual(du_type(calcul.evenements(avant, apres, T, {"cerveau:03"}), "cerveau"), [])

    def test_palier_le_plus_haut(self):
        def taches(fermees):
            return src([iss(n, ["pole:back"], state="CLOSED" if n <= fermees else "OPEN", reason="COMPLETED" if n <= fermees else "")
                        for n in range(1, 6)])
        self.assertEqual(du_type(calcul.evenements(taches(1), taches(4), T, set()), "palier"),
                         [{"type": "palier", "rang": 6, "texte": "Le projet est à 75 % !",
                           "cles": ["palier:25", "palier:50", "palier:75"], "clip": "palier-75"}])
        self.assertEqual(du_type(calcul.evenements(taches(3), taches(2), T, set()), "palier"), [])
        self.assertEqual(du_type(calcul.evenements(taches(2), taches(3), T, {"palier:50"}), "palier"), [])

    def test_jalon_avant_l_heure(self):
        avant = src([iss(1, ["pole:infra"], title="Mise en ligne : déployer une page vide")])
        apres = src([iss(1, ["pole:infra"], state="CLOSED", reason="COMPLETED", title="Mise en ligne : déployer une page vide")])
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, apres, h(3, 19, 30), set()), "jalon")],
                         ["Jalon tenu : appli en ligne avant 20 h !"])
        self.assertEqual(du_type(calcul.evenements(avant, apres, h(3, 20, 5), set()), "jalon"), [])

    def test_jalon_taches(self):
        avant = src([iss(1, ["pole:front"]), iss(2, ["pole:back"])], [LEA, TOM])
        apres = src([iss(1, ["pole:front"], who=["lea99"]), iss(2, ["pole:back"], who=["tom7"])], [LEA, TOM])
        self.assertEqual([e["texte"] for e in du_type(calcul.evenements(avant, apres, h(3, 17), set()), "jalon")],
                         ["Jalon tenu : chacun a sa tâche avant 17 h 15 !"])

    def test_tri_par_rang(self):
        pr = {"number": 30, "state": "OPEN", "mergedAt": None, "author": {"login": "lea99"}, "headRefName": "lea", "title": "x"}
        avant = src([iss(7, ["pole:front"], who=["lea99"]), iss(8, ["pole:back"])], [LEA], prs=[pr])
        apres = src([iss(7, ["pole:front"], state="CLOSED", reason="COMPLETED", who=["lea99"]), iss(8, ["pole:back"])], [LEA],
                    prs=[dict(pr, state="MERGED", mergedAt="2026-12-04T00:10:00Z")])
        evts = calcul.evenements(avant, apres, T, set())
        rangs = [e["rang"] for e in evts]
        self.assertEqual(rangs, sorted(rangs, reverse=True))
        types = [e["type"] for e in evts]
        self.assertLess(types.index("tache"), types.index("fusion"))

    def test_clip_personne(self):
        pr = {"number": 30, "state": "OPEN", "mergedAt": None, "author": {"login": "raji1"}, "headRefName": "rajirahoui", "title": "x"}
        avant = src([iss(7, ["pole:front"], who=["lea99"]), iss(8, ["pole:back"])], [LEA, TOM, RAJI],
                    [(PLAN, "Issue: #7\n- [ ] a\n")], prs=[pr])
        apres = src([iss(7, ["pole:front"], state="CLOSED", reason="COMPLETED", who=["lea99"]), iss(8, ["pole:back"])],
                    [LEA, TOM, RAJI], [(PLAN, "Issue: #7\n- [x] a\n")],
                    prs=[dict(pr, state="MERGED", mergedAt="2026-12-04T00:10:00Z")], commits={"tom": ["feat: x"]})
        clips = {e["type"]: e["clip"] for e in calcul.evenements(avant, apres, T, set())}
        self.assertEqual((clips["case"], clips["push"], clips["fusion"], clips["tache"]),
                         ("case-lea", "push-tom", "fusion-rajirahoui", "tache-lea"))

    def test_clip_generique(self):
        pr = {"number": 30, "state": "OPEN", "mergedAt": None, "author": {"login": "inconnu42"}, "headRefName": "x", "title": "x"}
        avant = src([iss(7, ["pole:front"], who=["lea99", "tom7"])], [LEA, TOM], [(PLAN, "Issue: #7\n- [ ] a\n")], prs=[pr])
        apres = src([iss(7, ["pole:front"], who=["lea99", "tom7"])], [LEA, TOM], [(PLAN, "Issue: #7\n- [x] a\n")],
                    prs=[dict(pr, state="MERGED", mergedAt="2026-12-04T00:10:00Z")], commits={"feature-x": ["feat: x"]})
        clips = {e["type"]: e["clip"] for e in calcul.evenements(avant, apres, T, set())}
        self.assertEqual((clips["case"], clips["fusion"], clips["push"]), ("case-_", "fusion-_", "push-_"))

    def test_clip_objectifs(self):
        avant = src([iss(1, ["pole:infra"], title="Mise en ligne : déployer")])
        apres = src([iss(1, ["pole:infra"], state="CLOSED", reason="COMPLETED", title="Mise en ligne : déployer")])
        clips = {e["type"]: e["clip"] for e in calcul.evenements(avant, apres, h(3, 19), set())}
        self.assertEqual((clips["cerveau"], clips["palier"], clips["jalon"]), ("cerveau-05", "palier-100", "jalon-en-ligne"))

    def test_deja_initial_couvre_ce_qui_est_vrai(self):
        s = src([iss(1, ["pole:design"], state="CLOSED", reason="COMPLETED", title="Maquette des écrans clés"),
                 iss(2, ["pole:back"], state="CLOSED", reason="COMPLETED"), iss(3, ["pole:back"]), iss(4, ["pole:back"])])
        deja = calcul.deja_initial(s, T)
        self.assertLessEqual({"palier:25", "palier:50", "cerveau:02", "jalon:maquette"}, deja)
        self.assertNotIn("palier:75", deja)


class TestServeur(unittest.TestCase):
    def test_branches_distantes(self):
        sortie = "origin\norigin/HEAD\norigin/main\norigin/lea\norigin/lea/fix\n"
        self.assertEqual(serveur.branches_distantes(sortie), ["main", "lea", "lea/fix"])

    def test_cache_initial(self):
        c = serveur.cache_initial(T)
        self.assertIsNone(c["maj"])
        self.assertIsNone(c["global"])
        self.assertEqual(len(c["cerveaux"]), 8)

    def test_rafraichir_succes(self):
        cache = {}
        serveur.rafraichir(cache, src, T)
        self.assertEqual((cache["maj"], cache["erreur"]), ("2026-12-04T01:00:00+01:00", None))

    def test_rafraichir_echec_garde_les_donnees(self):
        cache = {"global": 40, "maj": "X", "erreur": None}

        def panne():
            raise RuntimeError("hors ligne")

        with contextlib.redirect_stderr(io.StringIO()) as log:
            serveur.rafraichir(cache, panne, T)
        self.assertEqual(cache, {"global": 40, "maj": "X", "erreur": "hors ligne"})
        self.assertIn("hors ligne", log.getvalue())

    def test_rafraichir_echec_montre_stderr(self):
        cache = {}

        def gh_deconnecte():
            raise subprocess.CalledProcessError(1, ["gh", "issue", "list"], stderr="please run:  gh auth login\n")

        with contextlib.redirect_stderr(io.StringIO()):
            serveur.rafraichir(cache, gh_deconnecte, T)
        self.assertEqual(cache["erreur"], "please run:  gh auth login")

    def test_cache_initial_sans_alertes(self):
        self.assertEqual(serveur.cache_initial(T)["alertes"], [])

    def test_lister_noms_accentues(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "docs/superpowers/plans"))
            with open(os.path.join(d, "docs/superpowers/plans/2026-12-03-7-écran.md"), "w", encoding="utf-8") as f:
                f.write("Issue: #7\n")
            for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
                subprocess.run(["git", *cmd], cwd=d, check=True, capture_output=True)
            self.assertEqual(serveur.lister(d, "HEAD", "docs/superpowers/plans/"),
                             ["docs/superpowers/plans/2026-12-03-7-écran.md"])

    def test_run_tolere_un_fichier_non_utf8(self):
        sortie = serveur._run(ICI, sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'a\\xffb')")
        self.assertEqual(sortie, "a�b")

    def test_serveur_sert_json_et_page(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
            f.write("<p>ok</p>")
        srv = serveur.creer_serveur(0, {"global": 7}, f.name)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            self.assertEqual(srv.server_address[0], "127.0.0.1")
            with urllib.request.urlopen(base + "/data.json") as r:
                self.assertEqual(json.load(r), {"global": 7})
            with urllib.request.urlopen(base + "/?horloge=x") as r:
                self.assertEqual(r.status, 200)
                self.assertIn("ok", r.read().decode())
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(base + "/x")
            self.assertEqual(e.exception.code, 404)
            e.exception.close()
        finally:
            srv.shutdown()
            srv.server_close()
            os.unlink(f.name)

    def test_demo_json_valide(self):
        with open(os.path.join(ICI, "demo.json"), encoding="utf-8") as f:
            d = json.load(f)
        self.assertEqual((len(d["taches"]), len(d["cerveaux"])), (12, 8))
        for cle in ("global", "compte", "alertes"):
            self.assertIn(cle, d)


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "init.defaultBranch=main", *args],
                          cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class TestSons(unittest.TestCase):
    def depot(self):
        """origin bare + clone ; lea a « feat: a » (tête T0) ; puis main reçoit « feat: autre », lea fusionne main,
        ajoute « plan: avancement p » et « feat: b », pousse. Renvoie (clone, T0)."""
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        git(d, "init", "-q", "--bare", "origin.git")
        git(d, "clone", "-q", "origin.git", "w")
        w = os.path.join(d, "w")
        n = [0]

        def commit(msg):
            n[0] += 1
            with open(os.path.join(w, f"f{n[0]}.txt"), "w") as f:
                f.write(msg)
            git(w, "add", "-A")
            git(w, "commit", "-qm", msg)

        commit("init")
        git(w, "push", "-q", "origin", "HEAD:main")
        git(w, "switch", "-q", "-c", "lea")
        commit("feat: a")
        git(w, "push", "-q", "origin", "lea")
        git(w, "fetch", "-q", "origin")
        t0 = git(w, "rev-parse", "origin/lea")
        git(w, "switch", "-q", "-c", "autre", "origin/main")
        commit("feat: autre")
        git(w, "push", "-q", "origin", "HEAD:main")
        git(w, "switch", "-q", "lea")
        git(w, "fetch", "-q", "origin")
        git(w, "merge", "-q", "--no-edit", "origin/main")
        commit("plan: avancement p")
        commit("feat: b")
        git(w, "push", "-q", "origin", "lea")
        git(w, "fetch", "-q", "origin")
        return w, t0

    def test_tetes(self):
        self.assertEqual(serveur.tetes("origin 1\norigin/HEAD aa\norigin/main bb\norigin/lea cc\n"),
                         {"main": "bb", "lea": "cc"})

    def test_nouveaux_commits_sans_main_ni_fusion(self):
        w, t0 = self.depot()
        self.assertEqual(serveur.nouveaux_commits(w, "lea", t0), ["feat: b", "plan: avancement p"])

    def test_nouveaux_commits_tete_inconnue(self):
        w, _ = self.depot()
        self.assertEqual(serveur.nouveaux_commits(w, "lea", "0" * 40), serveur.nouveaux_commits(w, "lea", None))
        self.assertEqual(serveur.nouveaux_commits(w, "lea", None), ["feat: b", "plan: avancement p", "feat: a"])

    def test_ajouter_evenements_numerote_et_borne(self):
        cache, m = {}, serveur.memoire_vide()
        for i in range(60):
            serveur.ajouter_evenements(cache, m, [{"type": "case", "rang": 1, "texte": str(i), "cles": [f"k{i}"]}])
        self.assertEqual([e["id"] for e in cache["evenements"]], list(range(11, 61)))
        self.assertEqual((m["id"], "k0" in m["deja"]), (60, True))

    def test_ajouter_evenements_heure(self):
        cache, m = {}, serveur.memoire_vide()
        serveur.ajouter_evenements(cache, m, [{"type": "case", "rang": 1, "texte": "x", "cles": []}], heure="01:18")
        self.assertEqual(cache["evenements"][0]["heure"], "01:18")
        ouverte = src([iss(7, ["pole:front"]), iss(8, ["pole:back"])])
        fermee = src([iss(7, ["pole:front"], state="CLOSED", reason="COMPLETED"), iss(8, ["pole:back"])])
        cache, m = {}, serveur.memoire_vide()
        serveur.rafraichir(cache, lambda: ouverte, T, memoire=m)
        serveur.rafraichir(cache, lambda: fermee, T, memoire=m)
        self.assertEqual({e["heure"] for e in cache["evenements"]}, {"01:00"})

    def test_premiere_collecte_initialise_deja(self):
        s = src([iss(n, ["pole:back"], state="CLOSED" if n <= 3 else "OPEN", reason="COMPLETED" if n <= 3 else "")
                 for n in range(1, 6)])
        cache, m = {}, serveur.memoire_vide()
        serveur.rafraichir(cache, lambda: s, T, memoire=m)
        self.assertEqual(cache.get("evenements", []), [])
        self.assertIn("palier:50", m["deja"])

    def test_echec_entre_deux_collectes_sans_doublon(self):
        ouverte = src([iss(7, ["pole:front"]), iss(8, ["pole:back"])])
        fermee = src([iss(7, ["pole:front"], state="CLOSED", reason="COMPLETED"), iss(8, ["pole:back"])])

        def panne():
            raise RuntimeError("hors ligne")

        cache, m = {}, serveur.memoire_vide()
        with contextlib.redirect_stderr(io.StringIO()):
            for collecteur in (lambda: ouverte, panne, lambda: fermee):
                serveur.rafraichir(cache, collecteur, T, memoire=m)
        apres3 = list(cache["evenements"])
        self.assertEqual([e["type"] for e in apres3].count("tache"), 1)
        serveur.rafraichir(cache, lambda: fermee, T, memoire=m)
        self.assertEqual(cache["evenements"], apres3)

    def test_collecter_appli_sans_clone(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        self.assertEqual(serveur.collecter_appli(os.path.join(d, "app"), {"prs_app": [{"number": 1}]}), serveur.APPLI_VIDE)

    def test_collecter_appli_erreur_garde_l_avant(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        git(d, "init", "-q")  # pas de remote origin : le fetch échoue
        avant = {"prs_app": [{"number": 1, "mergedAt": "x"}], "tetes_app": {"lea": "aa"}, "commits_app": {"lea": ["feat"]}}
        with contextlib.redirect_stderr(io.StringIO()):
            r = serveur.collecter_appli(d, avant)
        self.assertEqual((r["prs_app"], r["tetes_app"], r["commits_app"], r["ci_app"]),
                         (avant["prs_app"], {"lea": "aa"}, {}, None))

    def test_cache_initial_session(self):
        c = serveur.cache_initial(T)
        self.assertEqual((c["session"], c["evenements"]), ("2026-12-04T01:00:00+01:00", []))

    def test_evenement_demo_cycle(self):
        self.assertEqual([serveur.evenement_demo(i)["type"] for i in range(8)],
                         ["case", "push", "fusion", "tache", "cerveau", "palier", "jalon", "case"])

    def test_evenement_demo_clips(self):
        self.assertEqual([serveur.evenement_demo(i)["clip"] for i in range(7)],
                         ["case-lea", "push-tom", "fusion-sam", "tache-lea", "cerveau-03", "palier-50", "jalon-en-ligne"])

    def serveur_voix(self, clips=None):
        """Page + dossier voix/ temporaires ; renvoie l'URL de base."""
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write("<p>ok</p>")
        if clips is not None:
            os.makedirs(os.path.join(d, "voix"))
            for nom, octets in clips.items():
                with open(os.path.join(d, "voix", nom), "wb") as f:
                    f.write(octets)
        srv = serveur.creer_serveur(0, {}, os.path.join(d, "index.html"))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_address[1]}"

    def test_voix_index_absent(self):
        with urllib.request.urlopen(self.serveur_voix() + "/voix/index.json") as r:
            self.assertEqual(json.load(r), {})

    def test_voix_clip_servi(self):
        base = self.serveur_voix({"case-lea.mp3": b"ID3fake", "index.json": b'{"case-lea": {}}'})
        with urllib.request.urlopen(base + "/voix/case-lea.mp3") as r:
            self.assertEqual((r.headers["Content-Type"], r.read()), ("audio/mpeg", b"ID3fake"))
        with urllib.request.urlopen(base + "/voix/index.json") as r:
            self.assertEqual(json.load(r), {"case-lea": {}})

    def test_voix_nom_invalide_404(self):
        base = self.serveur_voix({"case-lea.mp3": b"x"})
        for chemin in ("/voix/../serveur.py", "/voix/x.mp3.py", "/voix/ABSENT.mp3", "/voix/absent.mp3", "/voix/%2e%2e/index.html"):
            with self.assertRaises(urllib.error.HTTPError, msg=chemin) as e:
                urllib.request.urlopen(base + chemin)
            self.assertEqual(e.exception.code, 404, chemin)
            e.exception.close()

    def test_serveur_sert_sons_js(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        for nom, texte in (("index.html", "<p>ok</p>"), ("sons.js", "var x = 1;")):
            with open(os.path.join(d, nom), "w") as f:
                f.write(texte)
        srv = serveur.creer_serveur(0, {}, os.path.join(d, "index.html"))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}/sons.js") as r:
                self.assertEqual(r.status, 200)
                self.assertTrue(r.headers["Content-Type"].startswith("application/javascript"))
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
