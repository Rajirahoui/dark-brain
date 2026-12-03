# MCP en HTTP : tools chercher et consulter (TDD)

Issue: #25

- [ ] Installer `@modelcontextprotocol/sdk` et `zod` dans `app/`, vérifier que `npm test` passe toujours
- [ ] Écrire les tests rouges des 2 tools (`chercher_invention`, `consulter_fiche`) dans `src/app/api/mcp/`
- [ ] Coder les handlers des tools sur `chercher` et `trouverInvention` de `lib/donnees/`, schémas zod et descriptions claires : tests verts
- [ ] Brancher le serveur MCP en transport HTTP sur la route `src/app/api/mcp/route.ts`
- [ ] Tester en local avec l'inspecteur MCP : les 2 tools répondent
- [ ] Après déploiement, connecter Claude à l'URL en ligne et utiliser les 2 tools
- [ ] Livrer : /sync livrer
