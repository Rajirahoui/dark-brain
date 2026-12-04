# Défi : All in sur l'expérience utilisateur

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `all-in-sur-l-experience-utilisateur.md`.

- **Partenaire :** CGI
- **Lien :** https://www.nuitdelinfo.com/defis/01a231bc-3fea-7c6d-a36e-69908c2c7d69
- **Propriétaire :** à définir : responsable `06_CERVEAU_DEFIS` (aucun profil encore), via #42
- **Label des tâches :** `defi:all-in-sur-l-experience-utilisateur`
- **Objectif :** podium (3 places, 22 équipes inscrites).

## Ce qui est demandé
Une mécanique inspirée du casino, intégrée au projet, qui apporte une vraie valeur, avec une IA utile et sans argent réel. Notre version : les inventions sont des cartes à collectionner (4 grades + Mythique), on les mise dans des jeux (la course d'inventions d'abord), et un croupier IA adapte les indices, explique et recommande une salle.

## Modalités de rendu (exactes)
- **Format :** réalisation intégrée au projet principal. Au moins une mécanique casino et une composante IA ; aucun argent réel.
- **Où déposer :** non précisé sur la page, à vérifier sur le site dès 18h.
- **Heure limite :** non précisée, au plus tard le gel de 7h45.

## Critères du jury
- Pertinence et intégration au projet principal
- Mécanique casino bien exploitée et détournée
- IA utile, pas décorative
- Qualité de l'expérience (design, fluidité, clarté) et qualité technique
- Bonus : +1 par référence casino en plus (easter eggs, 404, sons, avatars…), +1 si le jury peut lancer le projet ou l'ouvrir en ligne

## Tâches
- #18 Cartes : 4 grades + Mythique, collection en base, coins (TDD)
- #19 Carte gratuite à intervalle réglable, côté serveur (TDD)
- #20 Moteur de la course d'inventions : cotes + tirage pondéré (TDD)
- #21 Écran de la course d'inventions
- #22 Écran collection : cartes, grades, coins, tirage gratuit
- #23 Croupier IA : indices, explication, recommandation
- #33 Acheter la carte sport d'un produit avec les coins
- #35 Easter eggs casino : 404, cartes Claude et CGI, sons
- #36 Jeu : Roue du Temps
- #37 Jeu : Bluff « vrai ou faux futur »
- #38 Jeu : Blackjack des dates
- #39 Jeu : Jackpot de parcours
- #42 Fiches défis à jour + dépôt de chaque défi
- #86 Mettre main en prod et vérifier le .env de prod
- #94 Chaque jeu renvoie vers la fiche de l'invention
- #95 Le bluff mise et gagne vraiment une carte, et le croupier IA explique
- #96 Habillage tapis et jetons, badge « Croupier IA » et attente visible

## Audit 00h55 : pas à 100 %
Relu contre le texte officiel. Sur `main` : 4 jeux qui répondent en pré-prod (course, bluff, blackjack, jackpot), un croupier IA qui s'appuie sur les textes du musée et a un texte de repli, aucun argent réel.

| Critère officiel | État | Tâche |
|---|---|---|
| Intégration au projet principal | ⚠️ le musée mène au casino, aucun jeu ne ramène vers une fiche | #94 |
| Pertinence, vraie valeur | ⚠️ blackjack et jackpot n'apprennent rien sur l'invention | #94 |
| IA utile, pas décorative | ⚠️ bon socle, mais on ne voit jamais que c'est l'IA ; explication d'après-course réservée aux connectés | #96 |
| Qualité de l'expérience | ⚠️ seule la 404 a un look casino ; pas d'attente visible (3 à 30 s) | #96 |
| Qualité technique | ⚠️ le bluff annonce « Gagné : une carte Rare », la collection ne change pas | #95 |
| Bonus références casino | 2 sûres (404 « Rien ne va plus », cartes Mythiques Claude et CGI). Les sons ne s'entendent pas : aucun bouton ne les active | #35 + PR appli #48 |
| Bonus site en ligne | ❌ en prod, `/casino` répond 404 (prod en retard sur `main`) | #86 |

Abandonnés ou orphelins : #36 Roue du Temps ; #77 pointe vers `/casino/roue`, qui n'existe pas.

## Rendu
- [x] Fait selon les modalités, à 05h30 le 4/12, par Frizx (dépôt sur nuitdelinfo.com).
