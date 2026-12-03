# CI/CD propre : config Git, CI sur PR, pré-prod Preview Vercel, prod depuis main

Issue: #59

- [x] Poser la config Git de l'appli : `.gitattributes`, `.editorconfig`, `.nvmrc` 22, `engines` dans `package.json`
- [x] Ajouter le modèle de PR (`.github/pull_request_template.md`) avec `Closes Rajirahoui/dark-brain#<n>`
- [x] Compléter la CI : `next build` + `concurrency`, vérifier qu'elle passe sur une PR
- [ ] Vérifier la pré-prod : URL Preview Vercel sur la PR, variables Preview séparées de Production
- [ ] Poser avec Raji la protection de `main` : PR et checks CI obligatoires (avec la Quality Gate de #7)
- [x] Écrire le flux et le retour arrière dans `05_CERVEAU_INFRA/Recette_mise_en_ligne.md`
- [ ] Livrer : /sync livrer
