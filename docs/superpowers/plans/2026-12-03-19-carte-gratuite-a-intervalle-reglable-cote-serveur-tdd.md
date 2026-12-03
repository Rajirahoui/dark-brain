# Carte gratuite à intervalle réglable, côté serveur (TDD)

Issue: #19

- [ ] Test rouge puis vert : tirage du grade selon ses probabilités (graine fixe), puis d'une invention de ce grade
- [ ] Migration SQL : fonction atomique qui réserve le tirage si `coins.dernier_tirage_gratuit` est plus vieux que l'intervalle
- [ ] Test rouge puis vert sur la base de test : deux tirages dans l'intervalle → le second est refusé
- [ ] Test rouge puis vert : après l'intervalle, le tirage repasse ; la carte arrive dans la collection
- [ ] Intervalle en config (1 min en démo, 24 h sinon) et Server Function `tirerCarteGratuite()` pour le joueur connecté
- [ ] Livrer : /sync livrer
