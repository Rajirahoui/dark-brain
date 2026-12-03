---
name: setup
description: Installe Dark Brain sur ce PC pour un membre de l'équipe Nuit de l'Info - vérifie Git et gh, crée le profil, demande ou accepte l'accès, branche le corpus rag/, clone l'appli dans app/, crée la branche perso, puis propose et assigne ses tâches (réparties sur 8). À lancer une fois après le clone, relançable sans casse.
---

# /setup — installer Dark Brain

Tu installes Dark Brain pour la personne devant ce PC. Suis les étapes **dans l'ordre**. Chaque étape vérifie d'abord si elle est déjà faite : si oui, dis « déjà fait » en une ligne et passe à la suivante. Ne saute jamais une étape, ne fais rien qu'elle ne demande pas.

Pose les questions avec AskUserQuestion (choix à cocher) dès que c'est possible. Parle simplement, en français, phrases courtes.

**Repo public :** n'écris jamais de téléphone, d'e-mail ou d'adresse perso dans un fichier, une issue ou une PR.

## 0. Bon dossier

`git remote get-url origin` doit contenir `Rajirahoui/dark-brain`. Sinon : « Ouvre Claude Code dans le dossier dark-brain cloné (voir README) », et arrête-toi.

## 1. Outils

Lance `git --version`, `gh --version`, `gh auth status`.
- Git manque : macOS `xcode-select --install`, Windows https://git-scm.com/download/win.
- gh manque : macOS `brew install gh`, Windows `winget install --id GitHub.cli` (puis rouvrir le terminal).
- gh pas connecté : `gh auth login` (GitHub.com, HTTPS, navigateur).

S'il manque quelque chose, donne la commande pour son OS, dis « relance /setup après », et **arrête-toi**.

**Skills Matt Pocock** (non bloquant) : si le skill `tdd` n'est pas dans tes skills disponibles (seul test fiable : `grill-me` et `retro` ne s'y affichent jamais, `code-review` existe aussi sans le plugin), le plugin n'est pas installé ; la personne peut aussi vérifier avec `/plugin`. Donne : `/plugin marketplace add mattpocock/skills` puis `/plugin install mattpocock-skills@mattpocock`, puis redémarrer Claude Code. Continue sans attendre.

## 2. Qui est là

- Pseudo : `gh api user --jq .login`. Ne le demande pas.
- Profil existant : `git fetch -q origin`, puis `git ls-tree --name-only origin/main equipe/` (renvoie des chemins complets `equipe/<f>.md` ; ignore `.gitkeep`). Pour chaque chemin, `git show origin/main:<chemin>` : cherche celui dont la ligne `github:` vaut ce pseudo.
  - Trouvé : montre-le, demande « Garder ce profil ? » (oui / le modifier). Si oui, garde le prénom et le slug de ce fichier, note **profil conservé**, et passe à l'étape 4. S'il n'a pas de ligne `cerveau:`, pose seulement la question 6 de l'étape 3 et note **profil complété**.

## 3. Questions

Demande, avec AskUserQuestion :
1. **Prénom** : propose le premier mot de `gh api user --jq .name` (« C'est bien Léa-Marie ? » oui / autre via « Other »). Il sert au profil, pas au nom de branche.
2. **Pôle principal** : front · back · design · infra · pitch · polyvalent.
3. **Promo** : B1 · B2 · B3 · M1 · M2 (via « Other » si besoin).
4. **Points forts** (plusieurs choix) : HTML/CSS · JavaScript/TypeScript · framework front (React, Vue…) · back (Node, Python, PHP, Java…) · bases de données · réseau/infra/déploiement · UI/UX · présentation/pitch.
5. **Inscription faite ?** formulaire de l'école + site nuitdelinfo.com (site EPSI Lille) : les deux · un seul · aucune.
6. **Quel cerveau tiens-tu ?** Chaque membre en tient un (voir `00_CERVEAU_MERE/02_Equipe.md`).
   - Pseudo `Rajirahoui` → `00_CERVEAU_MERE` d'office, ne demande pas.
   - Cerveaux : `01_CERVEAU_SUJET` · `02_CERVEAU_DESIGN` · `03_CERVEAU_FRONT` · `04_CERVEAU_BACK` · `05_CERVEAU_INFRA` · `06_CERVEAU_DEFIS` · `07_CERVEAU_PITCH`.
   - **Libres** = ceux qu'aucun autre profil de `origin/main` ne porte dans sa ligne `cerveau:`. Ne propose jamais un cerveau pris.
   - Propose d'abord jusqu'à 3 cerveaux libres qui collent au pôle (front → 03, back → 04, design → 02, infra → 05, pitch → 07, polyvalent → 01 puis 06) + « un autre ». Si « un autre » : deuxième question avec les autres libres.
   - Aucun libre (plus de 8 membres) → `cerveau: renfort`.

**Slug** (nom de branche et de fichier) : **ne le demande pas**, `bash scripts/branche.sh --slug` le calcule seul. Profil existant → son nom ; sinon le prénom du compte GitHub, sinon le pseudo ; minuscules, sans accent, hors `a-z0-9` → `-`, 40 caractères au plus ; nom réservé ou déjà pris par un autre → suffixe `-<pseudo>`. Annonce-le en une ligne (« ta branche sera `lea-marie` »).

## 4. Accès

1. **Invitations en attente, toujours en premier** (les deux repos, même si l'accès à dark-brain est déjà là) :
   `gh api user/repository_invitations --jq '.[] | select(.repository.full_name | test("^Rajirahoui/(dark-brain|benoit-ferrere-rag|Nuit-de-l-info-2026)$")) | "\(.id) \(.repository.full_name)"'`
   S'il y en a : demande « J'accepte les invitations de Raji ? ». Si oui, pour chaque id : `gh api -X PATCH user/repository_invitations/<id>`.
2. `gh api repos/Rajirahoui/dark-brain --jq .permissions.push` = `true` → étape 5.
3. Sinon, **demande d'accès sans doublon**. Cherche les tiennes, ouvertes ou fermées :
   `gh issue list -R Rajirahoui/dark-brain --state all --author @me --search "Accès in:title" --json number,state`
   - une ouverte → rien à créer ;
   - seulement des fermées → `gh issue comment <n> -R Rajirahoui/dark-brain --body "Toujours pas d'accès (relancé par /setup)."` ;
   - aucune → `gh issue create -R Rajirahoui/dark-brain --title "Accès @<pseudo>" --body "Demande envoyée par /setup."` (pas de label : GitHub les ignore pour un non-membre).

   Dis : « Demande envoyée à Raji. Relance /setup quand tu as l'invitation (mail GitHub). » et **arrête-toi** (garde les réponses en tête si la personne relance dans cette session).

## 5. Corpus et garde-fou

`gh auth setup-git`, puis `git config core.hooksPath .githooks` (le garde-fou tourne à chaque push), puis `git submodule update --init rag`.
Échec du sous-module alors que l'accès à dark-brain est là → c'est l'accès au corpus qui manque : refais 4.1 (invitation corpus en attente ?) ; toujours rien → 4.3 (demande à Raji, sans doublon). Dis « corpus pas encore accessible » et arrête-toi.

**Appli dans `app/`** (repo `Rajirahoui/Nuit-de-l-info-2026`, ignoré par dark-brain) :
- `gh api repos/Rajirahoui/Nuit-de-l-info-2026 --jq .permissions.push` ≠ `true` → refais 4.1 (invitation appli en attente ?) ; toujours rien → 4.3. Dis « accès à l'appli pas encore là » et arrête-toi.
- `app/.git` absent → `rmdir app 2>/dev/null; gh repo clone Rajirahoui/Nuit-de-l-info-2026 app` (un repo encore vide se clone quand même). `app/` existe et n'est pas un dépôt git → montre son contenu, ne supprime rien, demande quoi faire.
- `git -C app config core.hooksPath "$PWD/.githooks"` (chemin absolu : le même garde-fou protège l'appli).

## 6. Branche

En général c'est déjà fait : `scripts/branche.sh` tourne seul à chaque ouverture de Claude Code dans ce dossier (hook `SessionStart` de `.claude/settings.json`) et place chacun sur sa branche, en la créant depuis `main` si besoin.
- Lance `bash scripts/branche.sh` et lis sa ligne.
- « travail non commité » → aide à commiter (sur la bonne branche) ou à mettre de côté (`git stash`), puis relance-le. Ne force jamais.
- Branche distante qui existe déjà → après le script, `git pull --no-rebase -q`.

**Même branche dans `app/`** (slug identique) : `git -C app fetch -q origin`, puis :
- `app/` a du travail non commité → ne bouge pas, dis-le.
- déjà sur `<slug>` → rien.
- `origin/<slug>` existe → `git -C app switch <slug>`.
- sinon `origin/main` existe → `git -C app switch -c <slug> origin/main` puis `git -C app push -u origin <slug>`.
- sinon (repo appli encore vide, avant la mise en ligne #5) → « ta branche appli sera créée par ton premier /sync, une fois main en place ».

## 7. Profil

**Profil conservé à l'étape 2** → ne réécris rien, passe à l'étape 8. **Profil complété** → ajoute seulement la ligne `cerveau:`.

Sinon, écris `equipe/<slug>.md` :

```markdown
---
prenom: <Prénom>
github: <pseudo>
cerveau: <00_CERVEAU_MERE|01_CERVEAU_SUJET|…|07_CERVEAU_PITCH|renfort>
pole: <front|back|design|infra|pitch|polyvalent>
promo: <B1…M2>
forces: [<point fort>, <point fort>]
os: <macos|windows|linux>
inscrit: <oui|partiel|non>
---
```

**Cerveau toujours libre ?** Juste avant le commit : `git fetch -q origin`, refais le test « libres » de la question 6 (la liste a pu changer pendant que tu attendais l'accès). Pris entre-temps → redemande parmi les libres.

Puis `bash scripts/check.sh` (doit afficher « OK »).

- **Profil absent de `origin/main`** (premier setup) : `git add equipe/<slug>.md`, commit `équipe : profil <slug>`, `git push -u origin <slug>`. PR ouverte pour `<slug>` (`gh pr list --head <slug> --base main --state open --json number`) → réutilise-la ; sinon `gh pr create --base main --head <slug> --title "équipe : profil <slug>" --body "Profil créé par /setup."`. Puis `gh pr merge <n> --merge` (**sans** `--delete-branch`). À ce moment la branche ne contient que le profil : la fusion est sans risque.
- **Profil déjà sur `origin/main`** : si ta branche n'a **aucun** commit absent de `main` (`git rev-list --count origin/main..HEAD` = 0 avant ton commit), fais comme au premier setup (commit, push, PR, fusion) : le cerveau est réservé tout de suite. Sinon ne crée **aucune** PR (la branche contient du travail en cours) : commit sur la branche, et dis « Ton profil partira avec ta prochaine livraison (/sync livrer) ; préviens Raji du cerveau choisi pour qu'il ne soit pas pris. »

## 8. Tes tâches

Répartition sur **8 membres** : `python3 scripts/repartition.py --json`. Il lit les profils (le tien compris) et les tâches libres, puis calcule :
- quota = (libres + les tiennes) ÷ places restantes sur 8, moins les tiennes ;
- autant de 🟢 au plus, à parts égales ;
- choix : cerveau tenu > pôle > forces, 🟢 d'abord, chaînes de dépendances chez la même personne ;
- les jalons (mise en ligne, maquette) vont au responsable de leur cerveau s'il existe, la tâche « propriétaire du repo » à Raji.

- `taches` vide et `quota` 0 → « tu as déjà ta part : #… » (`deja`), passe à l'étape 9.
- Sinon montre la liste (`#n · palier · pôle · titre · raison`), puis AskUserQuestion « Je t'assigne ces tâches ? » : **Oui (Recommended)** · **En retirer** (deuxième question à choix multiples sur ces tâches) · **Choisir moi-même** (→ `/tache` *prendre*).
- Pour chaque tâche gardée : `gh issue edit <n> -R Rajirahoui/dark-brain --add-assignee @me`. Échec (accès pas encore actif) → note-la, continue.
- Propose ensuite de commencer la première 🟢 (`/tache` *commencer*).

## 9. Fin

- `inscrit` ≠ oui : rappelle les **deux** inscriptions (formulaire de l'école + nuitdelinfo.com en choisissant le site EPSI Lille), **avant le 25 novembre**.
- Dis en 5 lignes : ta branche est `<slug>` ; ton cerveau est `<cerveau>`, lis son hub (`<cerveau>/00_Cerveau_<NOM>.md`) et sa recette avant la nuit ; le déroulé est dans `PLAYBOOK.md` ; le code va dans `app/` (sa propre branche `<slug>`, `/sync` pousse les deux repos) ; `/tache` *mes tâches* pour commencer, `/point` pour voir l'équipe.
