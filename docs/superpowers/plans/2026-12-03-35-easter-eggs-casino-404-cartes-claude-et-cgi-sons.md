# Easter eggs casino : 404, cartes Claude et CGI, sons

Issue: #35

- [x] Page 404 « Rien ne va plus » (`src/app/not-found.tsx`) avec un lien de retour à la table (l'accueil pour l'instant), test de rendu
- [x] Sons de jetons et de cartes générés en Web Audio (aucun fichier), coupés par défaut, choix gardé dans le navigateur (TDD)
- [x] Bouton son activé/coupé, accessible au clavier et au lecteur d'écran, dans la mise en page commune
- [x] Carte Claude ou CGI gagnée : message « +1 000 coins » prêt à afficher (le bonus existe déjà dans `gagnerCarte`, #18)
- [x] Brancher sons et message dans les écrans de jeu, avec l'accord de leurs auteurs (un fichier = une personne)
- [ ] Vérifier en démo que chaque easter egg se voit (ou s'entend)
- [ ] Livrer : /sync livrer
