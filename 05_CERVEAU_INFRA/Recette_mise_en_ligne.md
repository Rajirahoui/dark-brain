# Recette — mise en ligne (avant 20h)

> Cerveau [INFRA](00_Cerveau_INFRA.md). L'hébergement se décide le soir même, une fois la stack connue.

## Avant la nuit
- Avoir un compte prêt sur 2 ou 3 hébergeurs courants qui se branchent sur un repo GitHub, et vérifier leur offre gratuite **à jour** (elles changent).
- Savoir où l'école peut fournir un serveur, si besoin (demander au coach).

## Choisir selon la stack (16h45)
| Stack | Type d'hébergement |
|---|---|
| site statique (HTML/CSS/JS, build front) | hébergement statique branché sur GitHub (GitHub Pages ou équivalent) |
| front + fonctions serveur JavaScript/Python | plateforme qui déploie front + fonctions depuis le repo |
| serveur qui tourne en continu (Node, Python, PHP, Java) + base | plateforme d'applications ou serveur de l'école |

Règle : celle qui se branche sur `Rajirahoui/Nuit-de-l-info-2026` (cloné dans `app/`), et déploie **à chaque fusion sur `main`**. Le tableau complet besoin → stack → hébergement est dans `00_CERVEAU_MERE/04_Choix_de_stack.md`.

## Étapes
1. Créer le projet sur l'hébergeur, repo `Rajirahoui/Nuit-de-l-info-2026`, racine du repo, branche `main`. Les étapes manuelles (compte, autorisation GitHub) : `wizard` peut en faire un pas-à-pas.
2. Déployer la page vide **avant 18h** : on découvre les problèmes tôt.
3. Variables d'environnement sur l'hébergeur (jamais dans le repo).
4. Écrire l'URL publique dans l'issue « Sujet NDLI 2026 », fermer la tâche « Mise en ligne ».
5. Après chaque fusion sur `main` : vérifier que le déploiement passe ; s'il casse, `revert` de la PR fautive tout de suite.
6. Avant 7h : dépôt sur le « site pérenne » selon les consignes de l'organisation (voir `00_CERVEAU_MERE/01_Regles_NDLI.md`).

## Le flux en place (Git → CI → pré-prod → prod), sur le VPS

Décision du 3 décembre : on quitte Vercel, l'appli tourne sur le VPS (Docker, PR #10 de Frizx).

```text
branche <prénom> ──PR──▶ CI « Lint + tests » + « Build » + « Image Docker » ──▶ fusion sur main
   ──CI verte──▶ pré-prod  https://preprod.ndli.maxdevtech.fr   (automatique)
   ──bouton « Run workflow » prod──▶ prod  https://ndli.maxdevtech.fr   (à la main, version validée en pré-prod)
```

1. **Branche** : chacun pousse sur la sienne. La CI ne tourne pas sur un simple push de branche, seulement via la PR.
2. **PR vers `main`** : le modèle de PR demande la tâche (`Closes Rajirahoui/dark-brain#<n>`).
3. **CI** (`.github/workflows/tests.yml`) : `Lint + tests` (couverture LCOV pour SonarCloud), `Build`, et `Image Docker` (la même image que sur le VPS) en parallèle. Node est lu dans `.nvmrc` (22). Un nouveau push annule le run précédent de la même PR.
4. **Fusion** : seulement avec une CI verte et la Quality Gate verte (#7). Chacun fusionne sa PR après `/sync`.
5. **Pré-prod** (`.github/workflows/deploiement.yml`) : après la CI verte sur `main`, le workflow lance `scripts/deployer.sh preprod` par SSH. Le script met `~/preprod` sur le commit, reconstruit l'image et attend que le conteneur soit sain. Le workflow vérifie ensuite que l'URL répond 200. On y clique le parcours.
6. **Prod** : onglet Actions → `Déploiement` → « Run workflow » → `prod`, version vide. La prod reprend exactement le commit de la pré-prod.

Garde-fous du script : il ne déploie que des commits déjà sur `main`, un seul déploiement à la fois par environnement, et il remet l'ancienne version si le nouveau conteneur n'est pas sain.

### Revenir en arrière (2 minutes)
- **Prod** : « Run workflow » → `prod` avec, en `version`, le commit précédent (il est visible dans le résumé du dernier déploiement).
- **Puis dans Git** : sur la PR fautive, bouton « Revert » → PR de revert → CI verte → fusion. Elle repart seule en pré-prod. Jamais de force-push sur `main`.

### Réglages à faire une fois
- **Frizx (VPS)** : une clé SSH dédiée au déploiement pour l'utilisateur `ndli`. Les clones `~/preprod` et `~/prod` restent en place. Ne plus lancer de `git pull` ni de cron sur ces clones : le workflow les met sur un commit précis.
- **Raji (repo)** :
  - Secrets `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`.
  - Environnements GitHub `preprod` et `prod`, avec une relecture obligatoire sur `prod`.
  - Protection de `main` : PR obligatoire, checks `Lint + tests`, `Build` et `Image Docker` obligatoires (avec la Quality Gate de #7).
  - Déconnecter le projet Vercel du repo.
- **`.env` de chaque clone (sur le serveur seulement)** : les clés Supabase, `ANTHROPIC_API_KEY` ou `AI_GATEWAY_API_KEY` (le jeton OIDC de Vercel n'existe plus hors Vercel), et `MCP_JETON`.

## Pièges
- Déployer pour la première fois à 7h.
- Une clé d'API poussée dans le repo public : la révoquer immédiatement, puis la retirer.
- Un build qui marche en local et pas en ligne : comparer versions et variables d'environnement.
- Node différent entre PC et CI : `.nvmrc` fixe Node 22 (`nvm use` ou `n auto`). Vitest 5 plante sous Node 20 dès qu'un test échoue (`Map.groupBy is not a function`).
