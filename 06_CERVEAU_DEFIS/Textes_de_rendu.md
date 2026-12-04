# Textes de rendu des défis

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md) · tâche #42 · à coller dans le formulaire de dépôt de chaque défi sur nuitdelinfo.com (avant le gel de 7h45).
> Équipe **Les Cafards du Net** (EPSI Lille) · site : https://ndli.maxdevtech.fr · code : https://github.com/Rajirahoui/Nuit-de-l-info-2026
> Liens et chiffres vérifiés le 4/12 à 4h. Si le formulaire limite la longueur, garder le **résumé** et la partie **À tester**.
> **Version PDF**, une page par défi, si le dépôt demande un fichier : `06_CERVEAU_DEFIS/rendus/Defi-<nom>.pdf`.

---

## 1. All in sur l'expérience utilisateur

**Titre :** Le Casino des inventions du Musée 2046

**Résumé :** Dans notre musée des réussites de l'Humanité (2006-2046), chaque invention devient une carte à collectionner. On ne mise jamais d'argent : on mise ses cartes. Un croupier IA (Claude) donne des indices adaptés au joueur, explique chaque résultat et recommande une salle du musée. Le jeu ramène vers le musée au lieu de le remplacer.

**Mécanique casino détournée :**
- Cartes d'inventions à **5 grades** (Commune, Rare, Épique, Légendaire, Mythique), une carte gratuite à intervalle régulier.
- **Course d'inventions** : cotes calculées et affichées avant la mise, tirage pondéré côté serveur. On gagne une carte du grade au-dessus, on perd la carte misée.
- 3 autres jeux : **Bluff** (le croupier IA bluffe-t-il ?), **Blackjack des dates** (deviner les années), **Jackpot de parcours**.

**IA utile, pas décorative :** le croupier IA (route `/api/ia`, Claude) donne un indice avant la mise selon le niveau du joueur, explique la course et les probabilités après, et recommande la salle du musée liée à l'invention. Sans IA, un texte de repli calculé sur les cotes s'affiche. Le badge « Croupier IA » montre quand c'est vraiment Claude qui parle.

**Références casino (bonus) :** page 404 « Rien ne va plus » en machine à sous qui tombe toujours sur 4 · 0 · 4, tapis de jeu, cartes Mythiques fêtées, sons.

**À tester (1 min, en ligne, rien à installer) :**
1. https://ndli.maxdevtech.fr/casino
2. Créer un compte sur https://ndli.maxdevtech.fr/compte, puis tirer sa carte gratuite dans **Ma collection**.
3. **Course d'inventions** → « Demander un indice » → miser → lancer.
4. Taper une adresse qui n'existe pas, par exemple https://ndli.maxdevtech.fr/rien-ne-va-plus.

---

## 2. IA qu'à demander (serveur MCP)

**Titre :** Le serveur MCP du Musée 2046, branché sur le vrai site

**Résumé :** Un assistant IA (Claude Code, Claude Desktop, claude.ai) peut chercher dans le musée, lire une fiche avec son lien sur le site, démasquer une fausse invention, proposer une invention et composer une visite guidée. C'est le vrai site, pas une démo à part : `https://ndli.maxdevtech.fr/api/mcp` (HTTP).

**5 tools reliés au site :**
| Tool | Ce qu'il fait | Accès |
|---|---|---|
| `chercher_invention` | recherche par mot-clé, année, salle | ouvert |
| `consulter_fiche` | fiche complète d'une invention, avec son lien | ouvert |
| `demasquer_bobard` | dit si une « invention » est vraiment au musée | ouvert |
| `proposer_invention` | propose une invention, publiée seulement après modération | jeton + confirmation |
| `composer_visite` | compose une visite (thème, durée, public) et la publie | jeton + confirmation |

**Sécurité :**
- **Pas d'écriture sans jeton** (`Authorization: Bearer`, comparaison à temps constant).
- **Confirmation en deux temps :** le premier appel montre un aperçu et un code sans rien écrire. Le code est un HMAC lié aux arguments, valable 10 min.
- **Modération :** pas de liens, de HTML, de coordonnées, de texte tout en majuscules. Une proposition reste « en attente » jusqu'à relecture.
- **Entrées bornées :** longueurs maximales, identifiants validés.
- **Protection contre l'injection de prompt :** tout texte de visiteur renvoyé à l'IA est balisé comme donnée, jamais comme consigne.
- Couvert par des tests automatiques (`securite.test.ts`, `serveur.test.ts`…).

**À tester (lecture, sans jeton) :**
- claude.ai : Réglages → Connecteurs → Ajouter un connecteur personnalisé → `https://ndli.maxdevtech.fr/api/mcp`
- Claude Code : `claude mcp add --transport http musee https://ndli.maxdevtech.fr/api/mcp`
- Demander : « Est-ce que la téléportation est au musée ? » ou « Compose-moi une visite de 10 min sur le climat pour un collégien. » (écriture : jeton fourni au jury sur demande)

**README :** https://github.com/Rajirahoui/Nuit-de-l-info-2026/blob/main/src/app/api/mcp/README.md

---

## 3. Description Produit Caméléon (Decathlon)

**Titre :** La boutique du Musée 2046 : une fiche produit qui change selon l'article et le visiteur

**Résumé :** À partir des deux JSON Decathlon fournis, la boutique du musée affiche une fiche qui change de mise en page, de discours et de fonctions selon l'article (chaussettes de tennis en lot, vélo gravel technique) et selon le niveau du visiteur. Chaque produit a un volet « en 2046 » qui renvoie vers une salle du musée, et sa carte sport s'achète avec les coins gagnés au casino.

**Niveau 1 · mise en page à géométrie variable :** le gabarit est détecté depuis le JSON. Le **produit simple** (chaussettes) met en avant le lot, le prix à la paire, la résistance et l'entretien. L'**équipement technique** (vélo) met en avant la géométrie et le guide des tailles, les composants et l'atelier (entretien, notice, garantie, pièces détachées).

**Niveau 2 · créativité UX et sport :** chercheur de taille selon la stature, accessoires, seconde vie, mise en situation « Sur le terrain » (route, gravier, boue). L'ordre des blocs suit le gabarit : l'usage d'abord pour le quotidien, la technique d'abord pour l'équipement.

**Niveau 3 (bonus) · accessibilité :** HTML sémantique (une section titrée par bloc, tableau des tailles avec en-têtes, liens explicites), navigation au clavier, et un panneau d'accessibilité sur tout le site (contrastes, lecture à voix haute).

**Niveau 4 (bonus) · IA contextuelle, pas un chatbot :** le visiteur choisit son niveau (débutant…confirmé). Toute la fiche s'adapte : texte réécrit par l'IA, caractéristiques et composants mis en avant, et **avis clients triés par l'IA** du plus utile au moins utile pour ce niveau, avec un résumé.

**À tester :**
- https://ndli.maxdevtech.fr/boutique
- Produit simple : https://ndli.maxdevtech.fr/boutique/300219
- Équipement technique : https://ndli.maxdevtech.fr/boutique/342976
- Changer le niveau du visiteur sur une fiche et regarder la fiche, le texte et l'ordre des avis changer.

---

## 4. GreenSkill

**Titre :** `/greenskill-analyser`, le skill Claude qui repère, corrige et chiffre le code gourmand

**Résumé :** Un skill Claude Code, inspiré de la maquette Infoscope Green, qui analyse le code du projet, note la sobriété (score sur 100 et lettre A à E), fait confirmer chaque détection, applique la correction sur accord, relance les tests et chiffre le gain. Il se déclenche par `/greenskill-analyser` ou par une demande comme « réduis la consommation de src/app/casino ».

**Ce qu'il détecte :** requêtes en boucle, setState pendant le rendu, imports entiers, boucles imbriquées, chaînes concaténées en boucle, avec un modèle de correction avant/après par règle.

**Gain prouvé sur notre projet** (passe du 3/12, build de production, Lighthouse mobile, même machine) :
| Page | Poids transféré | Requêtes | Polices |
|---|---|---|---|
| `/` | 199 → 175 Ko (−12 %) | 12 → 11 | 2 → 1 |
| `/casino/blackjack` | 206 → 181 Ko (−12 %) | 13 → 12 | 2 → 1 |
| `/casino/jackpot` | 207 → 181 Ko (−13 %) | 13 → 12 | 2 → 1 |

Les corrections : une police téléchargée sur chaque page sans être utilisée, et des pages de jeux qui envoyaient au navigateur le texte des 30 inventions pour n'en afficher que le titre et l'année. Comportement des jeux inchangé, vérifié par des tests.

**Transparence :** le score du script change à chaque fusion (48/100, D, le 4/12 à 1h15, à cause du moteur 3D arrivé dans la nuit ; 78/100, B, sans lui). Le README explique chaque détection restante.

**À tester :**
1. `git clone https://github.com/Rajirahoui/Nuit-de-l-info-2026 && cd Nuit-de-l-info-2026 && npm ci`
2. `claude`, puis : « réduis la consommation de src/app/casino »
3. Sans Claude : `npm run greenskill -- --demo` (un code exemple passe de C à A).

**Skill :** https://github.com/Rajirahoui/Nuit-de-l-info-2026/tree/main/.claude/skills/greenskill-analyser

---

## 5. Développez façon TPS

**Rien à déposer :** le rendu est le repo lui-même, suivi par le classement (https://haingue.github.io/nuitdelinfo2026/). À vérifier seulement : l'équipe y apparaît bien comme **éligible** au gel de 7h45.

Si un texte est demandé quand même :

> Repo public `Rajirahoui/Nuit-de-l-info-2026`, appel du workflow Toyota conforme, `main` protégée (PR obligatoire, checks Build et Lint + tests, Quality Gate SonarCloud bloquante). Règle Andon appliquée : quand la gate de `main` est passée au rouge à 01h06 (code 3D non couvert), l'équipe a annulé la fusion et l'a refaite avec des tests. Tests Vitest avec couverture LCOV, points Kaizen toutes les 2 h dans `KAIZEN.md`, déploiement continu (pré-prod automatique, prod validée), et un monitoring qui alerte l'équipe sur téléphone avant que la gate ou le rythme ne coûtent des points.

---

## Après chaque dépôt
Cocher la case « Fait selon les modalités » dans la fiche du défi (`06_CERVEAU_DEFIS/<défi>.md`), avec l'heure et le pseudo.
