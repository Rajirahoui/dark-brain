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

## Le flux en place (Git → CI → pré-prod → prod)

```
branche <prénom> ──PR──▶ CI « Lint + tests » + « Build »  ──┐
                         Preview Vercel (pré-prod de la PR) ─┴─▶ fusion sur main ──▶ prod Vercel
                                                                       └──▶ (PR #10) pré-prod VPS
```

1. **Branche** : chacun pousse sur la sienne ; la CI ne tourne pas sur un simple push de branche, seulement via la PR.
2. **PR vers `main`** : le modèle de PR demande la tâche (`Closes Rajirahoui/dark-brain#<n>`) et la vérification sur la pré-prod.
3. **CI** (`.github/workflows/tests.yml`) : `Lint + tests` (couverture LCOV pour SonarCloud) et `Build` en parallèle, Node lu dans `.nvmrc` (22). Un nouveau push annule le run précédent de la même PR.
4. **Pré-prod de la PR** : Vercel publie une URL Preview `nuit-de-l-info-2026-git-<branche>-rajirahouis-projects.vercel.app` dans la PR. On y clique le parcours avant de fusionner. Variables d'environnement **Preview** séparées de **Production** dans Vercel.
5. **Fusion** : seulement CI verte + Quality Gate verte (#7). Chacun fusionne sa PR après `/sync`.
6. **Prod** : chaque fusion sur `main` redéploie https://nuit-de-l-info-2026.vercel.app. Vérifier le déploiement dans la PR fusionnée.

**Pré-prod VPS (PR #10, Frizx)** : image Docker `standalone` ; `preprod.ndli.maxdevtech.fr` suit `main`, `ndli.maxdevtech.fr` est promue à la main. À trancher par le responsable INFRA avec Raji : quelle URL est **la** prod rendue au jury (une seule dans l'issue « Sujet NDLI 2026 »).

### Revenir en arrière (2 minutes)
- **Vercel** : Deployments → dernier déploiement Production sain → « Promote to Production » (instantané, sans rebuild).
- **Puis dans Git** : sur la PR fautive, bouton « Revert » → PR de revert → CI verte → fusion. Jamais de force-push sur `main`.

### Réglages réservés à Raji (propriétaire)
- Vercel → Settings → Deployment Protection : les Previews répondent 401 (Vercel Authentication). Pour que l'équipe et Claude (MCP) les ouvrent : désactiver pour les Previews, ou créer un lien « Shareable Link » / un jeton « Protection Bypass for Automation ».
- GitHub → Settings → Branches → `main` : PR obligatoire, checks obligatoires `Lint + tests` et `Build` (+ Quality Gate SonarCloud de #7), pas de force-push.

## Pièges
- Déployer pour la première fois à 7h.
- Une clé d'API poussée dans le repo public : la révoquer immédiatement, puis la retirer.
- Un build qui marche en local et pas en ligne : comparer versions et variables d'environnement.
- Node différent entre PC et CI : `.nvmrc` fixe Node 22 (`nvm use` ou `n auto`). Vitest 5 plante sous Node 20 dès qu'un test échoue (`Map.groupBy is not a function`).
