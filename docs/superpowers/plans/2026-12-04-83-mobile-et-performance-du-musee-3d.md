# Mobile et performance du musée 3D

Issue: #83

- [x] Cadence : compter les images par seconde et ajuster la résolution, en module pur testé (TDD)
- [x] Brancher la cadence dans la boucle du moteur : sous 30 i/s la résolution baisse, elle remonte quand c'est fluide
- [x] Compteur visible avec `?fps=1` et `data-ips` sur le musée, pour mesurer sur un vrai téléphone
- [x] Livrer la cadence (PR appli #93, préprod c158640)
- [x] Restructurer le moteur par salle, à l'essai derrière `?zones=1` : une salle se construit à l'approche de sa porte, une salle qu'on ne voit pas n'est pas dessinée (`salles.ts`, TDD)
- [x] Livrer : /sync livrer (PR appli #96 : salles à la demande, et correctif du résumé de déploiement ; préprod 84e11eb)
- [x] Mesurer sur un vrai téléphone en préprod : 21 i/s, résolution déjà au plancher (×0,75) ; le goulot est le nombre d'appels de dessin (environ 1 000 dans le champ à l'entrée)
- [x] Moins d'appels de dessin : murs à une face par matériau, salles à la demande par défaut au toucher (`?zones=0` pour l'ancien mode), salles cachées non recalculées
- [x] Livrer : /sync livrer (PR appli #103, qui ferme #83 ; préprod a6d1f17)
