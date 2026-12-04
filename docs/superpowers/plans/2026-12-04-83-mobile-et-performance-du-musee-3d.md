# Mobile et performance du musée 3D

Issue: #83

- [x] Cadence : compter les images par seconde et ajuster la résolution, en module pur testé (TDD)
- [x] Brancher la cadence dans la boucle du moteur : sous 30 i/s la résolution baisse, elle remonte quand c'est fluide
- [x] Compteur visible avec `?fps=1` et `data-ips` sur le musée, pour mesurer sur un vrai téléphone
- [ ] Mesurer sur un vrai téléphone à 390 px en préprod (atrium, boutique)
- [x] Livrer : /sync livrer (PR appli #93, préprod c158640)
