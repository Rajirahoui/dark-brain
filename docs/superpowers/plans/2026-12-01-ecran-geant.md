# Écran géant — plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Une page plein écran, servie depuis le PC de Raji, qui montre en direct le graphe des 8 cerveaux, la to-do (issues + étapes de plan), le % d'avancement, le chrono 16h39 → 8h01 et les alertes de `/point` ; plus le hook qui pousse les plans dès qu'une case est cochée.

**Architecture:** `scripts/ecran/serveur.py` (Python standard) collecte `gh` + `git` toutes les 30 s dans un fil de fond, calcule tout avec les fonctions pures de `scripts/ecran/calcul.py` et sert `index.html` + `/data.json` sur `127.0.0.1:8765`. La page (`scripts/ecran/index.html`, HTML/CSS/JS sans librairie) relit `/data.json` toutes les 10 s et fait tourner le chrono à la seconde. Un hook PostToolUse (`scripts/plan-push.sh`) commite et pousse un plan modifié sur la branche perso ; `check.sh` bloque en plus les clés d'API.

**Tech Stack:** Python 3.9+ (stdlib : `http.server`, `subprocess`, `threading`, `json`, `unittest`), bash, git, gh, HTML/CSS/JS vanilla.

**Spec:** `docs/superpowers/specs/2026-12-01-ecran-geant-design.md` · **Maquette validée :** `docs/superpowers/specs/2026-12-01-ecran-geant-maquette.dc.html`

## Global Constraints

- Python **3.9+, bibliothèque standard seulement**, aucun `pip install`. Dates gh (`…Z`) : remplacer `Z` par `+00:00` avant `datetime.fromisoformat`.
- Serveur lié à **`127.0.0.1`** uniquement, port par défaut **8765**.
- La Nuit : début **2026-12-03T16:39:00+01:00**, fin **2026-12-04T08:01:00+01:00**. Jalons : 17h15 tâches · 18h maquette · 20h en ligne · 23h appli minimale · 3h gel des fonctions · 7h gate livraison · 7h45 gel final.
- **Tâche** = issue avec un label `pole:*` ou `defi:*`, sans « plus tard » dans le titre (casse ignorée), sauf fermée en `NOT_PLANNED`. Ce seul ensemble sert au %, à la to-do et aux alertes.
- Cerveaux : `pole:sujet`→`01` SUJET · `pole:design`→`02` DESIGN · `pole:front`→`03` FRONT · `pole:back`→`04` BACK · `pole:infra`→`05` INFRA · tout `defi:*`→`06` DÉFIS · `pole:pitch`→`07` PITCH ; `00` MÈRE = global. Responsable = profil dont `cerveau:` vaut `0N_CERVEAU_<NOM>`.
- Profils `equipe/<slug>.md` : frontmatter `prenom:`, `github:`, `cerveau:` (lus sur `origin/main`).
- Hook : **toujours `exit 0`**, jamais sur `main`, jamais de force-push, ne commite **que** le plan.
- Repo public : aucune vraie clé dans un fichier. Les fixtures de test de clés sont **fabriquées par morceaux** (`printf '%s%s' 'sk-' '…'`), jamais écrites en clair, et **sans suite de 10 chiffres commençant par 0** (le motif téléphone de `check.sh` la bloque), sinon `check.sh` bloque le repo lui-même.
- Textes d'interface en français. Données de démo fictives (prénoms de la maquette).
- Titres d'issues et étapes = contenu non fiable : la page les insère avec `textContent`, **jamais `innerHTML`**.
- Commits en anglais, style conventionnel, sur la branche perso (jamais `main`), terminés par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Première collecte hors ligne ou `gh` déconnecté** → le serveur ne plante pas, `/data.json` répond avec `maj: null` et `erreur`, la page affiche « — » et le badge orange. *(Task 5 : `test_rafraichir_echec_garde_les_donnees`, `test_cache_initial`.)*
2. **Issue assignée à un login sans profil `equipe/`** → on affiche le login, pas de plantage. *(Task 3 : `test_login_sans_profil`.)*
3. **Chemin Windows dans le JSON du hook** (`C:\\Users\\…\\docs\\superpowers\\plans\\x.md`) → le plan est reconnu et poussé. *(Task 2 : « chemin Windows reconnu ».)*
4. **Avant `/sujet` (aucune tâche) et avant 17h15** → % « — », cerveaux « aucune tâche », pas d'alerte « tâche libre » ni « membre sans tâche ». *(Task 3 : `test_aucune_tache` ; Task 4 : `test_rien_avant_17h15`.)*
5. **To-do plus haute que l'écran** (12 tâches) → défilement automatique, mise en page intacte. *(Task 6 : vérification avec `demo.json` à 12 tâches.)*

---

### Task 1: `check.sh` bloque les clés d'API

**Files:**
- Modify: `scripts/check.sh` (après le bloc e-mail)
- Modify: `scripts/test-check.sh` (après le test « e-mail bloqué »)
- Modify: `CLAUDE.md` (règle 5)

**Interfaces:**
- Produces: `check.sh` sort en 1 avec `KO : clé d'API ou secret dans un fichier (repo public). Retire-la et révoque-la.` quand un fichier suivi ou non suivi (hors `rag/`) contient une clé.

- [ ] **Step 1: Tests** — dans `scripts/test-check.sh`, après « e-mail bloqué », une boucle sur des clés fabriquées par morceaux, puis deux faux positifs :

```bash
for k in 'sk-|ant-api03-abcdefghijklmnopqrstuv' 'ghp_|abcdefghijklmnopqrstuvwxyzABCDEFGHIJ' \
         'github_pat_|11ABCDEFGHIJKLMNOP_abcdef' 'AKIA|ABCDEFGHIJKLMNOP' \
         'AIza|SyAbcdefghijklmnopqrstuvwxyzABCDEFG' 'xoxb-|12345-abcdefghij' \
         '-----BEGIN RSA |PRIVATE KEY-----'; do
  printf 'cle = %s%s\n' "${k%%|*}" "${k#*|}" > k.txt; git add k.txt
  expect "clé ${k%%|*}… bloquée" 1 "$(run)"; git rm -qf k.txt
done
printf 'task-management-and-risk-free-scikit-learn AKIA\n' > k.txt; git add k.txt
expect "texte ordinaire (task-…, AKIA seul) passe" 0 "$(run)"; git rm -qf k.txt
```

- [ ] **Step 2: RED** — `bash scripts/test-check.sh` → lignes `FAIL clé …` (7), le reste `ok`.
- [ ] **Step 3: `check.sh`** — après le bloc e-mail, même forme que lui, avec l'ERE :
  `(^|[^A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----`
  (la borne avant `sk-` évite `task-…`). Ajouter « clé d'API » à la ligne de commentaire d'en-tête.
- [ ] **Step 4: GREEN** — `bash scripts/test-check.sh` → aucune ligne `FAIL` ; `bash scripts/check.sh` sur le vrai repo → `OK : garde-fou passé` (la spec et ce plan citent des motifs, pas des clés).
- [ ] **Step 5: `CLAUDE.md` règle 5** — remplacer « bloque téléphones, e-mails et liens cassés » par « bloque téléphones, e-mails, clés d'API courantes et liens cassés », et « Il ne voit ni les clés d'API ni les extraits du corpus : ça, c'est chacun. » par « Il ne voit ni les clés exotiques ni les extraits du corpus : ça, c'est chacun. » Relancer `bash scripts/check.sh` → OK.
- [ ] **Step 6: Commit** — `git add scripts/check.sh scripts/test-check.sh CLAUDE.md && git commit -m "feat(check): block common API keys and private keys"`

### Task 2: Hook de push auto des plans

**Files:**
- Create: `scripts/plan-push.sh`, `scripts/test-plan-push.sh`
- Modify: `.claude/settings.json`

**Interfaces:**
- Consumes: `bash scripts/branche.sh --slug` (existant) → slug du membre.
- Produces: hook PostToolUse. Entrée : JSON Claude Code sur stdin (`tool_input.file_path`). Variable `PLAN_PUSH_SYNC=1` = exécution au premier plan (tests seulement).

- [ ] **Step 1: Tests** — `scripts/test-plan-push.sh`, même ossature que `scripts/test-branche.sh` (repo jetable, faux `gh` qui répond `$FAKE_LOGIN` à `api user --jq .login` et vide à `.name`). Remote `main` contient `equipe/lea.md` (`github: lea99`), `scripts/branche.sh`, `scripts/plan-push.sh`, `docs/superpowers/plans/.gitkeep`. Clone de travail, `FAKE_LOGIN=lea99`, `export PLAN_PUSH_SYNC=1`, branche `lea` créée depuis `origin/main` et poussée. Helper `hook() { printf '{"tool_name":"Edit","tool_input":{"file_path":"%s"}}' "$1" | bash scripts/plan-push.sh; echo $?; }` et `n() { git rev-list --count HEAD; }`. Cas (`expect nom attendu obtenu`) :
  - « hors plans : aucun commit » : `README.md` modifié, `hook "$PWD/README.md"` → `n` inchangé.
  - « toujours exit 0 » : `echo 'pas du json' | bash scripts/plan-push.sh; echo $?` → `0`.
  - « plan + autre fichier : seul le plan est commité » : `docs/superpowers/plans/p.md` créé (`Issue: #1`, `- [ ] a`) et `README.md` modifié, `hook "$PWD/docs/superpowers/plans/p.md"` → `git show --name-only --format= HEAD` = `docs/superpowers/plans/p.md` et `git status --porcelain` contient ` M README.md`.
  - « le plan arrive sur origin/lea » : `git ls-remote origin refs/heads/lea | cut -f1` = `git rev-parse HEAD`.
  - « chemin Windows reconnu » : modifier `p.md`, `hook 'C:\\w\\docs\\superpowers\\plans\\p.md'` (deux antislashs par séparateur, comme dans le JSON réel) → `n` +1.
  - « sur main : aucun commit » : `git switch -q main`, modifier un plan, hook → `n` inchangé.
  - « branche absente sur origin : aucun commit » : profil `equipe/tom.md` (`github: tom7`) poussé sur `main` au départ ; `FAKE_LOGIN=tom7`, branche locale `tom` jamais poussée, plan modifié, hook → `n` inchangé.
- [ ] **Step 2: RED** — `bash scripts/test-plan-push.sh` → `FAIL` (script absent).
- [ ] **Step 3: `scripts/plan-push.sh`** — seule la détection est synchrone, tout le reste part en arrière-plan détaché :

```bash
#!/usr/bin/env bash
# Hook PostToolUse : pousse un plan superpowers dès qu'il change, pour l'écran géant.
# Ne commite QUE ce plan, jamais sur main, jamais de force ; sort toujours en 0.
set -u
root=${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}
f=$(sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1 | sed 's#\\\\#/#g')
case "$f" in *docs/superpowers/plans/*.md) ;; *) exit 0 ;; esac
rel=docs/superpowers/plans/${f##*docs/superpowers/plans/}
pousser() {
  cd "$root" || return
  b=$(git symbolic-ref -q --short HEAD) || return
  [ "$b" != main ] && [ "$b" = "$(bash scripts/branche.sh --slug)" ] || return
  git show-ref -q --verify "refs/remotes/origin/$b" || return   # /setup publie la branche, pas nous
  git add -- "$rel" && git commit -q -m "plan: avancement $(basename "$rel" .md)" -- "$rel" || return
  git push -q origin "$b"                                         # pre-push lance check.sh
}
if [ -n "${PLAN_PUSH_SYNC:-}" ]; then pousser >/dev/null 2>&1; else pousser </dev/null >/dev/null 2>&1 & fi
exit 0
```

- [ ] **Step 4: GREEN** — `bash scripts/test-plan-push.sh` → que des `ok`.
- [ ] **Step 5: `.claude/settings.json`** — dans `hooks`, à côté de `SessionStart` :
  `"PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/scripts/plan-push.sh\"", "timeout": 10}]}]`
  Vérifier : `python3 -m json.tool .claude/settings.json >/dev/null && echo ok`.
- [ ] **Step 6: Commit** — `git add scripts/plan-push.sh scripts/test-plan-push.sh .claude/settings.json && git commit -m "feat(hooks): auto-push superpowers plans when a step is ticked"`

### Task 3: `calcul.py` — plans et avancement

**Files:**
- Create: `scripts/ecran/calcul.py`, `scripts/ecran/test_ecran.py`

**Interfaces:**
- Produces (tous dans `calcul.py`) :
  - `CERVEAUX: list[tuple[str, str, str]]` = `[("00","MÈRE","00_CERVEAU_MERE"), ("01","SUJET","01_CERVEAU_SUJET"), …, ("07","PITCH","07_CERVEAU_PITCH")]` (06 : `"DÉFIS"`, `"06_CERVEAU_DEFIS"`).
  - `lire_profil(texte: str) -> dict` → `{"prenom", "github", "cerveau"}` (absent → `None`).
  - `etapes(texte: str) -> tuple[int, int, list[str]]` → (cochées, total, textes des non cochées dans l'ordre). Étape = ligne `^\s*- \[( |x|X)\] (.*)`, hors blocs ```` ``` ```` / `~~~`.
  - `issue_du_plan(texte: str) -> Optional[int]` → regex `Issue:\**\s*#(\d+)` dans les 20 premières lignes.
  - `date_du_plan(chemin: str) -> Optional[date]` → préfixe `AAAA-MM-JJ` du nom de fichier.
  - `fusionner_plans(plans: list[tuple[str, str]]) -> dict[str, str]` → par chemin, la version au plus de cases cochées.
  - `est_tache(issue: dict) -> bool` ; `cerveaux_de(issue: dict) -> list[str]` (ids triés, ex. `["04","06"]`).
  - `construire(sources: dict, maintenant: datetime) -> dict` → corps de `/data.json` sans `maj`/`erreur` :
    ```
    sources = {"membres": [{"prenom","github","cerveau"}], "issues": [gh issue list --json number,title,state,stateReason,assignees,labels,createdAt],
               "prs": [gh pr list --json number,state,mergedAt], "retards": {"<branche>": int}, "plans": [("<chemin>", "<texte>")]}
    retour  = {"global": int|None, "compte": {"finies","en_cours","libres"},
               "cerveaux": [{"id","nom","pct": int|None,"resp": str|None,"etat": "actif"|"fini"|"personne"|"vide","actifs": [prénoms]}] (8, ordre 00→07),
               "taches": [{"num","titre","qui": [prénoms],"cerveau": "0N","pct": int,"etapes": [≤ 3 textes]}]}
    ```
  - Règles : % d'une tâche = 100 si fermée `COMPLETED` (ou `stateReason` vide), sinon cochées/total de tous ses plans réunis (plans triés par chemin), sinon 0. `global` et `pct` d'un cerveau = moyenne, arrondie à l'entier supérieur à partir de ,5 (`int(x + 0.5)`), `None` sans tâche. `cerveau` d'une tâche = premier de `cerveaux_de`. `qui` = prénom du profil dont `github:` = login, sinon le login. `taches` = ouvertes seulement : assignées d'abord, puis libres, chacun trié par (`cerveau`, `num`). `etat` : `vide` sans tâche ; `fini` si toutes fermées ; `personne` si des ouvertes et aucune assignée ; sinon `actif` (`actifs` = prénoms assignés aux ouvertes, ordre d'apparition, sans doublon). MÈRE : `pct` = `global`, `etat` = `vide` sans tâche sinon `actif`, `actifs` = `[]`.

- [ ] **Step 1: Tests** — `scripts/ecran/test_ecran.py`, `unittest`, import par `sys.path.insert(0, os.path.dirname(__file__))`. Helper `iss(n, labels, state="OPEN", reason="", who=(), title="t", created="2026-12-03T17:00:00Z")`. `T = datetime(2026,12,4,1,0,tzinfo=timezone(timedelta(hours=1)))`. Classe `TestCalcul` :
  - `test_etapes_ignore_le_code` : `etapes("- [x] a\n- [ ] b\n```\n- [ ] code\n```\n  - [X] c\n") == (2, 3, ["b"])`
  - `test_issue_du_plan` : `"# T\n\nIssue: #12\n"` → `12` ; `"**Issue:** #5"` → `5` ; sans ligne → `None` ; `"\n"*25 + "Issue: #3"` → `None`.
  - `test_date_du_plan` : `"docs/superpowers/plans/2026-12-03-7-x.md"` → `date(2026,12,3)` ; `"plans/x.md"` → `None`.
  - `test_fusion_garde_la_plus_cochee` : `[("p.md","- [ ] a\n- [ ] b"), ("p.md","- [x] a\n- [ ] b")]` → `{"p.md": "- [x] a\n- [ ] b"}`.
  - `test_est_tache` : `pole:front` ouverte → True ; `defi:eco` → True ; `sujet` → False ; sans label → False ; titre « Idée plus tard » → False ; fermée `NOT_PLANNED` → False.
  - `test_defi_compte_dans_06_et_son_pole` : `cerveaux_de(iss(1, ["pole:back","defi:eco"])) == ["04","06"]`.
  - `test_avancement` : #1 `pole:front` fermée `COMPLETED` ; #2 `pole:front` ouverte, assignée `lea99`, plan `Issue: #2` à 1/4 ; #3 `pole:back` ouverte libre → `global == 42`, cerveau `03` `pct == 63`, `04` `pct == 0`, `compte == {"finies":1,"en_cours":1,"libres":1}`, tâche #2 `pct == 25` et `etapes` = les 3 premières non cochées.
  - `test_deux_plans_meme_issue` : `a.md` 1/2 et `b.md` 1/2 sur `Issue: #2` → `pct == 50`, `etapes` = non cochée de `a.md` puis de `b.md`.
  - `test_login_sans_profil` : #2 assignée `inconnu42`, aucun profil → `qui == ["inconnu42"]`.
  - `test_ordre_taches` : libre #1 `pole:back`, assignée #5 `pole:front` → nums `[5, 1]`.
  - `test_etats_et_responsables` : profil Léa `03_CERVEAU_FRONT`, Raji `00_CERVEAU_MERE` → `03.resp == "Léa"`, `00.resp == "Raji"` ; `02` toutes fermées → `fini` ; `05` ouverte libre → `personne` ; `03` ouverte assignée Léa → `actif`, `actifs == ["Léa"]` ; `07` sans tâche → `vide`, `pct is None`.
  - `test_aucune_tache` : sources vides → `global is None`, 8 cerveaux `etat == "vide"`, `taches == []`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → `ModuleNotFoundError: calcul`.
- [ ] **Step 3: Implémenter** `scripts/ecran/calcul.py` selon les signatures et règles ci-dessus.
- [ ] **Step 4: GREEN** — `python3 -m unittest scripts/ecran/test_ecran.py` → `OK`.
- [ ] **Step 5: Commit** — `git add scripts/ecran/ && git commit -m "feat(ecran): progress model from issues and superpowers plans"`

### Task 4: `calcul.py` — alertes

**Files:**
- Modify: `scripts/ecran/calcul.py`, `scripts/ecran/test_ecran.py`

**Interfaces:**
- Consumes: Task 3 (`est_tache`, `fusionner_plans`, `issue_du_plan`, `date_du_plan`, `CERVEAUX`, profils).
- Produces: constantes `PARIS = timezone(timedelta(hours=1))`, `DEBUT`, `FIN`, `JALON_TACHES` (03/12 17h15), `JALON_MAQUETTE` (18h), `JALON_EN_LIGNE` (20h), `GEL` (04/12 3h), `GEL_FINAL` (7h45), toutes en `datetime` à `PARIS` ; `alertes(sources: dict, maintenant: datetime) -> list[str]` ; `construire` ajoute la clé `"alertes": alertes(sources, maintenant)`.
- Textes exacts, dans cet ordre :
  1. à partir de 17h15 : `"1 tâche libre : #18"` / `"2 tâches libres : #18, #21"` (nums croissants)
  2. à partir de 17h15, par profil sans tâche ouverte assignée : `"Yanis : aucune tâche en cours"`
  3. toujours, par cerveau 00 à 07 : `"cerveau 07 PITCH sans responsable"` ; `"cerveau 03 FRONT revendiqué par Léa et Tom"`
  4. `retards > 10` : `"branche malik : 12 commits de retard sur main"`
  5. à partir de 18h, tâche ouverte `pole:design` dont le titre contient « maquette » : `"Maquette pas finie (jalon 18h)"`
  6. à partir de 20h, tâche ouverte `pole:infra` avec « mise en ligne » : `"Mise en ligne pas finie (jalon 20h)"`
  7. tâche créée à partir de 3h : `"#24 créée après le gel de 3h"`
  8. de 6h01 à 8h01, PR ouvertes : `"1 PR ouverte à moins de 2 h de la fin"` / `"3 PR ouvertes à moins de 2 h de la fin"`
  9. PR fusionnée à partir de 7h45 : `"PR #30 fusionnée après le gel de 7h45"`
  10. plan fusionné sans `Issue:` dont la date est absente ou ≥ 2026-12-03 : `"plan sans « Issue: » : 2026-12-03-x.md"` (nom de fichier seul)

- [ ] **Step 1: Tests** — classe `TestAlertes`, une méthode par texte ci-dessus avec la plus petite source qui le déclenche, et un `maintenant` imposé : `test_taches_libres`, `test_membre_sans_tache`, `test_responsables` (absent + doublon), `test_branche_en_retard` (11 → alerte, 10 → rien), `test_maquette_apres_18h` (17h59 → rien, 18h00 → alerte), `test_mise_en_ligne_apres_20h`, `test_tache_apres_gel`, `test_pr_ouvertes_fin` (5h59 → rien, 6h30 → alerte), `test_fusion_apres_gel_final`, `test_plan_sans_issue` (2026-11-24 → rien, 2026-12-03 → alerte), `test_rien_avant_17h15` (17h00, une tâche libre et un profil sans tâche → ni 1 ni 2), `test_construire_contient_les_alertes`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → échecs `TestAlertes`.
- [ ] **Step 3: Implémenter** `alertes()` et la clé dans `construire()`.
- [ ] **Step 4: GREEN** — `python3 -m unittest scripts/ecran/test_ecran.py` → `OK`.
- [ ] **Step 5: Commit** — `git commit -am "feat(ecran): point alerts with night milestones"`

### Task 5: `serveur.py` — collecte, cache, HTTP, démo

**Files:**
- Create: `scripts/ecran/serveur.py`, `scripts/ecran/demo.json`
- Modify: `scripts/ecran/test_ecran.py`

**Interfaces:**
- Consumes: `calcul.construire(sources, maintenant)`, `calcul.PARIS`.
- Produces :
  - `branches_distantes(sortie: str) -> list[str]` : sortie de `git for-each-ref --format=%(refname:short) refs/remotes/origin` → noms sans `origin/`, sans `HEAD` ni `origin` nu.
  - `collecter(repo: str) -> dict` : `sources` de la Task 3, via `subprocess.run(..., cwd=repo, timeout=20, check=True, capture_output=True, text=True)` : `git fetch -q origin` ; profils (`git ls-tree --name-only origin/main equipe/` puis `git show origin/main:<f>`, hors `.gitkeep`) ; `gh issue list --state all --limit 300 --json number,title,state,stateReason,assignees,labels,createdAt` ; `gh pr list --state all --limit 100 --json number,state,mergedAt` ; pour chaque branche ≠ `main`, `git rev-list --count origin/<b>..origin/main` ; pour chaque branche (main comprise), `git ls-tree --name-only origin/<b> docs/superpowers/plans/` (fichiers `.md`) puis `git show origin/<b>:<chemin>`.
  - `cache_initial(maintenant: datetime) -> dict` = `construire(sources vides) | {"maj": None, "erreur": "première collecte en cours"}`.
  - `rafraichir(cache: dict, collecteur: Callable[[], dict], maintenant: datetime) -> None` : succès → `cache.update(construire(...), maj=maintenant.isoformat(timespec="seconds"), erreur=None)` ; exception → seul `cache["erreur"] = str(e)` change.
  - `creer_serveur(port: int, cache: dict, page: str) -> ThreadingHTTPServer` sur `("127.0.0.1", port)` : `GET /` → `page` (fichier), `text/html; charset=utf-8` ; `GET /data.json` → `json.dumps(cache, ensure_ascii=False)`, `application/json; charset=utf-8`, `Cache-Control: no-store` ; sinon 404. Pas de log par requête.
  - `main(argv: list[str]) -> None` : `--port` (8765), `--demo` ; fil de fond qui rafraîchit toutes les 30 s (`--demo` : le collecteur relit `demo.json`, qui est déjà au format de retour de `construire` sans `maj`/`erreur` : le fil fait `cache.update(json, maj=maintenant, erreur=None)`) ; affiche l'URL, `webbrowser.open`, `serve_forever`. Repo = dossier parent de `scripts/`.
  - `demo.json` : données de la maquette (prénoms fictifs, global 46, 8 cerveaux, 3 alertes) avec **12 tâches** (9 assignées dont certaines à 3 étapes, 3 libres) pour tester le défilement.

- [ ] **Step 1: Tests** — classe `TestServeur` :
  - `test_branches_distantes` : `"origin\norigin/HEAD\norigin/main\norigin/lea\norigin/lea/fix\n"` → `["main", "lea", "lea/fix"]`.
  - `test_cache_initial` : `maj is None`, `global is None`, 8 cerveaux.
  - `test_rafraichir_succes` : collecteur → sources vides ; `maj == "2026-12-04T01:00:00+01:00"`, `erreur is None`.
  - `test_rafraichir_echec_garde_les_donnees` : cache `{"global": 40, "maj": "X", "erreur": None}`, collecteur qui lève `RuntimeError("hors ligne")` → `global == 40`, `maj == "X"`, `erreur == "hors ligne"`.
  - `test_serveur_sert_json_et_page` : `creer_serveur(0, {"global": 7}, <fichier temporaire "<p>ok</p>">)` dans un fil ; `urlopen` `/data.json` → `{"global": 7}` ; `/` → 200 et contient `ok` ; `/x` → `HTTPError` 404 ; `server_address[0] == "127.0.0.1"` ; `shutdown()` à la fin.
  - `test_demo_json_valide` : `demo.json` se charge, 12 `taches`, 8 `cerveaux`, clés `global`, `compte`, `alertes`.
- [ ] **Step 2: RED** — `python3 -m unittest scripts/ecran/test_ecran.py` → `ModuleNotFoundError: serveur`.
- [ ] **Step 3: Implémenter** `serveur.py` et `demo.json`.
- [ ] **Step 4: GREEN** — `python3 -m unittest scripts/ecran/test_ecran.py` → `OK`.
- [ ] **Step 5: Fumée** — `python3 scripts/ecran/serveur.py --demo --port 8799 &` puis `sleep 1; curl -s 127.0.0.1:8799/data.json | python3 -m json.tool | head -5` → JSON avec `"global": 46` ; `kill %1`.
- [ ] **Step 6: Commit** — `git add scripts/ecran/ && git commit -m "feat(ecran): local server with background collection and demo mode"`

### Task 6: `index.html` — la page plein écran

**Files:**
- Create: `scripts/ecran/index.html`

**Interfaces:**
- Consumes: `/data.json` (`global`, `compte`, `cerveaux`, `taches`, `alertes`, `maj`, `erreur`).

- [ ] **Step 1: Page** — reprendre la maquette `docs/superpowers/specs/2026-12-01-ecran-geant-maquette.dc.html` en HTML/CSS/JS ordinaire : mêmes blocs, tailles, couleurs, polices (lien Google Fonts ; `/* shortcut: hors ligne au premier chargement → polices système, sans effet sur la lecture */`), 1920×1080 mis à l'échelle de la fenêtre (`transform: scale(min(innerWidth/1920, innerHeight/1080))`, centré, recalculé à `resize`). Le gabarit `{{…}}` / `<sc-for>` est remplacé par du rendu JS : `createElement` + `textContent`, jamais `innerHTML` avec des données.
  - **Horloge** : constantes `DEBUT`, `FIN` et les 7 jalons en ISO `+01:00` (Global Constraints) ; tick à la seconde. Avant `DEBUT` : libellé « DÉBUT DANS » + compte à rebours, barre vide. Entre : « TEMPS RESTANT », barre et trait « maintenant » à `(t − DEBUT)/(FIN − DEBUT)`, jalons passés grisés, prochain en orange, ligne « Prochain jalon : <h>, <quoi> · dans HH:MM:SS » et « écoulé HH:MM:SS ». Après `FIN` : « Terminé », barre pleine. Paramètre d'URL `?horloge=<ISO>` : décale l'horloge sur cet instant (vérification seulement).
  - **Données** : `fetch('/data.json', {cache: 'no-store'})` au chargement puis toutes les 10 s ; échec → on garde les dernières.
  - **Fraîcheur** : `maj` nul → badge orange « en attente de la première collecte » ; `maj` plus vieux que 120 s → « Données figées depuis HH:MM » (+ `erreur` si présente) ; sinon « maj il y a N s ».
  - **% global** : `null` → « — » et barre vide ; compte « N finies · N en cours · N libres » dans l'en-tête de la to-do.
  - **Alertes** : aucune → bandeau vert « RAS » (fond `#0E2A24`, texte `#2DD4BF`) ; sinon les 4 premières puces + « +N autres ».
  - **Graphe** : positions de la maquette (MÈRE `cx 476, cy 70, d 130` ; 01→07 `cy 320, d 112`, `cx` 68, 204, 340, 476, 612, 748, 884), barre, traits et chevrons identiques. `pct` nul → « — », remplissage 0. Ligne d'état : `actif` → `actifs.join(", ")` ; `fini` → « fini » vert, contour vert ; `personne` → « personne dessus » orange, contour orange ; `vide` → « aucune tâche » gris.
  - **To-do** : tâches assignées (`qui` non vide), puis titre « LIBRES » et les libres ; chaque ligne : `#num`, titre, `qui.join(", ")`, mini-barre, `pct %`, puis ses `etapes`. Si la liste dépasse son cadre : défilement de 1 px toutes les 50 ms, pause 3 s en bas, retour en haut.
- [ ] **Step 2: Vérifier en démo** — `python3 scripts/ecran/serveur.py --demo`, plein écran. Contrôler : ressemble à la maquette ; la to-do de 12 tâches défile ; `?horloge=2026-12-03T15:00:00%2B01:00` → « DÉBUT DANS 01:39:00 » ; `?horloge=2026-12-04T01:19:48%2B01:00` → « 06:41:12 », prochain jalon « 3h, gel des fonctions · dans 01:40:12 » ; `?horloge=2026-12-04T09:00:00%2B01:00` → « Terminé » ; arrêter le serveur 2 min → badge orange, la page garde ses données ; aucune erreur dans la console du navigateur.
- [ ] **Step 3: Commit** — `git add scripts/ecran/index.html && git commit -m "feat(ecran): full-screen page from the validated mockup"`

### Task 7: `/tache commencer`, règles et PLAYBOOK

**Files:**
- Modify: `.claude/skills/tache/SKILL.md`, `CLAUDE.md`, `PLAYBOOK.md`

**Interfaces:**
- Consumes: le hook (Task 2) pousse le mini-plan écrit ici.

- [ ] **Step 1: `/tache`** — `description:` mentionne « commencer une tâche (mini-plan) ». Le menu AskUserQuestion devient : créer · prendre · commencer · mes tâches · libres · finir. *Prendre* se termine par « Tu la commences ? » (oui → *Commencer*). *Mes tâches* se termine par « Laquelle tu commences ? ». Nouvelle section, texte de la spec § 6.8 :

```markdown
## Commencer
Avant de coder une tâche. Si un fichier de `docs/superpowers/plans/` contient `Issue: #<n>`, montre-le et arrête-toi.
Sinon lis l'issue (`gh issue view <n>`) et écris `docs/superpowers/plans/<AAAA-MM-JJ>-<n>-<slug du titre>.md` :
titre de l'issue en `#`, ligne vide, `Issue: #<n>`, ligne vide, puis 3 à 8 étapes `- [ ] <verbe + résultat, 10 à 20 min>`, la dernière toujours `- [ ] Livrer : /sync livrer`.
Pas de spec ni de relecture : c'est une check-list. Le hook la pousse, elle apparaît sur l'écran géant.
Chaque étape finie : coche sa case (`- [x]`) tout de suite.
Un vrai plan superpowers (`writing-plans`) pour cette tâche réécrit ce même fichier, avec la même ligne `Issue:`.
```

- [ ] **Step 2: `CLAUDE.md`** — à la fin de « Règles d'équipe », règles **8** et **9** = les deux règles de la spec § 6.10, texte exact (en fin de liste : aucune renumérotation, la « règle 5 » citée ailleurs reste juste).
- [ ] **Step 3: `PLAYBOOK.md`** — tableau « Avant la nuit », ligne J-0 : ajouter « Raji : `/setup` fait, `bash scripts/test-plan-push.sh` vert ». Tableau « Pendant la nuit », avant 16h39 : `| **16h30** | écran géant allumé | Raji | caffeinate -d python3 scripts/ecran/serveur.py |`. Ligne 17h15 : commande `/tache` *mes tâches* puis *commencer*.
- [ ] **Step 4: Vérifier** — `bash scripts/check.sh` → `OK : garde-fou passé` (frontmatter de `/tache`, liens).
- [ ] **Step 5: Commit** — `git add .claude/skills/tache/SKILL.md CLAUDE.md PLAYBOOK.md && git commit -m "feat(tache): start action writes a mini-plan; plan rules and big-screen launch"`

### Task 8: Vérification de bout en bout sur le vrai repo

**Files:** aucun (sauf le plan de test, supprimé à la fin).

- [ ] **Step 1: Suites** — `bash scripts/test-check.sh && bash scripts/test-branche.sh && bash scripts/test-plan-push.sh && python3 -m unittest scripts/ecran/test_ecran.py` → tout vert.
- [ ] **Step 2: Prérequis** — `/setup` fait pour Raji : `git ls-remote origin refs/heads/rajirahoui` renvoie une ligne ; `git config core.hooksPath` = `.githooks`.
- [ ] **Step 3: Écran réel** — `caffeinate -d python3 scripts/ecran/serveur.py` : page ouverte, 8 cerveaux, alertes de responsables cohérentes avec `equipe/`.
- [ ] **Step 4: Parcours** — créer une issue « Test écran » avec `pole:infra`, se l'assigner ; `/tache` *commencer* → en moins d'une minute, la tâche et ses étapes apparaissent ; cocher une étape → le % bouge ; fermer l'issue en « not planned » (`gh issue close <n> --reason "not planned"`) → elle sort du %.
- [ ] **Step 5: Hors ligne** — couper le Wi-Fi 3 min → badge orange, rien ne plante ; le rallumer → badge vert au rafraîchissement suivant.
- [ ] **Step 6: Nettoyer** — supprimer le mini-plan de test (`git rm` + commit), puis `/sync` *livrer* la branche avec tout le travail.
