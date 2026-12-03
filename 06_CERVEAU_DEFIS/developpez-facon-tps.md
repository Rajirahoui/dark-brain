# Défi : Développez façon TPS

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `developpez-facon-tps.md`.

- **Partenaire :** Toyota Motor Manufacturing France
- **Lien :** https://www.nuitdelinfo.com/defis/01a22d66-47a5-78af-bc8f-61b1e59273e3
- **Propriétaire :** à définir : responsable `06_CERVEAU_DEFIS` (aucun profil encore), via #42
- **Label des tâches :** `defi:developpez-facon-tps`
- **Objectif :** palier P1 (13 équipes inscrites).

## Ce qui est demandé
Travailler comme une usine logicielle Toyota : Quality Gate verte, tests, couverture, commits réguliers, amélioration continue. Notre classement se suit sur le leaderboard : https://haingue.github.io/nuitdelinfo2026/ (mis à jour toutes les 15 min). Nos règles : Andon (gate rouge = on s'arrête et on répare), TDD sur la logique, point Kaizen toutes les 2h.

## Modalités de rendu (exactes)
- **Format :** repo GitHub public `Rajirahoui/Nuit-de-l-info-2026` (cloné dans `app/`), actif de l'inscription à la clôture ; fichier d'appel du workflow Toyota strictement conforme au modèle (3 lignes) ; main protégée, merge bloqué si la Quality Gate SonarCloud est rouge ; token SonarCloud de l'équipe, créé par le propriétaire du repo, dans le secret `SONAR_TOKEN` ; empreinte d'identité de l'inscription dans le fichier d'appel ; au moins 20 commits sur la nuit ; tests avec rapport de couverture (LCOV/Vitest).
- **Où déposer :** le repo lui-même, suivi par le leaderboard.
- **Heure limite :** clôture de la nuit (gel à 7h45 chez nous).

## Critères du jury
- Progression sur le leaderboard : qualité, tests, couverture, commits, Kaizen.

## Ce qui est figé

| Critère | Nous | Max | Pourquoi on ne peut pas monter |
|---|---|---|---|
| Pente | 18 | 20 | Elle se calcule à partir de notre 1er calcul de la nuit, qui était à 33/60. Même à 60/60, on ne progresse que de 27 points, et il en faudrait 30. Plafond : 18. |
| Résilience | 0 | 10 | Elle compte les runs TPS passés du rouge au vert. On n'a jamais été rouge, d'où le bonus +5. Pour avoir les 10, il faudrait casser la CI exprès 4 fois : −5 de bonus, et un risque de −30 si un calcul tombe sur le rouge. Au mieux, +5 net. |

**Décision :** on ne casse pas la CI exprès (règle Andon : une gate rouge, on s'arrête et on répare). Ces deux critères restent tels quels ; l'effort va sur les critères qui bougent encore.

## Tâches
- #5 Mise en ligne : créer musee-2046 et déployer une page vide depuis main
- #7 Brancher le workflow Toyota, SonarCloud et la Quality Gate sur main
- #8 Vitest + rapport de couverture LCOV dans la CI
- #40 Points Kaizen toutes les 2h
- #42 Fiches défis à jour + dépôt de chaque défi

## Rendu
- [ ] Fait selon les modalités, à <heure>, par <pseudo>.
