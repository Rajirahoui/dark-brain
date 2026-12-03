# CI et image Docker prêtes pour le musée 3D

Issue: #72

- [ ] Exclure le rendu 3D (`musee3d/moteur/**`, `musee3d/zones/**`) de la couverture et de la duplication SonarCloud dans `tests.yml`
- [ ] Exclure les mêmes dossiers de la couverture Vitest dans `vitest.config.ts`
- [ ] Copier `public/` dans l'image Docker, avec `public/.gitkeep`
- [ ] Vérifier : `npm run test:coverage` vert et `docker build` OK, l'image sert `public/`
- [ ] Livrer : /sync livrer
