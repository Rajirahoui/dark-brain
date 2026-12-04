# Carte gratuite à intervalle réglable, côté serveur (TDD)

Issue: #19

- [x] Test rouge puis vert : tirage du grade selon ses probabilités (graine fixe), puis d'une invention de ce grade
- [x] Migration SQL : fonction atomique qui réserve le tirage si `coins.dernier_tirage_gratuit` est plus vieux que l'intervalle
- [x] Test rouge puis vert sur la base de test : deux tirages dans l'intervalle → le second est refusé
- [x] Test rouge puis vert : après l'intervalle, le tirage repasse ; la carte arrive dans la collection
- [x] Intervalle en config (1 min en démo, 24 h sinon) et Server Function `tirerCarteGratuite()` pour le joueur connecté
- [x] Livrer : /sync livrer
