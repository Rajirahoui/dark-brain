# Défi : Développez façon TPS

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `developpez-facon-tps.md`.

- **Partenaire :** Toyota Motor Manufacturing France
- **Lien :** https://www.nuitdelinfo.com/defis/01a22d66-47a5-78af-bc8f-61b1e59273e3
- **Propriétaire :** Raji (#7, #8, #40) ; fiche tenue par Aya en renfort via #42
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
- #87 Quality Gate obligatoire sur main, rythme de commits et gel à 7h00

## État à 0h35 (leaderboard du scan de 0h23)
**6e sur 34, 91,51 points, éligible.** Le 1er a 94,66. Calcul : `scoring/scoring.py` du repo `Haingue/nuitdelinfo2026`, lu ligne à ligne.

| Critère | Nous | Max | Lecture |
|---|---|---|---|
| Qualité : Quality Gate verte, maintenabilité A, sécurité A, couverture 88 %, 0 vulnérabilité de dépendance | 60 | 60 | au maximum |
| Pente (qualité finale − qualité au 1er scan, 33) | 18 | 20 | plafonnée par notre 1er scan : ne bouge plus |
| Résilience (runs Toyota rouges repassés au vert) | 2,5 | 10 | une reprise (gate rouge de 1h06, réparée par Andon) |
| Heijunka (régularité des commits, entropie par heure) | 9,3 | 10 | rythme plus régulier depuis minuit |
| Bonus « jamais rouge » | 0 | +5 | perdu à la gate rouge de 1h06 |

**Éligible = au moins 20 commits (183) ET Quality Gate verte au scan.** Au scan de 23h04, la gate était rouge (couverture du nouveau code) : inéligible et 49,67 points. Repassée au vert depuis.

**Scan de 5h15 (vérifié par Johan à 5h20) :** éligible, **89,8 points, 19e sur 60**, 433 commits, couverture 97,4 %, 0 code smell, identité reconnue.

## Modalités : vérification
- [x] Repo public `Rajirahoui/Nuit-de-l-info-2026`, actif depuis l'inscription.
- [x] Fichier d'appel `.github/workflows/appeler-tps-challenge.yml` : équipe « Les Cafards du Net », empreinte d'identité reconnue (`identity.ok`).
- [x] `main` protégée : checks obligatoires « Build » et « Lint + tests » ; « Lint + tests » contient la Quality Gate SonarCloud de la PR, donc le merge est bloqué si elle est rouge.
- [x] Secret `SONAR_TOKEN` posé.
- [x] Plus de 20 commits sur la nuit (183 à 0h35).
- [x] Vitest + couverture LCOV (`@vitest/coverage-v8`, même version que Vitest), envoyée à SonarCloud.
- [x] Points Kaizen toutes les 2 h dans `KAIZEN.md` : 19h, 21h, 23h, 1h, 3h et 5h écrits (#40 fermée). Reste celui de 7h, avant 7h02.

## Pour finir en tête
- **Fusionner régulièrement jusqu'à 7h** (environ 20 commits/h sur `main`), pas de rush final : Heijunka vers 9,5.
- **Andon** : une gate rouge se répare avant tout, et en moins de 30 min.
- **Dernier scan de la nuit** : ni gate rouge (−10), ni régression par rapport au précédent (−5). Pas de grosse fusion non testée après 7h.

## Audit 00h55
- Tous les attendus officiels sont remplis (fichier d'appel identique octet pour octet au modèle du bot, empreinte reconnue, 191 commits, gate verte, couverture 88 %).
- `data/leaderboard.json` : **6e sur 45, 91,51**. 1er PROS 93,88 ; puis QuantiteQualite 91,73 (pas encore éligible), Capybariste 91,68, Ctrl + C 91,61, CLUBBIZARRE 91,56.
- Notre plafond réaliste : environ 92,4 (seul l'heijunka bouge). La 1re place dépend d'un recul de PROS ; la 2e est jouable.
- #87 : rendre le check `SonarCloud Code Analysis` obligatoire sur `main`, tenir 15 à 20 commits/h, geler `main` à **7h00**.

## Rendu
- [x] Fait selon les modalités, à 05h30 le 4/12, par Frizx (dépôt sur nuitdelinfo.com).
