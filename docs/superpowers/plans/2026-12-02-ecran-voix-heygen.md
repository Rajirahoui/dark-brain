# Écran géant — voix d'annonceur HeyGen : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Les annonces de l'écran utilisent des clips de voix d'annonceur générés avant la Nuit avec HeyGen, et la voix du navigateur seulement quand un clip manque.

**Architecture:** Chaque événement porte une clé `clip`. `scripts/ecran/voix.py` génère les clips manquants via le script HeyGen d'HyperFrames, dans `scripts/ecran/voix/` (ignoré par git). Le serveur sert `/voix/index.json` et les `.mp3`. La page joue le clip s'il est listé, sinon `speechSynthesis`.

**Tech Stack:** Python 3.9+ stdlib, Node (script `heygen-tts.mjs` d'HyperFrames, `node --test`), JS vanilla (`Audio`).

**Spec:** `docs/superpowers/specs/2026-12-02-ecran-voix-heygen-design.md` (complète `docs/superpowers/specs/2026-12-02-ecran-sons-design.md`)

## Global Constraints

- Clips **jamais dans git** : `scripts/ecran/voix/` dans `.gitignore`. Aucun jeton HeyGen manipulé par notre code (le script HeyGen lit ses propres identifiants).
- Nom de clip : `^[a-z0-9_-]+$` ; fichier `<clip>.mp3`.
- Textes des clips : tableau de la spec ; pour la prononciation, le **texte audio** de `fusion` dit « méïne » (« Raji fusionne dans méïne ! », « Fusion dans méïne ! ») et les cerveaux sont capitalisés (« Cerveau Front : terminé ! ») ; le bandeau garde les textes affichés actuels.
- Synthèse : `node <hf>/skills/media-use/audio/scripts/heygen-tts.mjs "<texte>" -o <chemin>.mp3 --lang fr [--voice <id>]`, `<hf>` = version la plus haute sous `~/.claude/plugins/cache/hyperframes/hyperframes/`.
- Un clip absent ou illisible ne rend jamais une annonce muette : voix du navigateur avec le texte complet.
- Commits en anglais sur `rajirahoui`, terminés par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **HeyGen non connecté** → `voix.py` s'arrête avec « HeyGen non connecté : lance « heygen auth login --oauth » », les clips déjà faits restent. *(Task 2 : `test_generer_garde_le_travail_fait`, `test_erreur_heygen_lisible`.)*
2. **Nom de clip forgé** (`/voix/../serveur.py`, `/voix/x.mp3.py`) → 404. *(Task 3 : `test_voix_nom_invalide_404`.)*
3. **Voix changée** (`--voix`) → tous les clips sont régénérés. *(Task 2 : `test_generer_regenere_si_voix_change`.)*
4. **Clip listé mais fichier illisible** → l'annonce passe quand même (pas de blocage de file). *(Task 4 : `clip en erreur : la file avance`.)*
5. **Deux assignés ou personne inconnue** → clip générique, jamais un prénom au hasard. *(Task 1 : `test_clip_generique`.)*

---

### Task 1: Clé `clip` sur les événements

**Files:** Modify `scripts/ecran/calcul.py`, `scripts/ecran/serveur.py` (`DEMO`, `evenement_demo`), `scripts/ecran/test_ecran.py`

**Interfaces:**
- Produces : chaque dict de `calcul.evenements` et de `serveur.evenement_demo` gagne `"clip": str`.
  - `case` / `tache` : un seul assigné dont le login a un profil avec `slug` → `f"{type}-{slug}"`, sinon `f"{type}-_"`.
  - `push` : branche = `slug` d'un profil → `f"push-{branche}"`, sinon `"push-_"`.
  - `fusion` : auteur de la PR = `github` d'un profil avec `slug` → `f"fusion-{slug}"`, sinon `"fusion-_"`.
  - `cerveau-<id>`, `palier-<p>` (le plus haut franchi), `jalon-<nom>`.
  - Démo : `case-lea`, `push-tom`, `fusion-sam`, `tache-lea`, `cerveau-03`, `palier-50`, `jalon-en-ligne`.
- [ ] **Step 1: Tests** — `TestEvenements` : `test_clip_personne` (case Léa → `"case-lea"`, push Tom → `"push-tom"`, fusion Raji → `"fusion-rajirahoui"`, tâche Léa → `"tache-lea"`), `test_clip_generique` (deux assignés → `"case-_"`, login inconnu → `"fusion-_"`, branche sans profil → `"push-_"`), `test_clip_objectifs` (`"cerveau-03"`, `"palier-75"` pour 20 → 80, `"jalon-en-ligne"`) ; `TestSons.test_evenement_demo_clips` (les 7 clips de démo dans l'ordre). Adapter les tests existants qui comparent un événement entier (`test_case_cochee`, `test_cerveau_100`, `test_palier_le_plus_haut`) en ajoutant la clé `clip`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → échecs `KeyError: 'clip'` / dicts différents.
- [ ] **Step 3: Implémenter** — `_evt(type_, texte, cles=(), clip="")` ; table login → slug à côté de `_prenoms`.
- [ ] **Step 4: GREEN** — même commande → `OK`.
- [ ] **Step 5: Commit** — `git commit -am "feat(ecran): voice clip key on every event"`

### Task 2: `voix.py` — générer les clips

**Files:** Create `scripts/ecran/voix.py`, `scripts/ecran/test_voix.py` ; Modify `.gitignore` (`scripts/ecran/voix/`)

**Interfaces:**
- Produces :
  - `phrases(membres: list[dict]) -> dict[str, str]` : clip → texte audio (Global Constraints), pour chaque membre `{prenom, slug}` + clips fixes (`*-_`, `cerveau-01..07`, `palier-25/50/75/100`, `jalon-taches/maquette/en-ligne`, `rafale`). `palier-100` = « Cent pour cent ! Projet complet ! ».
  - `generer(dossier: str, phrases: dict[str, str], synthese: Callable[[str, str], None], voix: Optional[str] = None) -> list[str]` : clips (re)générés ; saute un clip dont `index.json` a le même `texte` **et** la même `voix` et dont le fichier existe ; réécrit `index.json` (`{clip: {"fichier", "texte", "voix"}}`) après **chaque** clip réussi ; une exception de `synthese` remonte après sauvegarde.
  - `trouver_tts(racine: str = "~/.claude/plugins/cache/hyperframes/hyperframes") -> Optional[str]` : chemin de `heygen-tts.mjs` de la version la plus haute (tri numérique), ou `None`.
  - `synthese_heygen(script: str, voix: Optional[str]) -> Callable[[str, str], None]` : lance node (timeout 120 s) ; échec dont la sortie mentionne l'authentification (`auth`, `API key`, `credential`) → `RuntimeError("HeyGen non connecté : lance « heygen auth login --oauth »")`, sinon `RuntimeError` avec la fin de la sortie d'erreur.
  - `main(argv) -> int` : `--demo` (ajoute Léa/`lea`, Tom/`tom`, Sam/`sam`), `--voix <id>` (retenu dans `voix/choix.json`), `--lister` (voix dont la langue commence par `fr`). Membres = profils de `origin/main:equipe/` (`serveur.lister` + `calcul.lire_profil`, slug = nom du fichier). Affiche « N clips générés, M déjà prêts » ; erreur → message sur stderr, code 1.
- [ ] **Step 1: Tests** — `scripts/ecran/test_voix.py` (`unittest`, synthèse factice qui écrit le texte dans le fichier et compte ses appels) :
  - `test_phrases_par_membre` : Léa/`lea` → `phrases(...)["case-lea"] == "Léa coche une étape !"`, `["fusion-lea"] == "Léa fusionne dans méïne !"`, `["tache-lea"] == "Léa termine une tâche ! Bien joué !"`.
  - `test_phrases_fixes` : `["cerveau-03"] == "Cerveau Front : terminé !"`, `["palier-100"] == "Cent pour cent ! Projet complet !"`, `["jalon-en-ligne"] == "Jalon tenu ! L'appli est en ligne !"`, `["rafale"] == "Et ça continue !"`, et tous les noms respectent `^[a-z0-9_-]+$`.
  - `test_generer_seulement_les_manquants` : 1er appel → 2 clips générés ; 2e appel identique → `[]` ; texte d'un clip changé → seulement lui.
  - `test_generer_regenere_si_voix_change` : `voix="a"` puis `voix="b"` → tout régénéré.
  - `test_generer_garde_le_travail_fait` : synthèse qui lève au 2e clip → exception, et `index.json` contient le 1er.
  - `test_trouver_tts_version_la_plus_haute` : dossiers `0.8.9` et `0.8.145` avec le script → chemin de `0.8.145` ; aucun → `None`.
  - `test_erreur_heygen_lisible` : `synthese_heygen` avec un faux script node qui écrit « no API key found » sur stderr et sort en 1 → `RuntimeError` dont le message contient `heygen auth login --oauth`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_voix.py` → `ModuleNotFoundError: voix`.
- [ ] **Step 3: Implémenter** `voix.py` ; ajouter `scripts/ecran/voix/` au `.gitignore`.
- [ ] **Step 4: GREEN** — même commande → `OK` ; `python3 scripts/ecran/voix.py --demo` sans connexion HeyGen → message « HeyGen non connecté … », code 1, rien d'autre.
- [ ] **Step 5: Commit** — `git add scripts/ecran/voix.py scripts/ecran/test_voix.py .gitignore && git commit -m "feat(ecran): generate announcer voice clips with HeyGen"`

### Task 3: Servir les clips

**Files:** Modify `scripts/ecran/serveur.py`, `scripts/ecran/test_ecran.py`

**Interfaces:**
- Produces : `GET /voix/index.json` → le fichier `voix/index.json` à côté de la page, ou `{}` s'il est absent (`application/json`) ; `GET /voix/<nom>` avec `nom` ∈ `^[a-z0-9_-]+\.mp3$` et fichier présent → `audio/mpeg` ; sinon 404.
- [ ] **Step 1: Tests** — `TestSons` : `test_voix_index_absent` (`{}`), `test_voix_clip_servi` (`voix/case-lea.mp3` → 200, `audio/mpeg`, mêmes octets), `test_voix_nom_invalide_404` (`/voix/../serveur.py`, `/voix/x.mp3.py`, `/voix/ABSENT.mp3` → 404).
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → 404 au lieu de 200.
- [ ] **Step 3: Implémenter** dans `creer_serveur`.
- [ ] **Step 4: GREEN** — même commande → `OK`.
- [ ] **Step 5: Commit** — `git commit -am "feat(ecran): serve voice clips"`

### Task 4: `sons.js` et page — jouer les clips

**Files:** Modify `scripts/ecran/sons.js`, `scripts/ecran/test_sons.mjs`, `scripts/ecran/index.html`

**Interfaces:**
- Produces :
  - `planifier(lot)` → `voix: [{texte, clip}]` (`clip` de l'événement ; « … et N autres » → `clip: "rafale"`).
  - `moteur.chargerClips(index: object)` : retient les clés présentes.
  - `moteur.dire(texte, clip)` : clip connu et son actif → `new Audio('/voix/' + clip + '.mp3')`, fin sur `ended` / `error` / délai de secours (qui met l'audio en pause) ; sinon `speechSynthesis` comme aujourd'hui. `basculerMuet` met aussi en pause le clip en cours.
- [ ] **Step 1: Tests** — `test_sons.mjs` (adapter les tests `planifier` existants à `voix.map(v => v.texte)`) :
  - `planifier : clips et rafale` : 6 événements `case` avec `clip` → `voix[0].clip === 'case-…'`, `voix[4]` = `{texte: '… et 2 autres', clip: 'rafale'}`.
  - `dire joue le clip quand il existe` : fausse `Audio` (enregistre `src`, `play()` → promesse résolue) ; `chargerClips({'fusion-raji': {}})`, `dire('x', 'fusion-raji')`, déclencher `onended` → `src === '/voix/fusion-raji.mp3'`, `speechSynthesis.speak` jamais appelé.
  - `dire sans clip : voix du navigateur` : `dire('x', 'inconnu')` → `speak` appelé une fois.
  - `clip en erreur : la file avance` : déclencher `onerror` → la promesse se résout.
- [ ] **Step 2: RED** — `node --test scripts/ecran/test_sons.mjs` → échecs.
- [ ] **Step 3: Implémenter** `sons.js` ; dans `index.html` : au chargement `fetch('/voix/index.json')` → `moteur.chargerClips(...)` (échec ignoré) ; `traiterLot` appelle `bandeau(v.texte, …)` puis `moteur.dire(v.texte, v.clip)`.
- [ ] **Step 4: GREEN** — `node --test scripts/ecran/test_sons.mjs` → `fail 0` ; `python3 -m unittest scripts/ecran/test_ecran.py` → `OK` ; vérification headless avec le serveur jetable de vérification (sans clips) : la file avance, aucune ligne `CONSOLE` d'erreur.
- [ ] **Step 5: Commit** — `git commit -am "feat(ecran): play announcer clips, browser voice as fallback"`

### Task 5: Docs

**Files:** Modify `PLAYBOOK.md`, `README.md`

- [ ] **Step 1: PLAYBOOK** — tableau « Avant la nuit », ligne J-1 : « Raji : `heygen auth login --oauth`, puis `python3 scripts/ecran/voix.py` (après les 8 `/setup`) ; tester avec `--demo` ».
- [ ] **Step 2: README** — paragraphe « L'écran parle » : la voix d'annonceur vient de clips HeyGen générés sur le PC de l'écran (`scripts/ecran/voix.py`), et la voix du navigateur prend le relais si un clip manque.
- [ ] **Step 3: Vérifier** — `bash scripts/check.sh` → `OK : garde-fou passé`.
- [ ] **Step 4: Commit** — `git add PLAYBOOK.md README.md && git commit -m "docs: HeyGen announcer voice in playbook and readme"`
