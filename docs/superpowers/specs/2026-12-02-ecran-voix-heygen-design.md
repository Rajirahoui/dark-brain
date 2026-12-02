# Écran géant — voix d'annonceur HeyGen

> Spec courte · 2026-12-02 · complète `docs/superpowers/specs/2026-12-02-ecran-sons-design.md`. Décidé avec Raji.

## Intention

La voix de synthèse du navigateur fait « robot ». Raji veut une voix plus cool, façon **annonceur de match**, générée avec HeyGen (via HyperFrames). Comme une voix pré-enregistrée ne peut pas dire n'importe quel texte d'étape, on génère **avant la Nuit** des clips de phrases courtes ; le détail (texte de l'étape, titre de la tâche) reste sur le bandeau.

**Non-objectifs** : voix générée en direct pendant la Nuit (Internet, crédits, délai) ; clips dans le repo (public) ; voix différente par membre.
**Anti-objectifs** : une annonce muette parce qu'un clip manque (la voix du navigateur prend le relais) ; un jeton HeyGen manipulé par notre code.

## Approches

| | Pour | Contre |
|---|---|---|
| **A. `scripts/ecran/voix.py` appelle le script HeyGen de HyperFrames** ✅ choisie | une commande, ne génère que les clips manquants, nuit hors ligne, le jeton reste dans HeyGen | dépend de l'emplacement d'HyperFrames sur le PC (trouvé tout seul) |
| B. Appel direct de l'API HeyGen en Python | aucune dépendance à HyperFrames | plus de code, notre script manipulerait le jeton |
| C. Générer maintenant et commiter | rien à faire plus tard | prénoms pas encore connus, voix générées dans un repo public |

## Décisions (Raji)

- Clips **HeyGen pré-générés**, ton **annonceur de match**, phrases **courtes** :

| Clip | Texte |
|---|---|
| `case-<slug>` | « Léa coche une étape ! » |
| `push-<slug>` | « Tom envoie du code ! » |
| `fusion-<slug>` | « Raji fusionne dans main ! » |
| `tache-<slug>` | « Léa termine une tâche ! Bien joué ! » |
| `case-_` · `push-_` · `fusion-_` · `tache-_` | « Une étape est cochée ! » · « Du code arrive ! » · « Fusion dans main ! » · « Une tâche est terminée ! » (personne inconnue ou plusieurs) |
| `cerveau-01` … `cerveau-07` | « Cerveau FRONT : terminé ! » |
| `palier-25` · `-50` · `-75` · `-100` | « Le projet passe à 25 % ! » … « Cent pour cent ! Projet complet ! » |
| `jalon-taches` · `-maquette` · `-en-ligne` | « Jalon tenu ! Tout le monde a sa tâche ! » · « Jalon tenu ! La maquette est validée ! » · « Jalon tenu ! L'appli est en ligne ! » |
| `rafale` | « Et ça continue ! » (remplace « … et N autres ») |

## Le design

- **Clé de clip** : chaque événement de `calcul.evenements` gagne `"clip"`. Personne = **une seule** personne connue (slug du profil, via le login ou la branche) → `<type>-<slug>`, sinon `<type>-_`. `cerveau-<id>`, `palier-<p>` (le plus haut franchi), `jalon-<nom>`. Les événements de démo portent les clips des prénoms de démo (`lea`, `tom`, `sam`).
- **`scripts/ecran/voix.py`** :
  - `phrases(membres) -> dict[clip, texte]` (pure) : le tableau ci-dessus pour chaque profil, plus les clips fixes.
  - `generer(dossier, phrases, synthese) -> list[str]` : ne (re)génère que les clips absents ou dont le texte a changé ; tient `voix/index.json` = `{clip: {"fichier", "texte"}}`. `synthese(texte, chemin)` est injectée (tests sans HeyGen).
  - Ligne de commande : `python3 scripts/ecran/voix.py [--demo] [--voix <id>] [--lister]`. Prénoms lus sur `origin/main` (`equipe/`), plus Léa, Tom et Sam avec `--demo`. Synthèse réelle = `node <HyperFrames>/skills/media-use/audio/scripts/heygen-tts.mjs "<texte>" -o <clip>.mp3 --lang fr [--voice <id>]` (dernière version d'HyperFrames trouvée sous `~/.claude/plugins/cache/hyperframes/`). `--lister` affiche les voix françaises. `--voix` est retenue dans `voix/choix.json`. Sans connexion HeyGen : message clair « lance `heygen auth login --oauth` », rien n'est généré.
  - Clips dans `scripts/ecran/voix/` (**ignoré par git**).
- **Serveur** : sert `GET /voix/index.json` et `GET /voix/<clip>.mp3` (nom vérifié par `^[a-z0-9_-]+\.mp3$`, sinon 404) ; `index.json` absent → `{}`.
- **Page** : charge `/voix/index.json` au démarrage ; `planifier` renvoie `voix: [{texte, clip}]` (`rafale` pour « … et N autres ») ; `moteur.dire(texte, clip)` joue le clip s'il existe (`Audio`, fin à `ended`, `error` ou délai de secours), sinon la voix du navigateur avec le texte complet. Le bandeau affiche toujours le texte complet.
- **Docs** : PLAYBOOK J-1 « Raji : `heygen auth login --oauth`, puis `python3 scripts/ecran/voix.py` une fois les 8 profils créés » ; README une ligne.

## Tests

`phrases` (profils → clips attendus, slug, clips fixes), `generer` (seulement les manquants ou changés, `index.json`, synthèse factice), `clip` de chaque type d'événement (une personne, plusieurs, inconnue), route `/voix/` (fichier servi, nom invalide → 404, `index.json` absent → `{}`), `planifier` (clips, `rafale`), `dire` avec clip (fausse `Audio`) et sans clip (voix du navigateur).

## Laissé au constructeur

Choix de la voix par défaut si HeyGen en propose plusieurs en français (celle que le script HeyGen choisit seul), message exact des erreurs, découpage interne de `voix.py`.
