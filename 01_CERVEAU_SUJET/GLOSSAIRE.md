# Glossaire et périmètre

> Fichier du cerveau SUJET · hub : [Cerveau SUJET](00_Cerveau_SUJET.md) · tâche #11
> Un mot = un sens, partout : dans l'appli, le code, les issues et le pitch. Le nom de code est celui à utiliser dans `app/` (types, fonctions, tables).

## Le musée

| Mot | Nom de code | Sens |
|---|---|---|
| **Musée** | — | L'appli entière : le musée des réussites de l'Humanité, de 2006 à 2046. Ouvert à tous, accessible au plus grand nombre. |
| **Salle** | `Salle` | Une salle thématique du musée (santé, climat, espace, numérique, sport, société…). Elle regroupe des inventions. Il y en a 6. |
| **Invention** | `Invention` | Une réussite de l'Humanité entre 2006 et 2046. Elle a un titre, une année, une salle, un impact et un texte court. Environ 30 au total. |
| **Année** | `annee` | Année de l'invention, de 2006 à 2046. Les années après 2026 viennent du « souvenir » de 2046. |
| **Impact** | `impact` | Note de 1 à 4 de l'effet de l'invention sur l'Humanité. Elle fixe le grade de sa carte. |
| **Fiche invention** | — | La page de détail d'une invention : année, salle, impact, grade, histoire, liens « salle » et « jouer cette carte ». |
| **Visiteur** | — | Toute personne qui ouvre le musée, avec ou sans compte. |
| **Visite** | `Visite` | Un parcours dans le musée, composé selon un thème, une durée et un public. Elle a sa page `/visites/<id>`. L'assistant MCP ou le Jackpot de parcours la composent. |
| **Parcours principal** | — | Accueil → choix d'une salle → liste des inventions → fiche invention. C'est ce que le jury doit voir marcher à 23h. |

## Le casino des inventions

| Mot | Nom de code | Sens |
|---|---|---|
| **Carte** | `Carte` | Une invention sous forme de carte à collectionner. Une carte = une invention. |
| **Grade** | `grade` | Rang d'une carte, donné par l'impact : 1 = **Commune**, 2 = **Rare**, 3 = **Épique**, 4 = **Légendaire**. Au-dessus : **Mythique**. |
| **Carte Mythique** | — | Grade hors échelle. Deux cartes seulement : **Claude** et **CGI**. Les gagner rapporte 1 000 coins. |
| **Collection** | `collection` | Les cartes qu'un joueur possède, gardées en base avec son compte. |
| **Coin** | `coins` | Monnaie du jeu, gagnée au casino, dépensée à la boutique. **Aucun argent réel**, ni à l'entrée ni à la sortie. |
| **Tirage gratuit** | `tirageGratuit` | Une carte offerte quand l'intervalle est écoulé. Le grade est tiré au hasard, selon une probabilité par grade. |
| **Intervalle** | `intervalle` | Temps entre deux tirages gratuits, réglé en config : 1 min pour la démo, 24 h en vrai. Contrôlé côté serveur. |
| **Joueur** | — | Un visiteur connecté qui joue. Il lui faut un compte pour garder sa collection et ses coins. |
| **Jeu** | `jeux/<jeu>` | Une mécanique de casino où l'on mise une carte. Le premier jeu est la course d'inventions. |
| **Mise** | `mise` | La carte qu'un joueur engage dans un jeu. Gagner rapporte une carte de grade supérieur ; perdre fait perdre la carte misée. |
| **Course d'inventions** | `course` | Le jeu principal : plusieurs inventions courent, leurs chances dépendent de leurs stats (impact, année, grade). |
| **Cote** | `cote` | Les chances d'une invention dans un jeu, calculées et affichées **avant** la mise. |
| **Tirage pondéré** | — | Le hasard d'un jeu, côté serveur, qui respecte les cotes affichées. |
| **Croupier IA** | `croupier` | L'IA du casino : indices adaptés au niveau avant la mise, explication de l'invention et des probabilités après, salle recommandée ensuite. Ce n'est pas un chatbot. |

Autres jeux, si le temps le permet : **Roue du Temps** (miser sur l'année), **Bluff « vrai ou faux futur »** (vraie invention ou inventée par l'IA), **Blackjack des dates** (cumuler les écarts d'années sans dépasser 21), **Jackpot de parcours** (3 rouleaux qui composent une visite).

## La boutique

| Mot | Nom de code | Sens |
|---|---|---|
| **Boutique** | `boutique` | La boutique du musée, bâtie sur le JSON produits fourni par le défi Caméléon. |
| **Produit** | `Produit` | Un article de la boutique (produit simple ou équipement technique). |
| **Fiche caméléon** | — | La page produit dont la mise en page s'adapte à l'article : lots et résistance pour un produit simple ; géométrie, composants et atelier pour un équipement technique. |
| **Volet « en 2046 »** | — | Partie de la fiche produit : l'invention du musée qui a transformé ce produit, avec un lien vers sa salle. |
| **Carte sport** | — | La carte d'invention liée à un produit. On l'achète avec des coins depuis la boutique. |

## L'assistant IA (MCP)

| Mot | Nom de code | Sens |
|---|---|---|
| **Assistant** | — | Une IA externe (Claude Desktop, Claude Code) branchée au musée par le serveur MCP. |
| **Serveur MCP** | `api/mcp` | Le point d'entrée HTTP qui donne des tools à l'assistant. |
| **Tool** | — | Une action offerte à l'assistant : `chercher_invention`, `consulter_fiche`, `proposer_invention`, `composer_visite`. |
| **Proposition** | — | Une invention proposée par un assistant ou un visiteur. Elle reste **en attente** et n'est publiée qu'après **modération**. |
| **Jeton** | — | Clé exigée pour les tools qui écrivent. Sans jeton, l'appel est refusé. |

## L'équipe et la nuit

| Mot | Sens |
|---|---|
| **Palier** | Priorité d'une tâche : 🟢 doit marcher à 23h · 🟡 entre 23h et 4h · 🔴 peut sauter à 4h sans casser la démo. |
| **Défi** | Un défi partenaire de la Nuit, avec ses modalités de rendu. Nous en visons 5 (voir le cerveau DÉFIS). |
| **Andon** | Quality Gate SonarCloud rouge : l'auteur de la PR répare avant tout, personne ne merge par-dessus. |
| **Kaizen** | Point d'amélioration toutes les 2 h, noté dans `KAIZEN.md`. |
| **GreenSkill** | Le skill Claude `/greenskill-analyser` qui détecte, corrige et chiffre le code gourmand (défi GreenSkill). |

## Périmètre

La colonne suit le palier des tâches. Le cerveau SUJET peut déplacer une ligne : à 23h on coupe dans « Ensuite », au gel de 3h dans les 🔴.

| MVP (🟢, doit marcher à 23h) | Ensuite (🟡, entre 23h et 4h) | Hors périmètre |
|---|---|---|
| Site en ligne depuis `main`, CI, Quality Gate, couverture | Assistant MCP : `proposer_invention`, `composer_visite`, jeton, README | Argent réel, paiement, vraie vente |
| Parcours principal : accueil, salles, fiche invention | Accessibilité niveau 3 sur tout le site | Un chatbot généraliste |
| 6 salles, environ 30 inventions, cartes Claude et CGI | Boutique niveau 2 (tailles, seconde vie, « en 2046 ») et niveau 4 (IA) | Publier une proposition sans modération |
| Comptes, collection et coins en base | Acheter la carte sport avec des coins | Les deux autres sujets du PDF |
| Tirage gratuit, course d'inventions, croupier IA | Easter eggs casino (404, sons) | Une appli mobile native |
| Boutique niveau 1 (fiche caméléon) | Skill GreenSkill + passe sur l'appli | Les inventions après 2046 |
| Route `/api/ia`, MCP `chercher_invention` et `consulter_fiche` | Pitch, fiches défis, points Kaizen | |
| Script GreenSkill (score, note A–E) | 🔴 Autres jeux : Roue du Temps, Bluff, Blackjack des dates, Jackpot de parcours | |
