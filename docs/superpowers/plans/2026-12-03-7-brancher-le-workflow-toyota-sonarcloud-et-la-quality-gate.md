# Brancher le workflow Toyota, SonarCloud et la Quality Gate sur main

Issue: #7

Source : README de https://github.com/Haingue/nuitdelinfo2026 et page du défi. Le repo appli est public, et Vitest + LCOV y sont déjà en place (#8).

- [x] SonarCloud : se connecter avec GitHub (https://sonarcloud.io/login), puis « Import repository from GitHub » → `Nuit-de-l-info-2026` (seul le propriétaire du repo peut le faire)
- [x] Noter la clé d'organisation SonarCloud (colonne « key » sur https://sonarcloud.io/account/organizations) : `rajirahoui`
- [x] Créer le token (https://sonarcloud.io/account/access-tokens, nom `nuitdelinfo2026`) et le mettre dans le secret `SONAR_TOKEN` du repo appli (Settings → Secrets and variables → Actions)
- [x] S'inscrire : https://github.com/Haingue/nuitdelinfo2026/issues/new?template=inscription.yml (nom d'équipe, URL `https://github.com/Rajirahoui/Nuit-de-l-info-2026`, clé d'organisation SonarCloud) : équipe « Les Cafards du Net », issue Haingue/nuitdelinfo2026#87
- [x] Copier **tel quel** le fichier de workflow fourni dans l'issue vers `.github/workflows/` de l'appli : aucune modification, sous peine de disqualification. Il contient l'empreinte d'identité. Livrer par PR.
- [x] Après le premier scan : protéger `main` (PR obligatoire + check de la Quality Gate dont le nom apparaît dans la PR), sans exclusion de fichiers dans SonarCloud : `main` exige déjà une PR + « Build » + « Lint + tests » (admins compris). Le workflow Toyota ne tourne que sur `main`, sa Quality Gate n'apparaît donc pas sur les PR. Premier scan rouge (sécurité C, couverture du nouveau code 66,8 %) remis au vert par la PR appli #33 + l'alerte S7637 du fichier Toyota acceptée dans SonarCloud.
- [x] Vérifier l'équipe sur le leaderboard https://haingue.github.io/nuitdelinfo2026/ : « Les Cafards du Net » listée (éligible = ≥ 20 commits ET Quality Gate verte, cf. `scoring/scoring.py` du défi)
- [x] Livrer : /sync livrer (PR appli qui ferme #7) : PR appli #27 et #33 fusionnées, #7 fermée avec le bilan
