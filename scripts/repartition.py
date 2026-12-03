"""Répartition des tâches à l'arrivée d'un membre (/setup) : propose ses tâches parmi les libres.

    python3 scripts/repartition.py [--login <pseudo>] [--json]

Quota = (libres + les siennes) ÷ places restantes sur 8, moins les siennes : le premier arrivé ne vide pas la liste,
le dernier prend le reste. Même règle pour les 🟢, pour qu'elles soient réparties entre tous.
Choix : responsable du cerveau > pôle > forces, 🟢 d'abord, chaînes de dépendances chez la même personne.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from typing import Optional

EQUIPE = 8
PROPRIETAIRE = "Rajirahoui"  # seul le propriétaire du repo appli peut créer le token SonarCloud
DEPOT = "Rajirahoui/dark-brain"
POLE_CERVEAU = {"sujet": "01_CERVEAU_SUJET", "design": "02_CERVEAU_DESIGN", "front": "03_CERVEAU_FRONT",
                "back": "04_CERVEAU_BACK", "infra": "05_CERVEAU_INFRA", "pitch": "07_CERVEAU_PITCH"}
NOM_CERVEAU = {v: v.split("_", 2)[2] for v in POLE_CERVEAU.values()} | {"06_CERVEAU_DEFIS": "DEFIS"}
JALONS = {"mise en ligne": "05_CERVEAU_INFRA", "maquette": "02_CERVEAU_DESIGN"}  # titre → cerveau qui la tient
FORCES = {"html": {"front", "design"}, "css": {"front", "design"}, "javascript": {"front", "back"},
          "typescript": {"front", "back"}, "framework": {"front"}, "react": {"front"}, "vue": {"front"},
          "back": {"back"}, "node": {"back"}, "python": {"back"}, "bases": {"back", "infra"},
          "réseau": {"infra"}, "infra": {"infra"}, "déploiement": {"infra"}, "ui": {"design"}, "ux": {"design"},
          "présentation": {"pitch"}, "pitch": {"pitch"}}
PALIER = {"🟢": "v", "🟡": "j", "🔴": "r"}
POIDS_PALIER = {"v": 5, "j": 2, "r": 0}


def lire_profil(texte: str) -> dict:
    p = {"prenom": None, "github": None, "cerveau": None, "pole": None, "forces": []}
    for ligne in texte.splitlines():
        m = re.match(r"^(prenom|github|cerveau|pole|forces):\s*(.*?)\s*$", ligne)
        if m and m.group(1) == "forces":
            p["forces"] = [f.strip() for f in m.group(2).strip("[]").split(",") if f.strip()]
        elif m and p[m.group(1)] is None:
            p[m.group(1)] = m.group(2) or None
    return p


def poles_des_forces(forces: list[str]) -> set[str]:
    mots = {m for f in forces for m in re.findall(r"[a-zà-ÿ]+", f.lower())}
    return set().union(*(FORCES[m] for m in mots if m in FORCES))


def tache(issue: dict) -> Optional[dict]:
    labels = [l["name"] for l in issue.get("labels", [])]
    pole = next((l[5:] for l in labels if l.startswith("pole:")), None)
    if not pole or "sujet" in labels or "plus tard" in issue.get("title", "").lower():
        return None
    corps = issue.get("body") or ""
    m = re.search(r"\*\*Palier :\*\*\s*(\S)", corps)
    dep = re.search(r"\*\*Dépend de :\*\*(.*)", corps)
    return {"num": issue["number"], "titre": issue.get("title", ""), "pole": pole,
            "palier": PALIER.get(m.group(1), "j") if m else "j",
            "deps": [int(n) for n in re.findall(r"#(\d+)", dep.group(1))] if dep else [],
            "defi": any(l.startswith("defi:") for l in labels),
            "proprietaire": "propriétaire du repo" in corps,  # shortcut: repéré au texte de l'issue, à passer en label si ça se multiplie
            "qui": [a["login"] for a in issue.get("assignees", [])]}


def _permise(t: dict, login: str, resp: dict) -> bool:
    if t["proprietaire"] and login != PROPRIETAIRE:
        return False
    for mot, cerveau in JALONS.items():
        if t["titre"].lower().startswith(mot) and resp.get(cerveau) not in (None, login):
            return False
    return True


def _score(t: dict, moi: dict, deja: list[dict]) -> tuple[int, list[str]]:
    s, pourquoi = 0, []
    if POLE_CERVEAU.get(t["pole"]) == moi.get("cerveau"):
        s += 10
        pourquoi.append(f"responsable {NOM_CERVEAU[moi['cerveau']]}")
    if t["defi"] and moi.get("cerveau") == "06_CERVEAU_DEFIS":
        s += 4
        pourquoi.append("responsable DÉFIS")
    if t["pole"] == moi.get("pole"):
        s += 6
        pourquoi.append(f"ton pôle {t['pole']}")
    elif moi.get("pole") == "polyvalent":
        s += 3
    if t["pole"] in poles_des_forces(moi.get("forces", [])):
        s += 2
        pourquoi.append("tes forces")
    s += POIDS_PALIER[t["palier"]]
    lies = sorted({d for d in t["deps"] if d in {x["num"] for x in deja}}
                  | {x["num"] for x in deja if t["num"] in x["deps"]})
    if lies:
        s += 4
        pourquoi.append("suite de " + ", ".join(f"#{n}" for n in lies))
    if t["proprietaire"]:
        s += 20
        pourquoi.append("propriétaire du repo")
    return s, pourquoi


def proposer(membres: list[dict], issues: list[dict], login: str, equipe: int = EQUIPE) -> dict:
    moi = next((p for p in membres if p.get("github") == login), {"github": login})
    taches = [t for t in map(tache, issues) if t]
    libres = [t for t in taches if not t["qui"]]
    miennes = [t for t in taches if login in t["qui"]]
    occupes = {q for t in taches for q in t["qui"]} - {login}
    places = max(1, equipe - len(occupes))

    def part(n_libres: int, n_miennes: int) -> int:
        return max(0, math.ceil((n_libres + n_miennes) / places) - n_miennes)

    quota = part(len(libres), len(miennes))
    max_vertes = part(sum(t["palier"] == "v" for t in libres), sum(t["palier"] == "v" for t in miennes))
    resp = {p["cerveau"]: p["github"] for p in membres if p.get("cerveau") and p.get("github")}
    candidates = [t for t in libres if _permise(t, login, resp)]

    choisies: list[dict] = []
    while len(choisies) < quota:
        vertes = sum(t["palier"] == "v" for t in choisies)
        pris = {t["num"] for t in choisies}
        restantes = [t for t in candidates if t["num"] not in pris and (t["palier"] != "v" or vertes < max_vertes)]
        if not restantes:
            break
        t = max(restantes, key=lambda t: (_score(t, moi, miennes + choisies)[0], -t["num"]))
        choisies.append({**t, "raison": " · ".join(_score(t, moi, miennes + choisies)[1]) or "à prendre"})
    return {"login": login, "quota": quota, "max_vertes": max_vertes, "libres": len(libres), "places": places,
            "deja": [t["num"] for t in miennes], "taches": choisies}


# --- Collecte (gh + git), pour /setup ---

def _run(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def collecter(login: str) -> tuple[list[dict], list[dict]]:
    racine = _run("git", "rev-parse", "--show-toplevel").strip()
    os.chdir(racine)
    _run("git", "fetch", "-q", "origin")
    fichiers = [f for f in _run("git", "ls-tree", "--name-only", "origin/main", "equipe/").split() if f.endswith(".md")]
    membres = [lire_profil(_run("git", "show", f"origin/main:{f}")) for f in fichiers]
    if not any(p["github"] == login for p in membres):  # profil pas encore fusionné : celui du disque
        for f in sorted(os.listdir("equipe")):
            p = lire_profil(open(os.path.join("equipe", f), encoding="utf-8").read()) if f.endswith(".md") else {}
            if p.get("github") == login:
                membres.append(p)
    issues = json.loads(_run("gh", "issue", "list", "-R", DEPOT, "--state", "open", "--limit", "300",
                             "--json", "number,title,labels,assignees,body"))
    return membres, issues


def main(argv: list[str]) -> None:
    a = argparse.ArgumentParser(description="Propose ses tâches à un membre")
    a.add_argument("--login", help="pseudo GitHub (défaut : celui de gh)")
    a.add_argument("--json", action="store_true")
    args = a.parse_args(argv)
    login = args.login or _run("gh", "api", "user", "--jq", ".login").strip()
    prop = proposer(*collecter(login), login)
    if args.json:
        print(json.dumps(prop, ensure_ascii=False, indent=1))
        return
    print(f"{login} : {len(prop['taches'])} tâche(s) proposée(s) (quota {prop['quota']}, dont {prop['max_vertes']} 🟢 au plus ;"
          f" {prop['libres']} libres pour {prop['places']} place(s) sur {EQUIPE}).")
    for t in prop["taches"]:
        print(f"  #{t['num']} {dict(zip(PALIER.values(), PALIER))[t['palier']]} {t['pole']:<6} {t['titre']} — {t['raison']}")


if __name__ == "__main__":
    main(sys.argv[1:])
