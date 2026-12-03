# Moteur de la course d'inventions : cotes + tirage pondéré (TDD)

Issue: #20

- [x] Fixer les grades, le Mythique et leur ordre : ceux de `main` (`src/lib/donnees/inventions.ts`)
- [x] Test rouge puis vert : poids d'une invention à partir de impact, année, grade
- [x] Test rouge puis vert : cotes de la course (poids normalisés, somme = 1, affichables avant la mise)
- [x] Test rouge puis vert : tirage pondéré avec graine fixe (même graine → même gagnant)
- [x] Test rouge puis vert : règlement de la mise (gagné → carte de grade supérieur, perdu → carte misée perdue, Mythique plafonné)
- [x] Brancher le tirage côté serveur dans `src/lib/jeux/course/` (aucun tirage côté client)
- [x] Livrer le moteur et le tirage serveur dans main (PR appli #9, sans Closes)
- [ ] Brancher la mise sur la collection : carte possédée vérifiée, `gagnerCarte` / `perdreCarte` (#18)
- [ ] Livrer : /sync livrer
