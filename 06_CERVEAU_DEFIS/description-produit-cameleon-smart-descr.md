# Défi : Description Produit Caméléon (Smart description)

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `description-produit-cameleon-smart-descr.md`.

- **Partenaire :** Decathlon Digital
- **Lien :** https://www.nuitdelinfo.com/defis/01a1d3ab-7a58-7620-8e3b-b460b643ae18
- **Propriétaire :** à définir : responsable `06_CERVEAU_DEFIS` (aucun profil encore), via #42
- **Label des tâches :** `defi:description-produit-cameleon-smart-descr`
- **Objectif :** podium (3 places, 15 équipes inscrites).

## Ce qui est demandé
Une page produit qui change d'interface, de discours et de fonctions selon l'article, intégrée au thème. Chez nous, c'est la boutique du musée : chaque produit a un volet « en 2046 » qui renvoie vers une salle, et les coins du casino achètent sa carte sport. Données : le JSON fourni (qu'on peut enrichir), dépôt d'exemple https://github.com/Weamix/nuit_info_2026_decathlon_smart_description/ .

## Modalités de rendu (exactes)
- **Format :** sous-page intégrée au projet, à partir du JSON fourni. Niveaux validés un à un.
- **Où déposer :** non précisé sur la page, à vérifier sur le site dès 18h.
- **Heure limite :** non précisée, au plus tard le gel de 7h45.

## Critères du jury
- Niveau 1 : mise en page à géométrie variable (produit simple contre équipement technique)
- Niveau 2 : créativité UX et sport (tailles, accessoires, seconde vie, mise en situation)
- Niveau 3 (bonus) : accessibilité (clavier, contrastes, sémantique, modes adaptés)
- Niveau 4 (bonus) : IA contextuelle (contenu adapté au niveau du visiteur, tri des avis), au-delà du simple chatbot

## Tâches
- #24 Boutique niveau 1 : JSON Decathlon + fiche caméléon
- #31 Boutique niveau 2 : tailles, accessoires, seconde vie, volet « en 2046 »
- #32 Boutique niveau 4 : texte adapté au visiteur + tri des avis par l'IA
- #33 Acheter la carte sport d'un produit avec les coins
- #34 Accessibilité niveau 3, sur tout le site
- #42 Fiches défis à jour + dépôt de chaque défi
- #97 Corriger les erreurs sur les données Decathlon
- #98 Images, stock par taille et disponibilité atelier
- #99 Deux moules visuellement distincts et terrain interactif
- #100 Niveau 4 : toute la fiche change entre débutant et expert

## Audit 00h55 : pas à 100 %
Relu contre le texte officiel et le JSON d'origine de Decathlon. Les pages `/boutique` et les deux fiches répondent en pré-prod.

| Niveau | Estimation | Ce qui manque | Tâche |
|---|---|---|---|
| 1 Géométrie variable | ~75 % | disponibilité atelier absente (stock par taille, magasins, délai 0-48 h retirés à l'import) ; lots non sélectionnables ; aucune image | #98 |
| 2 Créativité UX | ~60 % | **erreurs sur leurs données** : tailles qui contredisent le JSON (deux tableaux affichés), « Éclairage » conseillé alors qu'il est dans la boîte, lien pièces en 404, lot épuisé utilisé comme prix « à partir de » ; terrain en deux phrases | #97, #99 |
| 3 Accessibilité (bonus) | ~70 % | lecture épurée qui ne masque rien, pas de « Écouter ce produit » sur la fiche, Lighthouse pas lancé | #34 |
| 4 IA contextuelle (bonus) | ~60 % | un encadré de 80 mots, la page ne change pas ; tri des avis indépendant du niveau | #100 |

## Rendu
- [x] Fait selon les modalités, à 05h30 le 4/12, par Frizx (dépôt sur nuitdelinfo.com).
