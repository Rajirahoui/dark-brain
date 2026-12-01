# Écran géant — design

> Spec · 2026-12-01 · Dark Brain, Nuit de l'Info 2026 (EPSI Lille). Décidé avec Raji en brainstorming.

## 1. Intention

Pendant la Nuit (jeudi 3 décembre 16h39 → vendredi 4 décembre 8h01), le PC de Raji est branché sur l'écran géant de la salle. L'écran montre en direct où en est le projet, pour que les 8 membres **suivent l'avancée et s'organisent seuls**, sans demander à Raji ni lancer `/point`.

Quatre blocs demandés, plus un bandeau d'alertes :

1. **Graphe des cerveaux** en direct.
2. **To-do** : les tâches (issues) et, dessous, les étapes de leur plan superpowers, en direct.
3. **% d'avancement** de tout le projet.
4. **Chrono** de 16h39 à 8h01, avec les jalons.
5. **Alertes** de `/point` (ajout validé).

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Lisible à 5 m : gros chiffres, peu de texte, contraste fort.
- Tout sur un seul écran, sans rotation ni clic.
- Une case cochée dans un plan apparaît sur l'écran en moins d'une minute.
- Presque aucun geste en plus pour les membres : `/tache` *commencer* avant une tâche, et cocher l'étape finie (Claude fait les deux).

**Non-objectifs** : interaction sur l'écran (clic, édition de tâche), accès depuis d'autres PC, mise en ligne publique, vue mobile, historique ou courbes dans le temps, son, notifications.

**Anti-objectifs** (échec même si « ça marche ») :
- L'écran affiche des données figées comme si elles étaient fraîches.
- Le hook casse la session d'un membre, pousse sur `main`, force-pousse, ou commite autre chose que le plan.
- La page est joignable depuis le réseau de l'école.
- Un secret ou un extrait de `rag/` finit dans le code (repo public).

## 3. Contraintes

- Tourne sur le Mac de Raji (macOS, `python3` 3.14 installé, `gh` connecté, `git` avec `origin` = `Rajirahoui/dark-brain`).
- **Python standard seulement** (aucun `pip install`), compatible Python 3.9+.
- Prêt et testé avant le 3 décembre 16h39.
- Règles d'équipe de `CLAUDE.md` : merge jamais rebase, jamais de force-push, jamais `main`, repo public.
- Le réseau de l'école peut couper : l'écran doit survivre hors ligne.

## 4. Approches envisagées

| Approche | Pour | Contre |
|---|---|---|
| **A. Page locale + mini-serveur Python sur le PC de Raji** ✅ choisie | réutilise `gh` connecté et `git` (pas de jeton, pas de limite d'API), même source que `/point`, marche sans hébergeur | n'existe que sur ce PC ; il faut empêcher la veille |
| B. GitHub Action + GitHub Pages | visible par tous sur leur PC | 1-2 min de retard par déploiement, plus de pièces qui cassent la nuit, une branche de déploiement en marge de « une branche = un membre » |
| C. Page HTML seule + API GraphQL depuis le navigateur | aucun serveur | jeton GitHub à saisir à la main (60 req/h sans jeton), toute la logique de `/point` à réécrire en JS |

Raji a choisi **A**.

## 5. Décisions prises avec Raji

| Sujet | Décision |
|---|---|
| Source de l'avancement | **Issues + plans emboîtés** : une ligne par issue, les étapes de son plan dessous |
| Lien plan ↔ tâche | une ligne `Issue: #n` en tête du plan |
| D'où viennent les plans | **mini-plan auto** écrit par `/tache` quand on commence une tâche ; un vrai plan superpowers reste possible et remplace le mini-plan |
| Sécurité du push auto | **`check.sh` bloque aussi les clés d'API** (motifs connus), pour le hook et pour tous les `/sync` |
| Fraîcheur des plans | **hook de push auto** : dès qu'un plan est modifié, commit de ce seul fichier + push sur la branche perso |
| Règle d'équipe ajoutée | « étape de plan finie = case cochée `- [x]` » dans `CLAUDE.md` |
| Graphe | **carte des 8 cerveaux** (Mère + 7), chaque nœud rempli selon l'avancement de ses issues, avec les prénoms actifs |
| Chrono | 16h39 → **8h01**, jalons sur la barre, prochain jalon en gros |
| Mise en page | **tout sur un écran** |
| Extras | **alertes de `/point`** seulement |

## 6. Le design

### 6.1 Fichiers

| Fichier | Rôle |
|---|---|
| `scripts/ecran/serveur.py` | collecte (gh + git) toutes les 30 s, calcule, sert `index.html` et `/data.json` |
| `scripts/ecran/index.html` | la page plein écran (HTML + CSS + JS dans un seul fichier, SVG à la main, aucune librairie) |
| `scripts/ecran/test_ecran.py` | tests `unittest` des fonctions pures du serveur |
| `scripts/plan-push.sh` | hook PostToolUse : commit + push du plan modifié |
| `scripts/test-plan-push.sh` | test du hook dans un repo jetable (même style que `scripts/test-branche.sh`) |
| `.claude/settings.json` | déclare le hook PostToolUse |
| `.claude/skills/tache/SKILL.md` | nouvelle action *commencer* : écrit le mini-plan (§ 6.8) |
| `scripts/check.sh`, `scripts/test-check.sh` | motifs de clés d'API bloqués + leurs tests (§ 6.9) |
| `CLAUDE.md`, `PLAYBOOK.md` | règles plan + case cochée (§ 6.10) ; lancement de l'écran |

Hors de `app/`, qui reste l'appli du jury.

### 6.2 Lancement

```bash
caffeinate -d python3 scripts/ecran/serveur.py   # empêche la veille de l'écran, ouvre le navigateur
```

Écoute sur **`127.0.0.1:8765`** uniquement. Ouvre `http://127.0.0.1:8765` dans le navigateur par défaut ; Raji passe en plein écran (⌃⌘F). Ligne ajoutée au PLAYBOOK : **J-0, 16h30, Raji lance l'écran**.

### 6.3 Collecte (serveur, toutes les 30 s, dans un fil de fond)

Mêmes sources que `/point` :
- `git fetch -q origin` dans le repo de travail de Raji (un échec = on garde les dernières données).
- Membres : `git ls-tree --name-only origin/main equipe/` puis `git show origin/main:<f>` → prénom, `github:`, `cerveau:`.
- Tâches : `gh issue list --state all --limit 300 --json number,title,state,stateReason,assignees,labels,createdAt,closedAt`.
- PR : `gh pr list --state all --limit 100 --json number,title,state,headRefName,author,mergedAt`.
- Retard des branches : pour chaque `origin/*` sauf `main`/`HEAD`, `git rev-list --count <b>..origin/main`.
- Plans : pour chaque branche distante (`main` comprise), `git ls-tree --name-only origin/<b> docs/superpowers/plans/` puis `git show origin/<b>:<plan>`.

Le résultat est gardé en mémoire et servi tel quel à `/data.json` (la page ne déclenche jamais de collecte : plusieurs onglets ne multiplient pas les appels).

### 6.4 Plans : lecture et fusion

- **Étape** = ligne `- [ ]` ou `- [x]` (`X` accepté, indentation acceptée), hors blocs de code ```` ``` ````.
- **Lien** : regex `Issue:\**\s*#(\d+)` dans les 20 premières lignes. Un plan → une issue ; une issue peut avoir plusieurs plans.
- **Même plan sur plusieurs branches** (copie sur `main` après fusion, suite sur la branche perso) : on garde la version qui a le **plus de cases cochées** (les cases ne font que se cocher).
- **Plan sans `Issue:`** : ignoré si la date du nom de fichier est avant le 2026-12-03 (les plans de préparation) ; sinon alerte « plan sans tâche : <fichier> ».

### 6.5 Calcul de l'avancement

Unités = **tâches** = issues qui portent un label `pole:*` ou `defi:*`, **sans** « plus tard » dans le titre, sauf celles fermées en « not planned » (abandonnées). *Choix de Claude :* ce filtre écarte l'issue « Sujet NDLI 2026 », les issues « Accès @pseudo » de `/setup` (sinon comptées finies, % gonflé d'un tiers) et les issues de test. Le même ensemble sert à la to-do et aux alertes.

| Issue | Avancement |
|---|---|
| fermée (completed) | 100 % |
| ouverte avec plan(s) | cases cochées / cases totales, tous ses plans réunis |
| ouverte sans plan | 0 % |

- **% global** = moyenne des unités. Aucune unité (avant `/sujet`) → « — ».
- **% d'un cerveau** = même moyenne sur ses issues : `pole:sujet` → 01, `pole:design` → 02, `pole:front` → 03, `pole:back` → 04, `pole:infra` → 05, n'importe quel `defi:*` → 06, `pole:pitch` → 07. Une issue peut compter dans son pôle **et** dans 06. **00 MÈRE** = % global.

### 6.6 L'écran

```
┌──────────────────────────────────────────────────────────────────────┐
│  ⏱ 11:22:08 restantes      ▓▓▓▓▓▓░|░░|░░░|░░|░       AVANCEMENT 42 % │
│  prochain : 23h appli minimale (dans 1:12:40)          maj il y a 8 s │
├──────────────────────────────────────────────────────────────────────┤
│ ⚠ 2 tâches libres · Tom sans tâche · branche lea-marie 12 commits    │
├──────────────────────────────────┬───────────────────────────────────┤
│            (00 MÈRE 42 %)        │ #3 Écran accueil · Léa      60 %  │
│     01 ▓▓▓ ─ 02 ▓▓░              │    [ ] brancher l'API             │
│              ├ 03 ▓░░  04 ▓▓░    │    [ ] état vide                  │
│     05 ▓▓▓ ─ 06 ░░░ ─ 07 ░░░     │ #5 Route /api/score · Tom    0 %  │
│     (prénoms sous chaque nœud)   │ #7 Mise en ligne · Sam     100 %  │
└──────────────────────────────────┴───────────────────────────────────┘
```

**Bandeau haut** : temps restant (HH:MM:SS) en très gros, barre 16h39 → 8h01 avec un trait par jalon, prochain jalon et son compte à rebours, % global en très gros, fraîcheur (« maj il y a X s »).
- Jalons (repris du PLAYBOOK, en dur dans la page) : 17h15 tâches · 18h maquette · 20h en ligne · 23h appli minimale · 3h gel des fonctions · 7h gate livraison · 7h45 gel final.
- Avant 16h39 : « Début dans HH:MM:SS ». Après 8h01 : « Terminé ».
- Le chrono tourne côté page à la seconde, sur l'horloge du PC (Europe/Paris), sans attendre le serveur.

**Alertes** (bandeau, une puce par alerte, reprises de `/point`) : tâche libre (ouverte, non assignée) · membre sans tâche en cours · cerveau sans responsable ou revendiqué deux fois · branche > 10 commits de retard sur `main` · « Maquette » non fermée après 18h · « Mise en ligne » non fermée après 20h · tâche créée après 3h sans « plus tard » · PR ouvertes à moins de 2 h de la fin · PR fusionnée après 7h45 · plan sans tâche. Aucune alerte → bandeau vert « RAS ».

**Graphe** (gauche) : arbre en peigne, comme le schéma de `CLAUDE.md` : MÈRE en haut (son % = le global), un trait vers une barre horizontale, puis les 7 cerveaux sur une ligne (01 à 07) ; des chevrons entre voisins pour la chaîne 01 → 02 → 03/04 → 05 → 06 → 07 (un simple trait entre 03 et 04, parallèles). Chaque nœud : numéro et % dans un cercle qui se remplit par le bas ; dessous, le nom, « resp. <prénom> » (ligne `cerveau:` des profils) et une ligne d'état : prénoms des membres qui ont une issue ouverte assignée dans ce cerveau ; « fini » (vert, contour vert) si toutes ses tâches sont fermées ; « personne dessus » (orange, contour orange) s'il a des tâches ouvertes mais aucune assignée ; « aucune tâche » (gris) s'il n'en a pas.

**Maquette validée** (Claude Design, 2026-12-01) : copie de référence dans `docs/superpowers/specs/2026-12-01-ecran-geant-maquette.dc.html` (données fictives). Elle fixe la mise en page, les tailles, les couleurs (fond `#0A0C11`, panneaux `#11141B`, bordures `#1E2330`, texte `#ECEEF4`, gris `#9AA3B5`, accent `#5B4BD6`, orange `#F5A524` / `#FFC870`, vert `#2DD4BF`) et les polices (Space Grotesk, Inter, JetBrains Mono).

**To-do** (droite) : issues ouvertes, d'abord celles en cours (assignées) puis les libres, triées par cerveau. Chaque ligne : numéro, titre, prénom(s), %, et dessous les **3 prochaines étapes non cochées** de son plan. Si la liste dépasse la hauteur, défilement automatique lent. Les issues fermées n'apparaissent pas (le % les compte).

**Fraîcheur** : si la dernière collecte réussie date de plus de 2 min, badge orange « données figées depuis HH:MM » ; la page garde les dernières données.

### 6.7 Hook de push auto des plans

`.claude/settings.json` ajoute un hook **PostToolUse** (matcher `Edit|Write|MultiEdit`) → `bash "$CLAUDE_PROJECT_DIR/scripts/plan-push.sh"`. Le script lit le JSON du hook sur stdin (`tool_input.file_path`) et :

1. Sort tout de suite (code 0) si le fichier n'est pas un `docs/superpowers/plans/*.md`. C'est la seule étape synchrone ; *choix de Claude :* tout le reste tourne **en arrière-plan détaché** (`branche.sh --slug` appelle `gh` et `git fetch`, 1 à 3 s), la session n'attend jamais.
2. Sort si HEAD détachée, si la branche est `main`, ou si elle n'est pas la branche du membre (`bash scripts/branche.sh --slug`).
3. Sort si `origin/<branche>` n'existe pas (c'est `/setup` qui publie la branche). Conséquence : chaque membre, Raji compris, doit avoir fait `/setup` pour que ses plans remontent.
4. `git add -- <plan>` puis `git commit -q -m "plan: avancement <nom>" -- <plan>` : **ce seul fichier**, le reste du travail n'est pas touché.
5. `git push -q origin <branche>`, sortie jetée. Le hook `pre-push` lance `check.sh` comme d'habitude (clés d'API comprises, § 6.9). Refus (non fast-forward, check KO, hors ligne) → rien ; le prochain `/sync` règle.
6. Toujours `exit 0`, quoi qu'il arrive.

Un plan tout juste écrit (mini-plan ou `writing-plans`) est donc poussé aussi : il apparaît sur l'écran dès sa création.

### 6.8 Mini-plan : `/tache` *commencer*

`/tache` gagne une action **commencer `<n>`**, proposée juste après *prendre*, et à la fin de *mes tâches* (« laquelle tu commences ? ») : `/sujet` assigne les tâches d'office, donc personne ne passe par *prendre* à 17h15.

1. Si un plan portant `Issue: #<n>` existe déjà dans `docs/superpowers/plans/` (branche courante), on le montre et on s'arrête.
2. Sinon Claude lit l'issue (`gh issue view <n>`) et écrit `docs/superpowers/plans/<AAAA-MM-JJ>-<n>-<slug-du-titre>.md` :
   ```markdown
   # <titre de l'issue>

   Issue: #<n>

   - [ ] <étape 1 : verbe + résultat, 10 à 20 min>
   - [ ] …
   ```
   3 à 8 étapes, la dernière toujours « livrer : `/sync` *livrer* ». Pas de spec, pas de relecture : c'est une check-list.
3. Le hook le pousse ; la tâche apparaît sur l'écran avec ses étapes.

Un vrai plan superpowers (`writing-plans`) reste possible : il **réécrit le même fichier** (même chemin, même ligne `Issue:`), sinon les deux plans compteraient ensemble.

### 6.9 `check.sh` : clés d'API

`scripts/check.sh` bloque en plus les motifs de secrets courants dans les fichiers suivis (hors `rag/`) : `sk-[A-Za-z0-9_-]{20,}` (OpenAI/Anthropic), `ghp_` / `github_pat_` (GitHub), `AKIA[0-9A-Z]{16}` (AWS), `AIza[0-9A-Za-z_-]{35}` (Google), `xox[baprs]-` (Slack), `-----BEGIN [A-Z ]*PRIVATE KEY-----`. Même sortie que pour les téléphones et e-mails (fichier + ligne). Tests ajoutés dans `scripts/test-check.sh` (une clé factice par motif bloquée, un texte ordinaire qui passe). Les extraits de `rag/` restent à surveiller par chacun (règle 5 inchangée).

### 6.10 Règles ajoutées à `CLAUDE.md`

Dans les règles d'équipe :
- « Avant de coder une tâche, elle a un plan : `/tache` *commencer* écrit son mini-plan (`Issue: #<n>` + étapes). Un plan superpowers réécrit ce même fichier. »
- « Étape de plan finie = case cochée `- [x]` dans le fichier, tout de suite. Le hook la pousse : c'est ce que lit l'écran géant. »

Et la règle 5 mentionne que `check.sh` bloque aussi les clés d'API courantes.

### 6.11 Tests

- `scripts/ecran/test_ecran.py` (lancé par `python3 -m unittest scripts/ecran/test_ecran.py`) : lecture des cases (code fences ignorés, `X`), lien `Issue:`, fusion multi-branches, calcul des % (fermée, not planned, « plus tard », sans plan, pôle + défi), chaque alerte avec une heure « maintenant » imposée, jalon suivant et états avant/après la Nuit.
- `scripts/test-plan-push.sh` : repo jetable + faux `gh` (comme `test-branche.sh`) : fichier hors plans → pas de commit ; sur `main` → pas de commit ; plan modifié + autre fichier modifié → seul le plan est commité ; branche distante absente → pas de push ; le push arrive sur `origin/<branche>`. Le test attend la fin du travail en arrière-plan (ou l'appelle en mode synchrone via une variable d'environnement réservée aux tests).
- `scripts/test-check.sh` : motifs de clés (§ 6.9).
- Vérification à la main sur le vrai repo avant le 3/12, **après `/setup` de Raji** : écran ouvert, une issue de test avec `pole:infra` créée, `/tache` *commencer* dessus → mini-plan visible en < 1 min, une case cochée → % qui bouge, issue fermée en « not planned » → disparaît du % ; Wi-Fi coupé → badge orange, rien ne casse.

## 7. Laissé au constructeur

- Couleurs, typographie et animations, dans l'esprit « Dark Brain » (fond sombre, contraste fort, lisible à 5 m).
- Le découpage interne de `serveur.py` (fonctions pures testables séparées des appels `gh`/`git`).
- Le port en argument optionnel (`--port`).
- Le texte exact des alertes, des messages de commit du hook et de la ligne du PLAYBOOK.
