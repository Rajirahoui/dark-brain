"""Clips de voix d'annonceur pour l'écran géant, générés avec HeyGen (script d'HyperFrames).

    python3 scripts/ecran/voix.py            # clips des membres (profils de main) + clips fixes
    python3 scripts/ecran/voix.py --demo     # + Léa, Tom, Sam : pour écouter le mode --demo de l'écran
    python3 scripts/ecran/voix.py --lister   # voix HeyGen françaises disponibles
    python3 scripts/ecran/voix.py --voix ID  # choisir une voix (retenue ; tous les clips sont refaits)

Avant : `heygen auth login --oauth` (une fois). Les clips restent sur ce PC (scripts/ecran/voix/, ignoré par git).
Seuls les clips manquants, ou dont le texte ou la voix a changé, sont générés.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Callable, Optional

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calcul  # noqa: E402
import serveur  # noqa: E402

DOSSIER = os.path.join(ICI, "voix")
NOM_CLIP = re.compile(r"[a-z0-9_-]+")
DEMO = [{"prenom": "Léa", "slug": "lea"}, {"prenom": "Tom", "slug": "tom"}, {"prenom": "Sam", "slug": "sam"}]


def phrases(membres: list[dict]) -> dict[str, str]:
    """clip → texte dit par l'annonceur. « méïne » : une voix française lirait « main » comme la main."""
    p = {"case-_": "Une étape est cochée !", "push-_": "Du code arrive !",
         "fusion-_": "Fusion dans méïne !", "tache-_": "Une tâche est terminée !"}
    for m in membres:
        slug, nom = m.get("slug") or "", m.get("prenom") or m.get("slug")
        if NOM_CLIP.fullmatch(slug) and nom:
            p.update({f"case-{slug}": f"{nom} coche une étape !", f"push-{slug}": f"{nom} envoie du code !",
                      f"fusion-{slug}": f"{nom} fusionne dans méïne !",
                      f"tache-{slug}": f"{nom} termine une tâche ! Bien joué !"})
    p.update({f"cerveau-{id_}": f"Cerveau {nom.capitalize()} : terminé !" for id_, nom, _ in calcul.CERVEAUX if id_ != "00"})
    p.update({f"palier-{n}": f"Le projet passe à {n} % !" for n in (25, 50, 75)})
    p.update({"palier-100": "Cent pour cent ! Projet complet !",
              "jalon-taches": "Jalon tenu ! Tout le monde a sa tâche !",
              "jalon-maquette": "Jalon tenu ! La maquette est validée !",
              "jalon-en-ligne": "Jalon tenu ! L'appli est en ligne !",
              "rafale": "Et ça continue !"})
    return p


def _ecrire(chemin: str, donnees: dict) -> None:
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=1)


def generer(dossier: str, phrases: dict[str, str], synthese: Callable[[str, str], None],
            voix: Optional[str] = None) -> list[str]:
    """Génère les clips absents ou changés ; index.json est réécrit après chaque clip (rien de perdu si HeyGen lâche)."""
    os.makedirs(dossier, exist_ok=True)
    chemin_index = os.path.join(dossier, "index.json")
    index = {}
    if os.path.exists(chemin_index):
        with open(chemin_index, encoding="utf-8") as f:
            index = json.load(f)
    faits = []
    for clip, texte in phrases.items():
        fichier = f"{clip}.mp3"
        chemin = os.path.join(dossier, fichier)
        deja = index.get(clip, {})
        if deja.get("texte") == texte and deja.get("voix") == voix and os.path.exists(chemin):
            continue
        synthese(texte, chemin)
        index[clip] = {"fichier": fichier, "texte": texte, "voix": voix}
        _ecrire(chemin_index, index)
        faits.append(clip)
    return faits


def trouver_tts(racine: str = "~/.claude/plugins/cache/hyperframes/hyperframes") -> Optional[str]:
    """Script heygen-tts.mjs de la version d'HyperFrames la plus récente installée."""
    racine = os.path.expanduser(racine)
    versions = []
    for v in os.listdir(racine) if os.path.isdir(racine) else []:
        script = os.path.join(racine, v, "skills", "media-use", "audio", "scripts", "heygen-tts.mjs")
        if re.fullmatch(r"\d+(\.\d+)*", v) and os.path.exists(script):
            versions.append((tuple(int(x) for x in v.split(".")), script))
    return max(versions)[1] if versions else None


def _erreur(sortie: str, code: int) -> RuntimeError:
    if re.search(r"auth|api key|credential", sortie, re.I):
        return RuntimeError("HeyGen non connecté : lance « heygen auth login --oauth »")
    return RuntimeError(sortie.splitlines()[-1] if sortie else f"heygen-tts a échoué (code {code})")


def lister_voix(script: str) -> str:
    """Sortie de `heygen-tts.mjs --list` : une voix par ligne, « id<TAB>nom<TAB>langue »."""
    r = subprocess.run(["node", script, "--list"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise _erreur(((r.stderr or "") + (r.stdout or "")).strip(), r.returncode)
    return r.stdout


def choisir_voix_fr(sortie: str) -> Optional[str]:
    """Première voix française de la liste (sans choix, HeyGen prendrait une voix anglaise, variable)."""
    for ligne in sortie.splitlines():
        c = ligne.split("\t")
        if len(c) > 2 and c[2].strip().lower().startswith("fr"):
            return c[0].strip()
    return None


def synthese_heygen(script: str, voix: Optional[str]) -> Callable[[str, str], None]:
    def synthese(texte: str, chemin: str) -> None:
        cmd = ["node", script, texte, "-o", chemin, "--lang", "fr"] + (["--voice", voix] if voix else [])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise _erreur(((r.stderr or "") + (r.stdout or "")).strip(), r.returncode)
    return synthese


def _membres() -> list[dict]:
    try:
        serveur._run(serveur.REPO, "git", "fetch", "-q", "origin")
    except Exception:  # hors ligne : on garde ce que git sait déjà
        pass
    try:
        fichiers = serveur.lister(serveur.REPO, "origin/main", "equipe/")
    except Exception:
        return []
    return [{**calcul.lire_profil(serveur._run(serveur.REPO, "git", "show", f"origin/main:{f}")),
             "slug": os.path.basename(f)[:-3]} for f in fichiers if f.endswith(".md")]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Clips de voix d'annonceur (HeyGen) pour l'écran géant")
    p.add_argument("--demo", action="store_true", help="ajoute Léa, Tom et Sam (prénoms du mode --demo)")
    p.add_argument("--voix", help="identifiant de voix HeyGen (retenu pour les prochaines fois)")
    p.add_argument("--lister", action="store_true", help="liste les voix françaises disponibles")
    a = p.parse_args(argv)

    script = trouver_tts()
    if not script:
        print("HyperFrames introuvable : installe le plugin hyperframes dans Claude Code.", file=sys.stderr)
        return 1
    if a.lister:
        try:
            sortie = lister_voix(script)
        except RuntimeError as e:
            print(f"voix : {e}", file=sys.stderr)
            return 1
        lignes = [l for l in sortie.splitlines() if len(l.split("\t")) > 2 and l.split("\t")[2].strip().lower().startswith("fr")]
        print("\n".join(lignes) if lignes else "aucune voix française dans la liste HeyGen")
        return 0

    os.makedirs(DOSSIER, exist_ok=True)
    chemin_choix = os.path.join(DOSSIER, "choix.json")
    if a.voix:
        _ecrire(chemin_choix, {"voix": a.voix})
    voix = a.voix
    if not voix and os.path.exists(chemin_choix):
        with open(chemin_choix, encoding="utf-8") as f:
            voix = json.load(f).get("voix")
    if not voix:  # première fois : une voix française, retenue pour que tous les clips aient la même
        try:
            voix = choisir_voix_fr(lister_voix(script))
        except RuntimeError as e:
            print(f"voix : {e}", file=sys.stderr)
            return 1
        if not voix:
            print("voix : aucune voix française dans la liste HeyGen ; choisis-en une sur heygen.com "
                  "et relance avec --voix <id>", file=sys.stderr)
            return 1
        _ecrire(chemin_choix, {"voix": voix})
        print(f"Voix française choisie : {voix} (changer : --voix <id>)")

    membres = _membres() + (DEMO if a.demo else [])
    tout = phrases(membres)
    try:
        faits = generer(DOSSIER, tout, synthese_heygen(script, voix), voix)
    except RuntimeError as e:
        print(f"voix : {e}", file=sys.stderr)
        return 1
    print(f"{len(faits)} clips générés, {len(tout) - len(faits)} déjà prêts ({len(membres)} membres).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
