# Moteur de la course d'inventions : cotes + tirage pondéré (TDD)

Issue: #20

- [ ] Fixer avec Mohammed-Amine (#18) les grades, le Mythique et leur ordre
- [x] Test rouge puis vert : poids d'une invention à partir de impact, année, grade
- [x] Test rouge puis vert : cotes de la course (poids normalisés, somme = 1, affichables avant la mise)
- [x] Test rouge puis vert : tirage pondéré avec graine fixe (même graine → même gagnant)
- [ ] Test rouge puis vert : règlement de la mise (gagné → carte de grade supérieur, perdu → carte misée perdue, Mythique plafonné)
- [ ] Brancher le tirage côté serveur dans `src/lib/jeux/course/` (aucun tirage côté client)
- [ ] Livrer : /sync livrer
