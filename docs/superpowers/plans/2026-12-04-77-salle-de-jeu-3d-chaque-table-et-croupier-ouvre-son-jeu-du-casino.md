# Salle de jeu 3D : chaque table et croupier ouvre son jeu du casino

Issue: #77

- [x] Lire `zones/jeu.js` : tous les objets ouvraient la course (« ux ») ; la Roue du Temps (#36) est abandonnée, `/casino/roue` n'existe pas
- [x] Tester d'abord `zones/jeux.js` : le jeu du plan, ou le même jeu reconstruit, et sa route `/casino/<jeu>`
- [x] Brancher : machines à sous → jackpot, blackjack → blackjack, poker et fauteuils → bluff, course et croupiers → course, roulette et Roue du Temps → course
- [x] Test du moteur : viser chaque objet puis R ouvre la bonne route
- [ ] Vérifier : tests, lint, tsc, build
- [ ] Livrer : /sync livrer
