# MCP actions : proposer une invention + composer une visite

Issue: #27

- [x] Tests d'abord : composer un parcours (thème, durée), enregistrer proposition et visite sur la vraie base (PGlite + migrations)
- [x] Coder `actions.ts` (parcours + dépôt Supabase) jusqu'au vert
- [x] Tests d'abord : tools `proposer_invention` et `composer_visite` (jeton, modération, lien)
- [x] Brancher les 2 tools dans `serveur.ts`, l'origine du lien dans `route.ts`
- [x] Page `/visites/<id>` (Suspense, lecture serveur)
- [x] Build, lint, tests, démo en local avec jeton
- [ ] Livrer : /sync livrer
