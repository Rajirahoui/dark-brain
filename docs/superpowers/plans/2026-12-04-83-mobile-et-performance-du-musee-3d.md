# Mobile et performance du musée 3D

Issue: #83

- [x] Cadence : compter les images par seconde et ajuster la résolution, en module pur testé (TDD)
- [x] Brancher la cadence dans la boucle du moteur : sous 30 i/s la résolution baisse, elle remonte quand c'est fluide
- [x] Compteur visible avec `?fps=1` et `data-ips` sur le musée, pour mesurer sur un vrai téléphone
- [x] Livrer la cadence (PR appli #93, préprod c158640)
- [x] Restructurer le moteur par salle, à l'essai derrière `?zones=1` : une salle se construit à l'approche de sa porte, une salle qu'on ne voit pas n'est pas dessinée (`salles.ts`, TDD)
- [ ] Mesurer sur un vrai téléphone à 390 px en préprod (atrium, boutique), avec `?fps=1` puis `?zones=1&fps=1`
- [x] Livrer : /sync livrer (PR appli #96 : salles à la demande, et correctif du résumé de déploiement ; préprod 84e11eb)
