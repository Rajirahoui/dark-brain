"""Écran géant de la Nuit : collecte gh + git toutes les 30 s, sert la page et /data.json sur 127.0.0.1.

    caffeinate -d python3 scripts/ecran/serveur.py [--port 8765] [--demo] [--sans-navigateur]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable, Optional

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calcul  # noqa: E402

REPO = os.path.dirname(os.path.dirname(ICI))
REPO_APPLI = "Rajirahoui/Nuit-de-l-info-2026"  # cloné dans app/ (ignoré par dark-brain)
APPLI_VIDE = {"prs_app": [], "tetes_app": {}, "commits_app": {}, "retards_app": {}, "ci_app": None}
SOURCES_VIDES = {"membres": [], "issues": [], "prs": [], "retards": {}, "plans": [], "tetes": {}, "commits": {},
                 **APPLI_VIDE}
DEMO = [  # un événement factice par type, pour entendre et voir chaque son avant la Nuit
    ("case", "Léa a coché : brancher la liste sur l'API", "case-lea"),
    ("push", "Tom a poussé 3 commits sur sa branche", "push-tom"),
    ("fusion", "Sam a fusionné dans main", "fusion-sam"),
    ("tache", "Léa a fini la tâche 7, écran d'accueil", "tache-lea"),
    ("cerveau", "Cerveau FRONT terminé !", "cerveau-03"),
    ("palier", "Le projet est à 50 % !", "palier-50"),
    ("jalon", "Jalon tenu : appli en ligne avant 20 h !", "jalon-en-ligne"),
]


def branches_distantes(sortie: str) -> list[str]:
    noms = [l.strip() for l in sortie.splitlines()]
    return [n[len("origin/"):] for n in noms if n.startswith("origin/") and n != "origin/HEAD"]


def tetes(sortie: str) -> dict[str, str]:
    """`git for-each-ref --format='%(refname:short) %(objectname)' refs/remotes/origin` → {branche: sha}."""
    paires = dict(l.split(" ", 1) for l in sortie.strip().splitlines() if " " in l)
    return {b: paires[f"origin/{b}"].strip() for b in branches_distantes("\n".join(paires))}


def _run(repo: str, *cmd: str) -> str:
    # errors="replace" : un fichier mal encodé ne doit pas figer tout l'écran
    return subprocess.run(cmd, cwd=repo, timeout=20, check=True, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def lister(repo: str, ref: str, dossier: str) -> list[str]:
    """Fichiers de <ref>:<dossier>, noms accentués en clair (sans core.quotepath, « écran.md » devient "\\303\\251cran.md")."""
    return _run(repo, "git", "-c", "core.quotepath=off", "ls-tree", "--name-only", ref, dossier).splitlines()


def nouveaux_commits(repo: str, branche: str, avant: Optional[str]) -> list[str]:
    """Sujets des commits du membre arrivés sur sa branche depuis `avant`, sans fusions ni travail déjà sur main
    (que /sync ramène avant chaque push). Tête inconnue → tout ce qui n'est pas sur main."""
    if avant:
        try:
            return _run(repo, "git", "log", "--no-merges", "--format=%s", f"{avant}..origin/{branche}", "^origin/main").splitlines()
        except subprocess.CalledProcessError:
            pass
    return _run(repo, "git", "log", "--no-merges", "--format=%s", f"origin/main..origin/{branche}").splitlines()


def collecter_appli(app: str, avant: dict) -> dict:
    """Pushes, PR, retards et dernier run CI terminé sur main du repo appli cloné dans `app`.
    Pas de clone → sources vides ; erreur (réseau, repo vide, gh) → on garde `avant`, sinon toutes les PR
    déjà fusionnées seraient réannoncées à la collecte suivante."""
    if not os.path.isdir(os.path.join(app, ".git")):
        return dict(APPLI_VIDE)
    try:
        _run(app, "git", "fetch", "-q", "origin")
        heads = tetes(_run(app, "git", "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin"))
        a_main = "main" in heads  # repo encore vide : ni main, ni retard, ni commit à compter
        prec = avant.get("tetes_app", {})
        runs = json.loads(_run(app, "gh", "run", "list", "-R", REPO_APPLI, "--branch", "main", "--status", "completed",
                               "--limit", "1", "--json", "status,conclusion,workflowName,headSha"))
        return {
            "prs_app": json.loads(_run(app, "gh", "pr", "list", "-R", REPO_APPLI, "--state", "all", "--limit", "100",
                                       "--json", "number,state,mergedAt,headRefName,author,title")),
            "tetes_app": heads,
            "commits_app": {b: nouveaux_commits(app, b, prec.get(b)) for b, sha in heads.items()
                            if a_main and prec and b != "main" and prec.get(b) != sha},
            "retards_app": {b: int(_run(app, "git", "rev-list", "--count", f"origin/{b}..origin/main"))
                            for b in heads if a_main and b != "main"},
            "ci_app": runs[0] if runs else None,
        }
    except Exception as e:  # noqa: BLE001 : l'appli ne doit jamais figer l'écran de dark-brain
        print(f"écran : collecte appli impossible : {e}", file=sys.stderr, flush=True)
        return {k: avant.get(k, v) for k, v in APPLI_VIDE.items()} | {"commits_app": {}}


def collecter(repo: str, tetes_avant: dict[str, str], avant: Optional[dict] = None) -> dict:
    """Mêmes sources que /point, plus les têtes de branches et les commits nouveaux depuis `tetes_avant`.
    Toute erreur (réseau, gh) remonte : rafraichir() garde alors les données."""
    _run(repo, "git", "fetch", "-q", "origin")
    membres = [{**calcul.lire_profil(_run(repo, "git", "show", f"origin/main:{f}")), "slug": os.path.basename(f)[:-3]}
               for f in lister(repo, "origin/main", "equipe/") if f.endswith(".md")]
    issues = json.loads(_run(repo, "gh", "issue", "list", "--state", "all", "--limit", "300", "--json",
                             "number,title,state,stateReason,assignees,labels,createdAt"))
    prs = json.loads(_run(repo, "gh", "pr", "list", "--state", "all", "--limit", "100", "--json",
                          "number,state,mergedAt,headRefName,author,title"))
    heads = tetes(_run(repo, "git", "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin"))
    retards = {b: int(_run(repo, "git", "rev-list", "--count", f"origin/{b}..origin/main"))
               for b in heads if b != "main"}
    plans = [(chemin, _run(repo, "git", "show", f"origin/{b}:{chemin}"))
             for b in heads
             for chemin in lister(repo, f"origin/{b}", "docs/superpowers/plans/") if chemin.endswith(".md")]
    commits = {b: nouveaux_commits(repo, b, tetes_avant.get(b))
               for b, sha in heads.items() if tetes_avant and b != "main" and tetes_avant.get(b) != sha}
    return {"membres": membres, "issues": issues, "prs": prs, "retards": retards, "plans": plans,
            "tetes": heads, "commits": commits, **collecter_appli(os.path.join(repo, "app"), avant or {})}


def cache_initial(maintenant: datetime) -> dict:
    # Pas d'alertes tant qu'aucune collecte n'a réussi : des sources vides en inventeraient (« sans responsable »).
    # `session` change à chaque lancement : la page repart de zéro sans rejouer ni rester muette.
    return {**calcul.construire(SOURCES_VIDES, maintenant), "alertes": [], "maj": None,
            "erreur": "première collecte en cours", "session": maintenant.isoformat(timespec="seconds"),
            "evenements": []}


def memoire_vide() -> dict:
    return {"sources": None, "deja": set(), "id": 0}


def ajouter_evenements(cache: dict, memoire: dict, evts: list[dict], heure: str = "") -> None:
    nouveaux = []
    for e in evts:
        memoire["id"] += 1
        memoire["deja"].update(e.get("cles", []))
        nouveaux.append({**e, "id": memoire["id"], "heure": heure})  # heure : pour le fil « en direct »
    if nouveaux:
        cache["evenements"] = (cache.get("evenements", []) + nouveaux)[-50:]


def evenement_demo(i: int) -> dict:
    type_, texte, clip = DEMO[i % len(DEMO)]
    return {"type": type_, "rang": calcul.RANGS[type_], "texte": texte, "cles": [], "clip": clip}


def rafraichir(cache: dict, collecteur: Callable[[], dict], maintenant: datetime,
               calculer: Callable[[dict, datetime], dict] = calcul.construire,
               memoire: Optional[dict] = None) -> None:
    memoire = memoire if memoire is not None else memoire_vide()
    try:
        sources = collecteur()
        donnees = calculer(sources, maintenant)
        if memoire["sources"] is None:  # première collecte (ou serveur relancé) : rien à annoncer
            deja, evts = calcul.deja_initial(sources, maintenant), []
        else:
            deja, evts = memoire["deja"], calcul.evenements(memoire["sources"], sources, maintenant, memoire["deja"])
    except Exception as e:  # hors ligne, gh déconnecté… : on garde les dernières données, la page affiche « figées »
        sortie = getattr(e, "stderr", None)
        cache["erreur"] = (sortie.strip() if isinstance(sortie, str) and sortie.strip() else str(e)) or type(e).__name__
        print(f"écran : collecte impossible : {cache['erreur']}", file=sys.stderr, flush=True)
        return
    cache.update(donnees, maj=maintenant.isoformat(timespec="seconds"), erreur=None)
    memoire["deja"] = deja
    ajouter_evenements(cache, memoire, evts, maintenant.strftime("%H:%M"))
    memoire["sources"] = sources


def creer_serveur(port: int, cache: dict, page: str) -> ThreadingHTTPServer:
    class Requete(BaseHTTPRequestHandler):
        def do_GET(self):
            chemin = self.path.split("?", 1)[0]
            if chemin in ("/", "/sons.js"):
                fichier = page if chemin == "/" else os.path.join(os.path.dirname(page), "sons.js")
                with open(fichier, "rb") as f:
                    corps = f.read()
                type_ = "text/html; charset=utf-8" if chemin == "/" else "application/javascript; charset=utf-8"
            elif chemin == "/voix/index.json":
                index = os.path.join(os.path.dirname(page), "voix", "index.json")
                corps = open(index, "rb").read() if os.path.exists(index) else b"{}"
                type_ = "application/json; charset=utf-8"
            elif chemin.startswith("/voix/") and re.fullmatch(r"[a-z0-9_-]+\.mp3", chemin[len("/voix/"):]) \
                    and os.path.isfile(os.path.join(os.path.dirname(page), "voix", chemin[len("/voix/"):])):
                with open(os.path.join(os.path.dirname(page), "voix", chemin[len("/voix/"):]), "rb") as f:
                    corps = f.read()
                type_ = "audio/mpeg"
            elif chemin == "/musique/fiesta.json" and not os.path.isfile(os.path.join(os.path.dirname(page), "musique", "fiesta.json")):
                corps, type_ = b"{}", "application/json; charset=utf-8"  # réglages optionnels : temps par défaut
            elif chemin.startswith("/musique/") and re.fullmatch(r"[a-z0-9_-]+\.(mp3|json)", chemin[len("/musique/"):]) \
                    and os.path.isfile(os.path.join(os.path.dirname(page), "musique", chemin[len("/musique/"):])):
                # Chanson de la fiesta : fichier local, ignoré par git (repo public, musique sous droits).
                with open(os.path.join(os.path.dirname(page), "musique", chemin[len("/musique/"):]), "rb") as f:
                    corps = f.read()
                type_ = "audio/mpeg" if chemin.endswith(".mp3") else "application/json; charset=utf-8"
            elif chemin == "/data.json":
                corps, type_ = json.dumps(cache, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", type_)
            self.send_header("Content-Length", str(len(corps)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corps)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Requete)


def main(argv: list[str]) -> None:
    p = argparse.ArgumentParser(description="Écran géant Dark Brain")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--demo", action="store_true", help="données fictives de demo.json, sans gh ni git")
    p.add_argument("--sans-navigateur", action="store_true", help="ne pas ouvrir le navigateur")
    a = p.parse_args(argv)

    def maintenant() -> datetime:
        return datetime.now(calcul.PARIS)

    memoire = memoire_vide()
    if a.demo:
        def collecteur() -> dict:
            with open(os.path.join(ICI, "demo.json"), encoding="utf-8") as f:
                return json.load(f)

        def calculer(donnees: dict, _: datetime) -> dict:
            return donnees
    else:
        def collecteur() -> dict:
            avant = memoire["sources"] or {}
            return collecter(REPO, avant.get("tetes", {}), avant)

        calculer = calcul.construire

    cache = cache_initial(maintenant())

    def boucle() -> None:
        n = 0
        while True:
            if a.demo:  # données fixes + un événement factice de chaque type à tour de rôle
                rafraichir(cache, collecteur, maintenant(), calculer)
                ajouter_evenements(cache, memoire, [evenement_demo(n)], maintenant().strftime("%H:%M"))
                n += 1
            else:
                rafraichir(cache, collecteur, maintenant(), calculer, memoire)
            time.sleep(15)

    threading.Thread(target=boucle, daemon=True).start()
    srv = creer_serveur(a.port, cache, os.path.join(ICI, "index.html"))
    url = f"http://127.0.0.1:{a.port}"
    print(f"Écran géant : {url}  (Ctrl+C pour arrêter)", flush=True)
    if not a.sans_navigateur:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main(sys.argv[1:])
