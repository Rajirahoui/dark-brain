"""Calculs purs de l'écran géant : profils, plans, avancement. Aucun appel à gh ni à git ici."""
from __future__ import annotations

import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from typing import Optional

PARIS = timezone(timedelta(hours=1))  # décembre : pas d'heure d'été


def _h(jour: int, heure: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, jour, heure, minute, tzinfo=PARIS)


DEBUT, FIN = _h(3, 16, 39), _h(4, 8, 1)
JALON_TACHES, JALON_MAQUETTE, JALON_EN_LIGNE = _h(3, 17, 15), _h(3, 18), _h(3, 20)
GEL, GEL_FINAL = _h(4, 3), _h(4, 7, 45)

CERVEAUX = [
    ("00", "MÈRE", "00_CERVEAU_MERE"), ("01", "SUJET", "01_CERVEAU_SUJET"),
    ("02", "DESIGN", "02_CERVEAU_DESIGN"), ("03", "FRONT", "03_CERVEAU_FRONT"),
    ("04", "BACK", "04_CERVEAU_BACK"), ("05", "INFRA", "05_CERVEAU_INFRA"),
    ("06", "DÉFIS", "06_CERVEAU_DEFIS"), ("07", "PITCH", "07_CERVEAU_PITCH"),
]
EQUIPE = 8  # membres attendus, même si tous les profils ne sont pas encore sur main
ROUGES = {"failure", "cancelled", "timed_out", "startup_failure"}
ANDON = "ANDON : CI rouge sur main de l'appli, on s'arrête et on répare"

POLES = {"pole:sujet": "01", "pole:design": "02", "pole:front": "03",
         "pole:back": "04", "pole:infra": "05", "pole:pitch": "07"}

ETAPE = re.compile(r"^\s*- \[( |x|X)\] (.*)$")
CLOTURE = re.compile(r"^\s*(```|~~~)")


def lire_profil(texte: str) -> dict:
    champs: dict = {}
    for ligne in texte.splitlines():
        m = re.match(r"^(prenom|github|cerveau):\s*(.*?)\s*$", ligne)
        if m and m.group(1) not in champs:
            champs[m.group(1)] = m.group(2) or None
    return {k: champs.get(k) for k in ("prenom", "github", "cerveau")}


def cerveaux_du_profil(p: dict) -> list[str]:
    """`cerveau: 03_CERVEAU_FRONT, 02_CERVEAU_DESIGN` : un membre peut tenir plusieurs lobes."""
    return [c.strip() for c in (p.get("cerveau") or "").split(",") if c.strip()]


def liste_etapes(texte: str) -> list[tuple[bool, str]]:
    """(cochée, texte) de chaque étape, dans l'ordre, hors blocs de code."""
    out, dans_code = [], False
    for ligne in texte.splitlines():
        if CLOTURE.match(ligne):
            dans_code = not dans_code
            continue
        m = None if dans_code else ETAPE.match(ligne)
        if m:
            out.append((m.group(1) != " ", m.group(2).strip()))
    return out


def etapes(texte: str) -> tuple[int, int, list[str]]:
    l = liste_etapes(texte)
    return sum(1 for c, _ in l if c), len(l), [t for c, t in l if not c]


def issue_du_plan(texte: str) -> Optional[int]:
    for ligne in texte.splitlines()[:20]:
        m = re.search(r"Issue:\**\s*#(\d+)", ligne)
        if m:
            return int(m.group(1))
    return None


def date_du_plan(chemin: str) -> Optional[date]:
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", chemin.rsplit("/", 1)[-1])
    try:
        return date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def fusionner_plans(plans: list[tuple[str, str]]) -> dict[str, str]:
    """Même plan sur plusieurs branches : les cases ne font que se cocher, la plus cochée est la plus fraîche."""
    garde: dict[str, str] = {}
    for chemin, texte in plans:
        if chemin not in garde or etapes(texte)[0] > etapes(garde[chemin])[0]:
            garde[chemin] = texte
    return garde


def _labels(issue: dict) -> list[str]:
    return [l["name"] for l in issue.get("labels", [])]


def cerveaux_de(issue: dict) -> list[str]:
    ids = {POLES[l] for l in _labels(issue) if l in POLES}
    if any(l.startswith("defi:") for l in _labels(issue)):
        ids.add("06")
    return sorted(ids)


def est_tache(issue: dict) -> bool:
    if not cerveaux_de(issue) or "plus tard" in issue.get("title", "").lower():
        return False
    return not (issue.get("state") == "CLOSED" and issue.get("stateReason") == "NOT_PLANNED")


def _arrondi(x: float) -> int:
    return int(x + 0.5)


def _moyenne(taches: list[dict]) -> Optional[int]:
    return _arrondi(sum(t["pct"] for t in taches) / len(taches)) if taches else None


def _prenoms(sources: dict) -> dict[str, str]:
    """login GitHub → prénom du profil."""
    return {p["github"]: p.get("prenom") or p["github"] for p in sources.get("membres", []) if p.get("github")}


def _taches(sources: dict) -> list[dict]:
    prenom = _prenoms(sources)
    plans = fusionner_plans(sources.get("plans", []))
    par_issue: dict[int, list[str]] = {}
    for chemin in sorted(plans):
        n = issue_du_plan(plans[chemin])
        if n is not None:
            par_issue.setdefault(n, []).append(plans[chemin])
    taches = []
    for i in sources.get("issues", []):
        if not est_tache(i):
            continue
        ferme = i.get("state") == "CLOSED"
        cochees, total, restantes = 0, 0, []
        for texte in par_issue.get(i["number"], []):
            c, t, r = etapes(texte)
            cochees, total, restantes = cochees + c, total + t, restantes + r
        taches.append({
            "num": i["number"], "titre": i.get("title", ""), "ferme": ferme, "etapes": restantes[:3],
            "qui": [prenom.get(a["login"], a["login"]) for a in i.get("assignees", [])],
            "cerveaux": cerveaux_de(i), "createdAt": i.get("createdAt", ""), "labels": _labels(i),
            "pct": 100.0 if ferme else (100.0 * cochees / total if total else 0.0),
        })
    return taches


def _quand(iso: Optional[str]) -> Optional[datetime]:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")) if iso else None


def _pluriel(n: int, mot: str) -> str:
    return f"{n} {mot}{'s' if n > 1 else ''}"


def alertes(sources: dict, maintenant: datetime) -> list[str]:
    """Les alertes de /point, dans l'ordre de la spec (§ 6.6)."""
    ci = sources.get("ci_app") or {}
    out: list[str] = [ANDON] if ci.get("conclusion") in ROUGES else []
    taches = _taches(sources)
    ouvertes = [t for t in taches if not t["ferme"]]
    membres = sources.get("membres", [])
    nom = lambda p: p.get("prenom") or p.get("github")  # noqa: E731

    if maintenant >= JALON_TACHES:
        libres = sorted(t["num"] for t in ouvertes if not t["qui"])
        if libres:
            out.append(f"{_pluriel(len(libres), 'tâche')} {'libres' if len(libres) > 1 else 'libre'} : "
                       + ", ".join(f"#{n}" for n in libres))
        occupes = {q for t in ouvertes for q in t["qui"]}
        out += [f"{nom(p)} : aucune tâche en cours" for p in membres if nom(p) not in occupes]
        charge = Counter(q for t in ouvertes for q in t["qui"])
        moyenne = sum(charge.values()) / max(EQUIPE, len(membres))
        out += [f"{q} : {n} tâches, {int(n - moyenne)} de plus que la moyenne"
                for q, n in sorted(charge.items()) if n >= moyenne + 2]

    for id_, nom_cerveau, dossier in CERVEAUX:
        qui = [nom(p) for p in membres if dossier in cerveaux_du_profil(p)]
        if not qui:
            out.append(f"cerveau {id_} {nom_cerveau} sans responsable")
        elif len(qui) > 1:
            out.append(f"cerveau {id_} {nom_cerveau} revendiqué par " + " et ".join(qui))

    out += [f"branche {b} : {n} commits de retard sur main"
            for b, n in sorted(sources.get("retards", {}).items()) if n > 10]
    out += [f"branche appli {b} : {n} commits de retard sur main"
            for b, n in sorted(sources.get("retards_app", {}).items()) if n > 10]

    def ouverte(pole: str, mot: str) -> bool:
        return any(pole in t["labels"] and mot in t["titre"].lower() for t in ouvertes)

    if maintenant >= JALON_MAQUETTE and ouverte("pole:design", "maquette"):
        out.append("Maquette pas finie (jalon 18h)")
    if maintenant >= JALON_EN_LIGNE and ouverte("pole:infra", "mise en ligne"):
        out.append("Mise en ligne pas finie (jalon 20h)")

    for t in sorted(taches, key=lambda t: t["num"]):
        cree = _quand(t["createdAt"])
        if cree and cree >= GEL:
            out.append(f"#{t['num']} créée après le gel de 3h")

    # Les numéros de PR des deux repos se chevauchent : jamais dans un même ensemble.
    prs = [("PR", p) for p in sorted(sources.get("prs", []), key=lambda p: p["number"])]
    prs += [("PR appli", p) for p in sorted(sources.get("prs_app", []), key=lambda p: p["number"])]
    if FIN - timedelta(hours=2) <= maintenant < FIN:
        n = sum(1 for _, p in prs if p.get("state") == "OPEN")
        if n:
            out.append(f"{n} PR {'ouvertes' if n > 1 else 'ouverte'} à moins de 2 h de la fin")
    for quoi, p in prs:
        fusion = _quand(p.get("mergedAt"))
        if fusion and fusion >= GEL_FINAL:
            out.append(f"{quoi} #{p['number']} fusionnée après le gel de 7h45")

    for chemin, texte in sorted(fusionner_plans(sources.get("plans", [])).items()):
        d = date_du_plan(chemin)
        if issue_du_plan(texte) is None and (d is None or d >= DEBUT.date()):
            out.append(f"plan sans « Issue: » : {os.path.basename(chemin)}")
    return out


def construire(sources: dict, maintenant: datetime) -> dict:
    taches = _taches(sources)
    resp: dict = {}
    for p in sources.get("membres", []):
        for c in cerveaux_du_profil(p):
            resp.setdefault(c, p.get("prenom") or p.get("github"))
    cerveaux = []
    for id_, nom, dossier in CERVEAUX:
        siennes = taches if id_ == "00" else [t for t in taches if id_ in t["cerveaux"]]
        ouvertes = [t for t in siennes if not t["ferme"]]
        actifs: list[str] = []
        if id_ != "00":
            for q in (q for t in ouvertes for q in t["qui"]):
                if q not in actifs:
                    actifs.append(q)
        if not siennes:
            etat = "vide"
        elif id_ == "00":
            etat = "actif"
        elif not ouvertes:
            etat = "fini"
        else:
            etat = "actif" if actifs else "personne"
        cerveaux.append({"id": id_, "nom": nom, "pct": _moyenne(siennes), "resp": resp.get(dossier),
                         "etat": etat, "actifs": actifs})

    ouvertes = [t for t in taches if not t["ferme"]]

    def cle(t):
        return (t["cerveaux"][0], t["num"])

    liste = sorted((t for t in ouvertes if t["qui"]), key=cle) + sorted((t for t in ouvertes if not t["qui"]), key=cle)
    return {
        "global": _moyenne(taches),
        "compte": {"finies": len(taches) - len(ouvertes),
                   "en_cours": sum(1 for t in ouvertes if t["qui"]),
                   "libres": sum(1 for t in ouvertes if not t["qui"])},
        "cerveaux": cerveaux,
        "taches": [{"num": t["num"], "titre": t["titre"], "qui": t["qui"], "cerveau": t["cerveaux"][0],
                    "pct": _arrondi(t["pct"]), "etapes": t["etapes"]} for t in liste],
        "alertes": alertes(sources, maintenant),
    }


# --- Événements : ce qui a changé entre deux collectes (sons, voix, bandeau) ---

RANGS = {"jalon": 7, "palier": 6, "cerveau": 5, "tache": 4, "fusion": 3, "push": 2, "case": 1}
PALIERS = (25, 50, 75, 100)
JALONS = {  # nom → (heure limite, annonce) ; 23h, 3h, 7h, 7h45 restent des jugements humains
    "taches": (JALON_TACHES, "Jalon tenu : chacun a sa tâche avant 17 h 15 !"),
    "maquette": (JALON_MAQUETTE, "Jalon tenu : maquette validée avant 18 h !"),
    "en-ligne": (JALON_EN_LIGNE, "Jalon tenu : appli en ligne avant 20 h !"),
}


def _evt(type_: str, texte: str, cles: tuple = (), clip: str = "") -> dict:
    return {"type": type_, "rang": RANGS[type_], "texte": texte, "cles": list(cles), "clip": clip}


def _clip(type_: str, slugs: list) -> str:
    """Clip de voix : prénom seulement s'il y a une seule personne connue, sinon le clip générique."""
    return f"{type_}-{slugs[0]}" if len(slugs) == 1 and slugs[0] else f"{type_}-_"


def _lisible(texte: str, n: int = 80) -> str:
    """Texte d'étape pour le bandeau et la voix : sans * ni `, coupé au mot avec « … »."""
    t = re.sub(r"[*`]+", "", texte).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(" —-:,;") + "…"


def _sujet(noms: list[str], singulier: str, pluriel: str) -> Optional[str]:
    """« Léa a coché », « Léa et Tom ont coché », « Léa, Tom et Sam ont coché »."""
    if not noms:
        return None
    if len(noms) == 1:
        return f"{noms[0]} {singulier}"
    return f"{', '.join(noms[:-1])} et {noms[-1]} {pluriel}"


def jalons_tenus(sources: dict) -> set[str]:
    taches = [i for i in sources.get("issues", []) if est_tache(i)]

    def fermee(pole: str, mot: str) -> bool:
        return any(i.get("state") == "CLOSED" and pole in _labels(i) and mot in i.get("title", "").lower() for i in taches)

    tenus = set()
    membres = sources.get("membres", [])
    occupes = {a["login"] for i in taches if i.get("state") == "OPEN" for a in i.get("assignees", [])}
    if membres and all(p.get("github") in occupes for p in membres):
        tenus.add("taches")
    if fermee("pole:design", "maquette"):
        tenus.add("maquette")
    if fermee("pole:infra", "mise en ligne"):
        tenus.add("en-ligne")
    return tenus


def deja_initial(sources: dict, maintenant: datetime) -> set[str]:
    """Ce qui est déjà vrai au lancement du serveur : jamais (ré)annoncé."""
    d = construire(sources, maintenant)
    g = d["global"] or 0
    deja = {f"palier:{p}" for p in PALIERS if p <= g}
    deja |= {f"cerveau:{c['id']}" for c in d["cerveaux"] if c["id"] != "00" and c["pct"] == 100}
    return deja | {f"jalon:{n}" for n in jalons_tenus(sources)}


def evenements(avant: Optional[dict], apres: dict, maintenant: datetime, deja: set[str]) -> list[dict]:
    """Événements entre deux collectes réussies, du plus important au moins important. Ne modifie pas `deja`."""
    if avant is None:
        return []
    out: list[dict] = []
    prenom = _prenoms(apres)
    slug = {p["github"]: p["slug"] for p in apres.get("membres", []) if p.get("github") and p.get("slug")}
    issues = {i["number"]: i for i in apres.get("issues", [])}

    def noms_de(issue: Optional[dict]) -> list[str]:
        return [prenom.get(a["login"], a["login"]) for a in (issue or {}).get("assignees", [])]

    def slugs_de(issue: Optional[dict]) -> list:
        return [slug.get(a["login"]) for a in (issue or {}).get("assignees", [])]

    plans_avant = fusionner_plans(avant.get("plans", []))
    for chemin, texte in sorted(fusionner_plans(apres.get("plans", [])).items()):
        # Multiensemble : deux étapes au même texte (« Step 5: Commit » à chaque tâche) comptent chacune.
        restantes = Counter(t for c, t in liste_etapes(plans_avant.get(chemin, "")) if c)
        n = issue_du_plan(texte)
        qui = _sujet(noms_de(issues.get(n)), "a coché", "ont coché") or "Quelqu'un a coché"
        clip = _clip("case", slugs_de(issues.get(n)))
        for c, t in liste_etapes(texte):
            if c and restantes[t] > 0:
                restantes[t] -= 1
            elif c:
                out.append(_evt("case", f"{qui} : {_lisible(t)}", clip=clip))

    par_slug = {p["slug"]: p.get("prenom") or p["slug"] for p in apres.get("membres", []) if p.get("slug")}
    for cle, ou in (("commits", "sur sa branche"), ("commits_app", "sur l'appli")):
        for branche, sujets in sorted(apres.get(cle, {}).items()):
            n = sum(1 for s in sujets if not s.startswith("plan: avancement"))
            if branche != "main" and n:
                out.append(_evt("push", f"{par_slug.get(branche, branche)} a poussé {_pluriel(n, 'commit')} {ou}",
                                clip=_clip("push", [branche if branche in par_slug else None])))

    for cle, ou in (("prs", "dans main"), ("prs_app", "dans main de l'appli")):
        fusionnees = {p["number"] for p in avant.get(cle, []) if p.get("mergedAt")}
        for p in sorted(apres.get(cle, []), key=lambda p: p["number"]):
            if p.get("mergedAt") and p["number"] not in fusionnees:
                login = (p.get("author") or {}).get("login", "?")
                out.append(_evt("fusion", f"{prenom.get(login, login)} a fusionné {ou}", clip=_clip("fusion", [slug.get(login)])))

    ouvertes = {i["number"] for i in avant.get("issues", []) if i.get("state") == "OPEN"}
    for n, i in sorted(issues.items()):
        if est_tache(i) and i.get("state") == "CLOSED" and n in ouvertes:  # même règle que le % (hors NOT_PLANNED)
            qui = _sujet(noms_de(i), "a fini", "ont fini")
            titre = i.get("title", "")
            out.append(_evt("tache", f"{qui} la tâche {n}, {titre}" if qui else f"La tâche {n} est finie, {titre}",
                            clip=_clip("tache", slugs_de(i))))

    d_avant, d_apres = construire(avant, maintenant), construire(apres, maintenant)
    pct_avant = {c["id"]: c["pct"] for c in d_avant["cerveaux"]}
    for c in d_apres["cerveaux"]:
        cle = f"cerveau:{c['id']}"
        if c["id"] != "00" and c["pct"] == 100 and pct_avant.get(c["id"]) != 100 and cle not in deja:
            out.append(_evt("cerveau", f"Cerveau {c['nom']} terminé !", (cle,), f"cerveau-{c['id']}"))
    franchis = [p for p in PALIERS
                if (d_avant["global"] or 0) < p <= (d_apres["global"] or 0) and f"palier:{p}" not in deja]
    if franchis:
        out.append(_evt("palier", f"Le projet est à {franchis[-1]} % !", tuple(f"palier:{p}" for p in franchis),
                        f"palier-{franchis[-1]}"))

    tenus = jalons_tenus(apres)
    for nom, (heure, texte) in JALONS.items():
        if nom in tenus and f"jalon:{nom}" not in deja and maintenant < heure:
            out.append(_evt("jalon", texte, (f"jalon:{nom}",), f"jalon-{nom}"))

    return sorted(out, key=lambda e: -e["rang"])
