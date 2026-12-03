# CI/CD propre : config Git, CI sur PR, pré-prod et prod sur le VPS

Issue: #59

- [x] Poser la config Git de l'appli : `.gitattributes`, `.editorconfig`, `.nvmrc` 22, `engines` dans `package.json`
- [x] Ajouter le modèle de PR (`.github/pull_request_template.md`) avec `Closes Rajirahoui/dark-brain#<n>`
- [x] Compléter la CI : `next build` + `concurrency`, vérifier qu'elle passe sur une PR
- [x] Écrire le déploiement VPS : `scripts/deployer.sh` (testé : promotion, retour arrière, refus hors main, rollback) + workflow `Déploiement`
- [x] Ajouter le job « Image Docker » à la CI, retirer Vercel des docs (README, modèle de PR)
- [x] Écrire le flux et le retour arrière dans `05_CERVEAU_INFRA/Recette_mise_en_ligne.md`
- [ ] Frizx : fusionner la PR #10 (Docker), clé SSH de déploiement sur le VPS
- [ ] Raji : secrets VPS, environnements `preprod`/`prod`, protection de `main`, Vercel déconnecté
- [ ] Vérifier un déploiement de bout en bout : fusion → pré-prod → prod
- [ ] Livrer : /sync livrer
