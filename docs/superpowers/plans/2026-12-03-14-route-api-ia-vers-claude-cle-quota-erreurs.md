# Route /api/ia vers Claude (clé, quota, erreurs)

Issue: #14

- [x] Écrire la fonction serveur unique dans `src/lib/ia/` qui appelle Claude, clé lue dans une variable d'environnement (tests d'abord)
- [x] Baliser le texte des visiteurs comme donnée, jamais comme instruction (testé)
- [x] Ajouter la limite d'appels par visiteur (testé)
- [x] Prévoir le repli propre si l'API tombe ou si la clé manque, sans erreur brute (testé)
- [ ] Brancher la route `src/app/api/ia/` sur cette fonction
- [ ] Mettre la clé dans les variables d'environnement Vercel et tester un appel en ligne
- [ ] Livrer : /sync livrer
