---
name: sync
description: Synchronise la branche perso du membre avec main (merge, jamais rebase) dans dark-brain et dans l'appli (app/, repo Nuit-de-l-info-2026), pousse, et en mode livrer ouvre puis fusionne la PR vers main qui ferme la tâche. Refuse de travailler sur main ou sur la branche d'un autre.
---

# /sync — récupérer et livrer

## 0. Garde-fous (avant toute commande qui écrit)
- Membre : `gh api user --jq .login` → le fichier `equipe/*.md` (local ou `origin/main`) dont la ligne `github:` vaut ce pseudo → son slug. Pas de profil → « lance /setup d'abord », stop.
- Branche courante : `git branch --show-current`.
  - = `main` → **refuse** : « Tu es sur main. `git switch <slug>` puis relance /sync. » Rien n'est poussé.
  - ≠ `<slug>` → **refuse** : « Cette branche n'est pas la tienne. » Rien n'est poussé.
- Interdits, toujours : `git rebase`, `git push --force` / `-f`, pousser vers `main` ou une autre branche que `<slug>`.

## 1. Récupérer
1. `git config core.hooksPath` ≠ `.githooks` → `git config core.hooksPath .githooks` (garde-fou à chaque push).
2. Modifs non commitées (`git status --porcelain`) → propose de les commiter (message court, en français) : `git add` des fichiers concernés (jamais `rag`), `bash scripts/check.sh`, puis commit. KO → montre la ligne, fais retirer la donnée, ne commite pas.
3. `git fetch origin`. Si `git ls-remote origin refs/heads/<slug>` renvoie une ligne : `git merge origin/<slug>` (travail poussé depuis un autre PC). Puis `git merge origin/main`.
4. Conflit : liste les fichiers (`git diff --name-only --diff-filter=U`), explique chaque conflit simplement, propose une résolution. **Ne jette jamais le code d'un autre sans accord explicite.** Après résolution : `git add` + `git commit --no-edit`.
5. `git submodule update --init`. Échec (pas d'accès au corpus, pas de réseau) → **non bloquant** : préviens que `rag/` n'est pas à jour et continue.
6. `bash scripts/check.sh`, **toujours**, même si rien n'était à commiter (un commit fait à la main peut contenir une fuite). KO → ne pousse pas, fais retirer la donnée.
7. `git push origin <slug>`. Refusé (non fast-forward) → `git fetch origin`, `git merge origin/<slug>`, relance le push. Jamais de force.

## 1 bis. L'appli (`app/`, repo `Rajirahoui/Nuit-de-l-info-2026`)

`app/.git` absent → « lance /setup » (il clone l'appli), passe à la suite. Sinon, mêmes règles qu'en 1, avec `git -C app` :
1. Branche : `git -C app branch --show-current`. `main` ou autre que `<slug>` → **refuse** comme en 0. Aucune branche (repo vide) et `origin/main` existe maintenant → `git -C app switch -c <slug> origin/main`. Repo toujours vide → rien à faire dans l'appli.
2. `git -C app config core.hooksPath` ≠ `$PWD/.githooks` → le poser (chemin absolu).
3. Modifs non commitées → propose de les commiter (`git -C app add` des fichiers concernés, jamais `.env`), après `(cd app && bash ../scripts/check.sh)`.
4. `git -C app fetch origin`, `git -C app merge origin/<slug>` si elle existe, puis `git -C app merge origin/main`. Conflits : comme en 1.4.
5. `(cd app && bash ../scripts/check.sh)`, **toujours**. KO → ne pousse pas.
6. `git -C app push -u origin <slug>`. Refusé → fetch, merge, repush. Jamais de force.

## 2. Livrer (si demandé : « livrer », « finir », « PR »)
1. Fais d'abord les étapes 1 et 1 bis en entier.
2. Demande quelle(s) tâche(s) ça ferme (`gh issue list --assignee @me --state open`).
3. **Où va la PR qui ferme la tâche :** la tâche a du code dans `app/` → PR **appli** ; sinon (sujet, pitch, fiches défis, plans) → PR **dark-brain**. Les deux peuvent exister : un seul `Closes` en tout.
   - **Appli** : PR ouverte → `gh pr list -R Rajirahoui/Nuit-de-l-info-2026 --head <slug> --base main --state open --json number,url`, réutilise-la. Sinon `gh pr create -R Rajirahoui/Nuit-de-l-info-2026 --base main --head <slug> --title "<ce que ça livre>" --body "Closes Rajirahoui/dark-brain#<n>"` (une ligne par tâche).
   - **dark-brain** : `gh pr list --head <slug> --base main --state open --json number,url` → réutilise-la. Sinon `gh pr create --base main --head <slug> --title "<ce que ça livre>" --body "Closes #<n>"` (sans `Closes` si la PR appli ferme déjà la tâche).
4. Montre le diff résumé de chaque PR (`gh pr diff <n> [-R …] --name-only`). PR appli : `gh pr checks <n> -R Rajirahoui/Nuit-de-l-info-2026`. Un check rouge (Quality Gate, tests) → **Andon** : « on ne fusionne pas, on répare d'abord », arrête-toi. Checks en cours → dis-le et propose d'attendre. Sinon demande « Je fusionne dans main ? ». Si oui : `gh pr merge <n> [-R …] --merge` (**sans** `--delete-branch`).
5. Rappelle aux autres de lancer `/sync` pour récupérer ce travail.
