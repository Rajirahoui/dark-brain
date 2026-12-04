# Interface du musée 3D : chargement, navigation, vue liste accessible, crédits

Issue: #74

- [x] Faire l'état des lieux : chargement, boutons des salles, aide clavier, crédits et vue liste sans WebGL existent déjà dans le moteur ; la vue liste montre les inventions de la maquette, en boutons
- [x] Tester d'abord `interface/VueListe.tsx` : une section par zone du plan, un vrai lien par élément (`lienDe`), zones vides omises
- [x] Brancher la vue liste dans `Musee3D.tsx` à la place de la liste de la maquette
- [x] Vérifier : tests, lint, tsc, build, et au clavier dans le navigateur (avec et sans WebGL)
- [ ] Livrer : /sync livrer
