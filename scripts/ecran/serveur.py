"""Écran géant de la Nuit : collecte gh + git toutes les 30 s, sert la page et /data.json sur 127.0.0.1.

    caffeinate -d python3 scripts/ecran/serveur.py [--port 8765] [--demo] [--sans-navigateur]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calcul  # noqa: E402

REPO = os.path.dirname(os.path.dirname(ICI))
SOURCES_VIDES = {"membres": [], "issues": [], "prs": [], "retards": {}, "plans": []}


def branches_distantes(sortie: str) -> list[str]:
    noms = [l.strip() for l in sortie.splitlines()]
    return [n[len("origin/"):] for n in noms if n.startswith("origin/") and n != "origin/HEAD"]


def _run(repo: str, *cmd: str) -> str:
    # errors="replace" : un fichier mal encodé ne doit pas figer tout l'écran
    return subprocess.run(cmd, cwd=repo, timeout=20, check=True, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def lister(repo: str, ref: str, dossier: str) -> list[str]:
    """Fichiers de <ref>:<dossier>, noms accentués en clair (sans core.quotepath, « écran.md » devient "\\303\\251cran.md")."""
    return _run(repo, "git", "-c", "core.quotepath=off", "ls-tree", "--name-only", ref, dossier).splitlines()


def collecter(repo: str) -> dict:
    """Mêmes sources que /point. Toute erreur (réseau, gh) remonte : rafraichir() garde alors les données."""
    _run(repo, "git", "fetch", "-q", "origin")
    membres = [calcul.lire_profil(_run(repo, "git", "show", f"origin/main:{f}"))
               for f in lister(repo, "origin/main", "equipe/") if f.endswith(".md")]
    issues = json.loads(_run(repo, "gh", "issue", "list", "--state", "all", "--limit", "300", "--json",
                             "number,title,state,stateReason,assignees,labels,createdAt"))
    prs = json.loads(_run(repo, "gh", "pr", "list", "--state", "all", "--limit", "100", "--json",
                          "number,state,mergedAt"))
    branches = branches_distantes(_run(repo, "git", "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin"))
    retards = {b: int(_run(repo, "git", "rev-list", "--count", f"origin/{b}..origin/main"))
               for b in branches if b != "main"}
    plans = [(chemin, _run(repo, "git", "show", f"origin/{b}:{chemin}"))
             for b in branches
             for chemin in lister(repo, f"origin/{b}", "docs/superpowers/plans/") if chemin.endswith(".md")]
    return {"membres": membres, "issues": issues, "prs": prs, "retards": retards, "plans": plans}


def cache_initial(maintenant: datetime) -> dict:
    # Pas d'alertes tant qu'aucune collecte n'a réussi : des sources vides en inventeraient (« sans responsable »).
    return {**calcul.construire(SOURCES_VIDES, maintenant), "alertes": [], "maj": None,
            "erreur": "première collecte en cours"}


def rafraichir(cache: dict, collecteur: Callable[[], dict], maintenant: datetime,
               calculer: Callable[[dict, datetime], dict] = calcul.construire) -> None:
    try:
        donnees = calculer(collecteur(), maintenant)
    except Exception as e:  # hors ligne, gh déconnecté… : on garde les dernières données, la page affiche « figées »
        sortie = getattr(e, "stderr", None)
        cache["erreur"] = (sortie.strip() if isinstance(sortie, str) and sortie.strip() else str(e)) or type(e).__name__
        print(f"écran : collecte impossible : {cache['erreur']}", file=sys.stderr, flush=True)
        return
    cache.update(donnees, maj=maintenant.isoformat(timespec="seconds"), erreur=None)


def creer_serveur(port: int, cache: dict, page: str) -> ThreadingHTTPServer:
    class Requete(BaseHTTPRequestHandler):
        def do_GET(self):
            chemin = self.path.split("?", 1)[0]
            if chemin == "/":
                with open(page, "rb") as f:
                    corps, type_ = f.read(), "text/html; charset=utf-8"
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

    if a.demo:
        def collecteur() -> dict:
            with open(os.path.join(ICI, "demo.json"), encoding="utf-8") as f:
                return json.load(f)

        def calculer(donnees: dict, _: datetime) -> dict:
            return donnees
    else:
        def collecteur() -> dict:
            return collecter(REPO)

        calculer = calcul.construire

    cache = cache_initial(maintenant())

    def boucle() -> None:
        while True:
            rafraichir(cache, collecteur, maintenant(), calculer)
            time.sleep(30)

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
