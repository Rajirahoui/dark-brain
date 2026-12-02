# Écran géant — sons, voix et bandeau : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** L'écran géant annonce chaque événement GitHub de l'équipe (case cochée, push, fusion, tâche finie, cerveau à 100 %, palier, jalon tenu) par un son généré, une voix française et un bandeau.

**Architecture:** Le serveur compare chaque collecte réussie à la précédente avec une fonction pure (`calcul.evenements`) et publie les événements numérotés dans `/data.json`. La page relit toutes les 5 s, planifie chaque lot avec la logique pure de `scripts/ecran/sons.js` (testée sous Node), puis joue un son Web Audio, la voix `speechSynthesis` et le bandeau ou le plein écran.

**Tech Stack:** Python 3.9+ stdlib, git, gh, JavaScript vanilla (Web Audio, speechSynthesis, BroadcastChannel), `node --test` (Node 22, sans dépendance).

**Spec:** `docs/superpowers/specs/2026-12-02-ecran-sons-design.md` (complète `docs/superpowers/specs/2026-12-01-ecran-geant-design.md`)

## Global Constraints

- Python **3.9+, stdlib seulement** ; JS **sans librairie** ; aucun fichier audio dans le repo : tous les sons sont **générés** (Web Audio) et les mélodies sont **originales**.
- Voix `speechSynthesis`, `lang = "fr-FR"`, voix « Thomas » si présente.
- Rangs : `jalon` 7 > `palier` 6 > `cerveau` 5 > `tache` 4 > `fusion` 3 > `push` 2 > `case` 1. Objectifs (plein écran + musique) : `tache`, `cerveau`, `palier`, `jalon`.
- Sons par type : `case` tic · `push` ding · `fusion` gong · `tache` jingle (~1,5 s) · `cerveau` fanfare (~3 s) · `palier` grande fanfare (~4 s) · `jalon` grande musique (~6 s).
- Par lot : un seul son (celui du rang le plus haut), puis au plus 4 voix par rang décroissant, puis « … et N autres ».
- Collecte toutes les **15 s** ; la page relit `/data.json` toutes les **5 s** ; le serveur garde les **50** derniers événements.
- Rien n'est rejoué : ni au premier chargement de la page, ni quand `session` change (serveur relancé).
- Données non fiables (titres, étapes) : `textContent` seulement, jamais `innerHTML`.
- Commits en anglais, sur `rajirahoui`, terminés par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Collecte ratée entre deux bonnes** → aucun événement en double, aucun perdu. *(Task 2 : `test_echec_entre_deux_collectes_sans_doublon`.)*
2. **Serveur relancé pendant la Nuit** → rien de ce qui est déjà vrai n'est réannoncé (paliers, cerveaux, jalons). *(Task 1 : `test_deja_initial_couvre_ce_qui_est_vrai` ; Task 3 : `nouvelle session : pas de rejeu`.)*
3. **`/sync` ramène `main` avant de pousser** → seuls les commits du membre comptent, une fusion seule ne dit rien. *(Task 2 : `test_nouveaux_commits_sans_main_ni_fusion`.)*
4. **Ancienne tête de branche introuvable** → la collecte ne plante pas, on retombe sur `origin/main..branche`. *(Task 2 : `test_nouveaux_commits_tete_inconnue`.)*
5. **Voix qui ne finit jamais** (`onend` jamais appelé, aucune voix installée) → la file continue grâce au délai de secours. *(Task 4 : vérification headless, les bandeaux de démo défilent.)*

---

### Task 1: `calcul.py` — détection des événements

**Files:** Modify `scripts/ecran/calcul.py`, `scripts/ecran/test_ecran.py`

**Interfaces:**
- Consumes: `fusionner_plans`, `issue_du_plan`, `est_tache`, `construire`, `CERVEAUX`, `JALON_TACHES`, `JALON_MAQUETTE`, `JALON_EN_LIGNE` (existants).
- Produces :
  - `liste_etapes(texte: str) -> list[tuple[bool, str]]` : (cochée, texte) dans l'ordre, hors code ; `etapes()` la réutilise.
  - `RANGS = {"jalon": 7, "palier": 6, "cerveau": 5, "tache": 4, "fusion": 3, "push": 2, "case": 1}`.
  - `jalons_tenus(sources: dict) -> set[str]` ⊂ `{"taches", "maquette", "en-ligne"}` (règles de la spec § 6.3 ; « taches » faux sans profil).
  - `deja_initial(sources: dict, maintenant: datetime) -> set[str]` : `palier:<p>` pour p ≤ global, `cerveau:<id>` pour chaque cerveau 01-07 à 100, `jalon:<nom>` pour `jalons_tenus`.
  - `evenements(avant: Optional[dict], apres: dict, maintenant: datetime, deja: set[str]) -> list[dict]` : pure (ne modifie pas `deja`). Chaque événement `{"type", "rang", "texte", "cles": [str]}`, trié par rang décroissant. `avant is None` → `[]`.
  - Sources (en plus de l'existant) : profils avec `"slug"` ; `"commits": {branche: [sujets]}` (commits nouveaux déjà filtrés par le serveur) ; PR avec `"headRefName"`, `"author": {"login"}`, `"title"`.
- Règles et textes exacts :
  - `case` : par plan fusionné de `apres`, chaque étape cochée qui n'est pas cochée dans la version `avant` du même chemin (ou absente). Qui = prénoms des assignés de l'issue du plan (dans `apres`). `"Léa a coché : <étape[:80]>"`, `"Léa et Tom ont coché : …"`, `"Léa, Tom et Sam ont coché : …"`, sans assigné `"Quelqu'un a coché : …"`.
  - `push` : pour chaque branche ≠ `main` de `apres["commits"]`, les sujets qui ne commencent pas par `plan: avancement` ; n ≥ 1 → `"Tom a poussé 1 commit sur sa branche"` / `"… 3 commits …"`. Nom = `prenom` du profil dont `slug` = branche, sinon la branche.
  - `fusion` : PR à `mergedAt` non nul dans `apres`, nul ou absente dans `avant` → `"Raji a fusionné dans main"` (prénom du profil dont `github` = `author.login`, sinon le login).
  - `tache` : issue `est_tache`, ouverte dans `avant`, fermée `COMPLETED` ou sans raison dans `apres` → `"Léa a fini la tâche 7, écran d'accueil"` / `"Léa et Tom ont fini …"` / sans assigné `"La tâche 7 est finie, écran d'accueil"`.
  - `cerveau` : `pct` d'un cerveau 01-07 ≠ 100 avant, = 100 après, `cerveau:<id>` ∉ `deja` → `"Cerveau FRONT terminé !"`, `cles = ["cerveau:03"]`.
  - `palier` : paliers p ∈ {25, 50, 75, 100} avec `global_avant (None = 0) < p <= global_apres` et `palier:<p>` ∉ `deja` ; **un seul événement**, pour le plus haut : `"Le projet est à 50 % !"`, `cles` = tous ces paliers.
  - `jalon` : nom ∈ `jalons_tenus(apres)`, `jalon:<nom>` ∉ `deja`, `maintenant` < son heure → `"Jalon tenu : chacun a sa tâche avant 17 h 15 !"`, `"Jalon tenu : maquette validée avant 18 h !"`, `"Jalon tenu : appli en ligne avant 20 h !"`.

- [ ] **Step 1: Tests** — classe `TestEvenements` (helpers existants `iss`, `src`, `profil` ; `profil` accepte un `slug` optionnel ; sources sans `commits` = `{}`) :
  - `test_premiere_collecte_rien` : `evenements(None, src(), T, set()) == []`.
  - `test_case_cochee` : plan `Issue: #7` `- [ ] brancher la liste sur l'API` puis `- [x] …`, issue #7 assignée `lea99` (profil Léa) → un événement `{"type": "case", "rang": 1, "texte": "Léa a coché : brancher la liste sur l'API", "cles": []}`.
  - `test_case_deux_assignes` : assignés Léa et Tom → texte commence par `"Léa et Tom ont coché : "`.
  - `test_push_ignore_les_plans` : `apres["commits"] = {"tom": ["feat: x", "plan: avancement p", "fix: y"]}`, profil Tom slug `tom` → `"Tom a poussé 2 commits sur sa branche"` ; `{"tom": ["plan: avancement p"]}` → aucun push ; `{"main": ["feat"]}` → aucun push.
  - `test_fusion` : PR 30 `mergedAt` None → `"2026-12-04T00:10:00Z"`, auteur `raji1` (profil Raji) → `"Raji a fusionné dans main"`.
  - `test_tache_finie` : #7 `pole:front` ouverte → fermée `COMPLETED`, titre « écran d'accueil », assignée Léa → `"Léa a fini la tâche 7, écran d'accueil"` ; fermée `NOT_PLANNED` → rien.
  - `test_cerveau_100` : unique tâche `pole:front` ouverte → fermée → un `cerveau` `"Cerveau FRONT terminé !"` ; avec `deja = {"cerveau:03"}` → pas de `cerveau`.
  - `test_palier_le_plus_haut` : global 20 → 80 → un seul `palier`, `"Le projet est à 75 % !"`, `cles == ["palier:25", "palier:50", "palier:75"]` ; global 60 → 40 → rien ; `deja` contenant `palier:50` et global 40 → 60 → rien.
  - `test_jalon_avant_l_heure` : tâche `pole:infra` « Mise en ligne : … » fermée entre avant et après, `maintenant = h(3, 19, 30)` → `"Jalon tenu : appli en ligne avant 20 h !"` ; `maintenant = h(3, 20, 5)` → pas de `jalon`.
  - `test_jalon_taches` : deux profils, chacun une tâche ouverte assignée dans `apres` seulement, `maintenant = h(3, 17)` → `"Jalon tenu : chacun a sa tâche avant 17 h 15 !"`.
  - `test_tri_par_rang` : une fusion qui ferme une tâche → types `["tache", "fusion"]` dans cet ordre (plus cerveau/palier si franchis : vérifier seulement l'ordre décroissant des rangs).
  - `test_deja_initial_couvre_ce_qui_est_vrai` : global 60, cerveau 02 à 100, maquette fermée → `{"palier:25", "palier:50", "cerveau:02", "jalon:maquette"} <= deja_initial(s, T)` et `"palier:75" not in`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → erreurs `evenements` / `deja_initial` absents.
- [ ] **Step 3: Implémenter** dans `calcul.py` selon les interfaces (réutiliser `construire()` pour les % avant/après et la même table prénom ↔ login que `_taches`).
- [ ] **Step 4: GREEN** — même commande → `OK` (tous les tests, anciens compris).
- [ ] **Step 5: Commit** — `git commit -am "feat(ecran): detect team events between two collections"`

### Task 2: `serveur.py` — collecte des têtes et commits, événements numérotés, démo

**Files:** Modify `scripts/ecran/serveur.py`, `scripts/ecran/test_ecran.py`

**Interfaces:**
- Consumes: `calcul.evenements`, `calcul.deja_initial`, `calcul.RANGS` (Task 1).
- Produces :
  - `tetes(sortie: str) -> dict[str, str]` : sortie de `git for-each-ref --format='%(refname:short) %(objectname)' refs/remotes/origin` → `{branche: sha}`, mêmes exclusions que `branches_distantes`.
  - `nouveaux_commits(repo: str, branche: str, avant: Optional[str]) -> list[str]` : sujets ; `avant` connu → `git log --no-merges --format=%s <avant>..origin/<b> ^origin/main` ; `avant` None **ou erreur git** → `git log --no-merges --format=%s origin/main..origin/<b>`.
  - `collecter(repo: str, tetes_avant: dict[str, str]) -> dict` : en plus de l'existant, `"tetes"`, `"commits"` (seulement les branches ≠ `main` dont la tête diffère de `tetes_avant`), profils avec `"slug"` (nom du fichier sans `.md`), PR `--json number,state,mergedAt,headRefName,author,title`. Première collecte (`tetes_avant` vide) : `"commits" = {}`.
  - `memoire_vide() -> dict` = `{"sources": None, "deja": set(), "id": 0}`.
  - `ajouter_evenements(cache: dict, memoire: dict, evts: list[dict]) -> None` : numérote (`memoire["id"] += 1` → `e["id"]`), ajoute les `cles` à `memoire["deja"]`, `cache["evenements"]` = 50 derniers.
  - `rafraichir(cache, collecteur, maintenant, calculer=calcul.construire, memoire=None) -> None` : succès → si `memoire["sources"]` est None : `deja = deja_initial(...)`, aucun événement ; sinon `ajouter_evenements(..., calcul.evenements(memoire["sources"], sources, maintenant, memoire["deja"]))` ; puis `memoire["sources"] = sources`. Échec → `memoire` intact (comportement d'erreur actuel inchangé). `memoire=None` → mémoire jetable (tests existants inchangés).
  - `cache_initial(maintenant)` ajoute `"session": maintenant.isoformat(timespec="seconds")` et `"evenements": []`.
  - `evenement_demo(i: int) -> dict` : le i-ème (modulo 7) de : case « Léa a coché : brancher la liste sur l'API » · push « Tom a poussé 3 commits sur sa branche » · fusion « Sam a fusionné dans main » · tache « Léa a fini la tâche 7, écran d'accueil » · cerveau « Cerveau FRONT terminé ! » · palier « Le projet est à 50 % ! » · jalon « Jalon tenu : appli en ligne avant 20 h ! » (avec `rang` de `RANGS`, `cles: []`).
  - `creer_serveur` sert aussi `GET /sons.js` (fichier `sons.js` à côté de la page, `application/javascript; charset=utf-8`).
  - `main` : boucle toutes les **15 s** ; collecteur réel = `collecter(REPO, (memoire["sources"] or {}).get("tetes", {}))` ; `--demo` : après chaque rafraîchissement, `ajouter_evenements(cache, memoire, [evenement_demo(n)])`, n croissant.

- [ ] **Step 1: Tests** — classe `TestSons`, repo git jetable via un helper `depot()` (bare `origin` + clone, commits par `git -c user.name=t -c user.email=t@t commit`) :
  - `test_tetes` : `"origin 1\norigin/HEAD aa\norigin/main bb\norigin/lea cc\n"` → `{"main": "bb", "lea": "cc"}`.
  - `test_nouveaux_commits_sans_main_ni_fusion` : `lea` a « feat: a » (tête T0 notée après fetch) ; `main` reçoit « feat: autre » ; sur `lea` : merge de `origin/main`, puis « plan: avancement p » et « feat: b », push, fetch → `nouveaux_commits(d, "lea", T0) == ["feat: b", "plan: avancement p"]`.
  - `test_nouveaux_commits_tete_inconnue` : `avant = "0" * 40` → même résultat que `avant=None` (commits de `lea` hors `main`), sans exception.
  - `test_ajouter_evenements_numerote_et_borne` : 60 événements ajoutés un par un → ids 11..60 dans `cache["evenements"]`, `len == 50`, `memoire["id"] == 60`, `cles` versées dans `deja`.
  - `test_premiere_collecte_initialise_deja` : `rafraichir(cache, collecteur → sources à global 60, T, memoire=m)` → `cache["evenements"] == []`, `"palier:50" in m["deja"]`.
  - `test_echec_entre_deux_collectes_sans_doublon` : collecte 1 (tâche #7 ouverte), collecte 2 qui lève, collecte 3 (#7 fermée) → exactement un événement `tache`, id 1 ; une collecte 4 identique à 3 → toujours un seul.
  - `test_cache_initial_session` : `cache_initial(T)["session"] == "2026-12-04T01:00:00+01:00"`, `["evenements"] == []`.
  - `test_evenement_demo_cycle` : `[evenement_demo(i)["type"] for i in range(8)] == ["case", "push", "fusion", "tache", "cerveau", "palier", "jalon", "case"]`.
  - `test_serveur_sert_sons_js` : fichier `sons.js` temporaire à côté de la page → `GET /sons.js` 200, `Content-Type` commence par `application/javascript`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → erreurs sur les nouvelles fonctions.
- [ ] **Step 3: Implémenter** dans `serveur.py`.
- [ ] **Step 4: GREEN** — même commande → `OK`. Fumée : `python3 scripts/ecran/serveur.py --demo --port 8799 --sans-navigateur &`, puis `curl -s --retry 10 --retry-connrefused --retry-delay 1 127.0.0.1:8799/data.json` → `session` présent ; ~20 s plus tard, `evenements` contient au moins un événement ; arrêter le serveur.
- [ ] **Step 5: Commit** — `git add scripts/ecran/ && git commit -m "feat(ecran): numbered events in data.json, branch heads and new commits, demo events"`

### Task 3: `sons.js` — logique de file et moteur de son

**Files:** Create `scripts/ecran/sons.js`, `scripts/ecran/test_sons.mjs`

**Interfaces:**
- Produces (fichier unique, chargé par la page en `<script src="/sons.js">` et importable sous Node : en fin de fichier `if (typeof module !== 'undefined') module.exports = { … }`) :
  - `OBJECTIFS = ['tache', 'cerveau', 'palier', 'jalon']`.
  - `nouveaux(suivi, data) -> {suivi, lot}` : `suivi = {session, vu}`. Session différente (ou suivi nul) → `{suivi: {session: data.session, vu: max id ou 0}, lot: []}` ; sinon `lot` = événements d'`id > vu`, triés par id, et `vu` = nouveau max.
  - `planifier(lot) -> {son, objectif, voix}` : `son` = type du rang le plus haut (ou `null` si lot vide) ; `objectif` = cet événement s'il est d'un type `OBJECTIFS`, sinon `null` ; `voix` = textes par rang décroissant (ordre d'arrivée à rang égal), 4 au plus, puis `"… et N autres"` si N > 0.
  - Moteur (navigateur seulement, non testé sous Node) : `creerMoteur() -> {activer(), jouer(type): Promise, dire(texte): Promise, muet: bool}`. `jouer` synthétise le son du type (Global Constraints, oscillateurs + enveloppes `GainNode`, mélodies originales). `dire` = `speechSynthesis` `fr-FR` (voix « Thomas » si listée), résolue à `onend`, à `onerror`, ou après **`max(4000, 90 ms × longueur du texte)`** au plus tard (secours si `onend` ne vient jamais). Muet ou non activé → `jouer` et `dire` se résolvent sans son après la durée prévue (les bandeaux gardent leur rythme).

- [ ] **Step 1: Tests** — `scripts/ecran/test_sons.mjs` avec `node:test` et `node:assert/strict`, `createRequire` pour charger `sons.js` :
  - `premier chargement : pas de rejeu` : `nouveaux(null, {session: 's1', evenements: [{id: 3}, {id: 5}]})` → `lot` vide, `suivi.vu === 5`.
  - `nouveaux événements seulement` : suivi `{session: 's1', vu: 5}`, data ids 4..7 → `lot` ids `[6, 7]`, `vu === 7`.
  - `nouvelle session : pas de rejeu` : suivi `{session: 's1', vu: 87}`, data `{session: 's2', evenements: [{id: 1}, {id: 2}]}` → `lot` vide, `suivi` = `{session: 's2', vu: 2}`.
  - `planifier : le plus haut rang gagne` : lot `case` (1), `jalon` (7), `fusion` (3) → `son === 'jalon'`, `objectif.type === 'jalon'`, `voix` = textes jalon, fusion, case.
  - `planifier : rafale` : 7 événements `case` → `voix.length === 5`, dernière `"… et 3 autres"`.
  - `planifier : pas d'objectif` : lot `push` seul → `objectif === null`, `son === 'push'`.
  - `planifier : lot vide` → `{son: null, objectif: null, voix: []}`.
- [ ] **Step 2: RED** — `node --test scripts/ecran/test_sons.mjs` → échec (fichier absent).
- [ ] **Step 3: Implémenter** `sons.js` (logique pure + moteur).
- [ ] **Step 4: GREEN** — `node --test scripts/ecran/test_sons.mjs` → `pass 7`, `fail 0`.
- [ ] **Step 5: Commit** — `git add scripts/ecran/sons.js scripts/ecran/test_sons.mjs && git commit -m "feat(ecran): announcement queue logic and Web Audio sound engine"`

### Task 4: `index.html` — activation, muet, un seul onglet, bandeau, plein écran

**Files:** Modify `scripts/ecran/index.html`

**Interfaces:**
- Consumes: `nouveaux`, `planifier`, `creerMoteur`, `OBJECTIFS` (Task 3) ; `/data.json` avec `session` et `evenements` (Task 2).

- [ ] **Step 1: Page** —
  - `<script src="/sons.js"></script>` avant le script de la page.
  - **Bouton « Activer le son »** fixé en bas au centre (grand, contraste fort) ; clic → `moteur.activer()` puis le bouton disparaît.
  - **Touche M** : bascule `moteur.muet` ; pastille « son coupé » dans l'en-tête quand muet ; pastille « son repris par un autre onglet » quand l'onglet a cédé.
  - **Un seul onglet** : `BroadcastChannel('ecran-sons')` ; au chargement, l'onglet poste `{nouveau: Date.now()}` ; un onglet qui reçoit ce message cède le son (reste affiché, `moteur.muet = true` définitivement).
  - **Lecture** : `charger()` toutes les **5 s** ; après `rendre(d)`, `({suivi, lot} = nouveaux(suivi, d))` ; si `lot` non vide, il est ajouté à une **file de lots** traitée un lot à la fois (un lot n'interrompt jamais le précédent).
  - **Traitement d'un lot** : `p = planifier(lot)` ; si `p.objectif` → plein écran coloré (couleur par type, texte de l'objectif en très gros) pendant `moteur.jouer(p.son)`, puis disparaît ; sinon `jouer(p.son)` avec le bandeau du premier texte ; puis pour chaque texte de `p.voix` : bandeau en bas (`textContent`, couleur du type quand connue) pendant `moteur.dire(texte)`.
  - Couleurs : `case` / `push` accent `#5B4BD6`, `fusion` vert `#2DD4BF`, objectifs fonds `#5B4BD6` (tache), `#0E9F8E` (cerveau), `#C2410C` (palier), `#F5A524` texte sombre (jalon) — contraste ≥ 4,5:1.
- [ ] **Step 2: Vérifier en démo** — serveur `--demo --sans-navigateur` sur un port libre, puis Chrome headless avec `--autoplay-policy=no-user-gesture-required --virtual-time-budget=90000 --dump-dom` : le DOM final montre un bandeau ou un plein écran dont le texte est l'un des 7 textes de démo, et non le premier (la file a avancé même sans voix installée en headless : délai de secours) ; aucune ligne `CONSOLE` d'erreur (`--enable-logging=stderr`). Recharger la page (nouveau dump à 3 s) → aucun bandeau affiché (pas de rejeu). Arrêter le serveur.
- [ ] **Step 3: Écoute (Raji, PC + TV)** — `python3 scripts/ecran/serveur.py --demo` : cliquer « Activer le son », entendre les 7 sons et voix en ~2 min ; M coupe puis remet ; ouvrir un 2e onglet → un seul parle.
- [ ] **Step 4: Commit** — `git commit -am "feat(ecran): sound activation, mute key, single speaking tab, banners and celebrations"`

### Task 5: Docs — PLAYBOOK et README

**Files:** Modify `PLAYBOOK.md`, `README.md`

- [ ] **Step 1: PLAYBOOK** — ligne 16h30 : ajouter « cliquer *Activer le son*, volume TV réglé ; touche M = muet ».
- [ ] **Step 2: README** — section « Apparaître sur l'écran géant », après le tableau : un paragraphe « L'écran parle » : chaque case cochée, push, fusion, tâche finie, cerveau à 100 %, palier et jalon tenu est annoncé par un son et une voix (« Tom a poussé 3 commits sur sa branche ») ; seuls tes commits poussés comptent ; ramener `main` avec `/sync` ne dit rien.
- [ ] **Step 3: Vérifier** — `bash scripts/check.sh` → `OK : garde-fou passé`.
- [ ] **Step 4: Commit** — `git add PLAYBOOK.md README.md && git commit -m "docs: big-screen sounds in playbook and readme"`
