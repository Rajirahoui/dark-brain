# Brancher le workflow Toyota, SonarCloud et la Quality Gate sur main

Issue: #7

Source : README de https://github.com/Haingue/nuitdelinfo2026 et page du défi. Le repo appli est public, et Vitest + LCOV y sont déjà en place (#8).

- [ ] SonarCloud : se connecter avec GitHub (https://sonarcloud.io/login), puis « Import repository from GitHub » → `Nuit-de-l-info-2026` (seul le propriétaire du repo peut le faire)
- [ ] Noter la clé d'organisation SonarCloud (colonne « key » sur https://sonarcloud.io/account/organizations)
- [ ] Créer le token (https://sonarcloud.io/account/access-tokens, nom `nuitdelinfo2026`) et le mettre dans le secret `SONAR_TOKEN` du repo appli (Settings → Secrets and variables → Actions)
- [ ] S'inscrire : https://github.com/Haingue/nuitdelinfo2026/issues/new?template=inscription.yml (nom d'équipe, URL `https://github.com/Rajirahoui/Nuit-de-l-info-2026`, clé d'organisation SonarCloud)
- [ ] Copier **tel quel** le fichier de workflow fourni dans l'issue vers `.github/workflows/` de l'appli : aucune modification, sous peine de disqualification. Il contient l'empreinte d'identité. Livrer par PR.
- [ ] Après le premier scan : protéger `main` (PR obligatoire + check de la Quality Gate dont le nom apparaît dans la PR), sans exclusion de fichiers dans SonarCloud
- [ ] Vérifier l'équipe sur le leaderboard https://haingue.github.io/nuitdelinfo2026/
- [ ] Livrer : /sync livrer (PR appli qui ferme #7)
