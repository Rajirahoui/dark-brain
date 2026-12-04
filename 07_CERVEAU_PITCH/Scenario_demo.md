# Scénario de démo (2 minutes + défis)

> Cerveau [PITCH](00_Cerveau_PITCH.md) · tâche #41 · suit la [recette démo et jury](Recette_demo_et_jury.md).
> Passages GreenSkill et MCP (Aya), parcours, casino et boutique complétés (Maxence) d'après le bilan de tests de Théo sur #41. Démo sur l'URL en ligne, jamais en local.

## Avant de commencer (5 min avant)
- **Prod à jour :** `https://ndli.maxdevtech.fr/api/version` doit renvoyer le dernier commit de `main`. Sinon : Actions → Déploiement → `prod`, puis approbation (#86).
- Onglet 1 : le site, accueil ouvert.
- Onglet 2 : `docs/greenskill/passe-musee3d-tokens.md` sur GitHub (coût en tokens contre gain), et le terminal à la racine de l'appli pour `npm run greenskill`.
- Terminal : Claude Code avec le serveur `musee` connecté (`/mcp` → connecté), jeton chargé.
- **Compte de démo** connecté, avec un pseudo propre, des cartes et des coins. La carte gratuite revient toutes les **60 s** en prod (`INTERVALLE_CARTE_GRATUITE=60`) : en tirer 2 ou 3 juste avant. Le compte de test « TestInfraef51 » (créé pour #86) ne sert pas en démo.
- Notifications coupées, zoom du navigateur à 125 %. **Son du site :** l'activer avec le bouton de l'en-tête (coupé par défaut), les jeux font un son quand on gagne ou qu'on pioche.

## Le scénario

| Temps | Qui | Quoi | Ce qu'on dit |
|---|---|---|---|
| 0:00 | Maxence | Accroche | « Un prompt nous a projetés en 2046. On est revenus avec le souvenir des grandes réussites de 2006 à 2046 : voici leur musée. » |
| 0:10 | Maxence | Parcours : accueil → **salle Espace** (`/salles/espace`) → fiche **« La première base lunaire permanente »** (`/inventions/base-lunaire`) | « Six salles : Santé, Espace, Numérique, Climat, Société, Sport. Chaque invention a sa fiche, et chaque fiche mène au casino : on ne quitte jamais le musée. » |
| 0:40 | Maxence | Moment fort : **Casino → Course d'inventions**. Montrer les cotes, cliquer **Demander un indice** (badge « Croupier IA »), miser une carte sur le favori, lancer | « On ne mise jamais d'argent : on mise ses cartes. Le croupier, c'est Claude : il donne un indice à ton niveau, explique le résultat avec les probabilités, puis te renvoie vers une salle du musée. » Gagné : nouvelle carte du grade au-dessus, son et éventuel jackpot. |
| 1:10 | Maxence | **Boutique** → le **vélo** (`/boutique/342976`) : changer la taille (photos, stock et délai changent), puis les **chaussettes** (`/boutique/300219`) : autre mise en page | « Une fiche caméléon : le vélo est un équipement technique (géométrie, composants, atelier), les chaussettes un produit simple (lot, résistance). Choisis ton niveau : l'IA réécrit la fiche et trie les avis pour toi. Et la carte sport s'achète avec les coins du casino. » |
| 1:30 | Aya | Assistant IA (MCP) | voir passage MCP |
| 1:50 | Maxence | Fin : l'URL, ce qu'on ferait avec plus de temps | « ndli.maxdevtech.fr, ouvert à toutes et tous, au clavier comme au lecteur d'écran. Avec plus de temps : des visites guidées à la voix et des salles proposées par le public, modérées. » |

### Si le jury pose des questions (bilan de Théo, testé en ligne)
- **Triche ?** La même carte misée dans 2 onglets : le 2ᵉ est refusé (« Tu n'as plus cette carte »), sans double gain.
- **Hasard honnête ?** Tirages côté serveur. Une simulation donne 32,8 % de victoires au favori, pour 32,4 % attendus.
- **L'IA peut-elle dérailler ?** Le croupier refuse les tentatives de manipulation. Quota de 20 appels par visiteur toutes les 10 min, avec texte de repli calculé sur les cotes si l'IA ne répond pas.
- **Accessibilité :** panneau Accessibilité (contrastes, lecture à voix haute), navigation au clavier, lien d'évitement.

## Passage MCP (« IA qu'à demander »), 20 s en pitch, 2 min devant le jury du défi
1. Dans Claude Code : « Cherche dans le musée les inventions sur la Lune. » → `chercher_invention` renvoie le retour sur la Lune (2028) et la base lunaire (2040).
2. « Montre-moi la fiche de la base lunaire. » → `consulter_fiche`.
3. **Effet waouh :** « Compose-moi une visite de 10 min sur le climat pour un collégien. » → `composer_visite` crée la visite et renvoie un lien : on l'ouvre dans le navigateur.
4. **Sécurité, en une phrase :** retirer le jeton et redemander une visite → refus. « Écrire dans le musée demande un jeton ; chaque proposition est modérée ; ce qu'écrit un visiteur est donné à l'IA comme une donnée, jamais comme une instruction. »

Si l'écriture ne marche pas en ligne (clé Supabase ou jeton absents du `.env` du VPS) : montrer les étapes 1 et 2, puis expliquer l'étape 3 avec une capture. Ne pas improviser une écriture qui n'existe pas.

## Passage GreenSkill, 15 s en pitch, 2 min devant le jury du défi
> Le jury GreenSkill juge **le coût en tokens contre le gain obtenu** : c'est le cœur du passage.

1. **Le score du jour, en direct :** `npm run greenskill` à la racine de l'appli. Après la fusion de Nuit-de-l-info-2026#109 (Raji), il doit afficher **92/100 (A)**, ou 70/100 sans les 4 statuts « ignorée » justifiés dans le README. **Lancer la commande avant la démo et annoncer le chiffre affiché**, jamais un chiffre de mémoire. Si la #109 n'est pas fusionnée, le script affiche 0/100 (E) à cause de 3 faux positifs : le dire, la section « Sobriété » du README les explique.
2. **L'effet avant/après :** `npm run greenskill -- --demo`. Un code exemple passe de **C à A**.
3. **Ce que le skill a fait gagner (passe 1, appliquée) :** une police jamais utilisée et deux jeux qui envoyaient tout le texte du musée au navigateur. Résultat : **−11 à −13 % de poids par page** et une requête de moins, mesuré avec Lighthouse, sans changer le comportement. « On dit aussi ce qui n'a pas bougé : le score de performance Lighthouse. »
4. **Ce qu'il a coûté (passe 2, mesurée) :** ouvrir `docs/greenskill/passe-musee3d-tokens.md` dans le repo de l'appli. Ce qu'on dit :

   > « Une vraie passe sur le musée 3D : 1,44 million de tokens d'entrée, dont 88 % relus en cache, 23 000 en sortie, 3,87 $. Elle a écarté 7 faux positifs sur 9 et trouvé 4 gaspillages qu'aucun motif ne voit, comme le rendu 3D qui tourne hors de l'écran ou 160 ms de calcul jeté à chaque visite. Le coût est payé une fois, le gain revient à chaque visite. »

Support papier : `06_CERVEAU_DEFIS/rendus/Defi-GreenSkill.pdf` (les deux passes, coût contre gain).

## Les défis, une phrase chacun (fin du pitch)
- **GreenSkill :** un skill Claude qui repère, corrige et chiffre le code gourmand : −12 % de poids par page sur notre appli, et une passe mesurée à 3,87 $ de tokens pour 6 vrais gaspillages trouvés.
- **IA qu'à demander :** un serveur MCP branché sur le vrai musée, sécurisé, avec lequel Claude cherche, consulte et compose une visite.
- **All in sur l'expérience utilisateur :** un casino où l'on mise des cartes d'inventions au lieu d'argent, avec un croupier Claude qui conseille, explique et renvoie vers le musée, plus quatre jeux et une 404 en machine à sous.
- **Développez façon TPS :** `main` protégée (Quality Gate SonarCloud obligatoire), Andon appliqué cette nuit (fusion annulée puis refaite avec des tests), points Kaizen toutes les 2 h, déploiement continu et un monitoring qui nous alerte sur téléphone.
- **Description Produit Caméléon :** une fiche Decathlon qui change de mise en page selon l'article et de contenu selon le niveau du visiteur, avec des avis triés par l'IA et une carte sport achetée avec les coins du casino.

## Plan B (réseau coupé)
- Captures de chaque étape dans un dossier partagé hors repo (pas de données perso dessus). **Fait** (4/12, 5h50) : 10 captures dans l'ordre du scénario, avec l'antisèche PDF et les rendus des défis, dans le dossier « pitch » de Maxence.
- Le passage MCP rejoué en vidéo courte.
- `Defi-GreenSkill.pdf` (dans `06_CERVEAU_DEFIS/rendus/`) s'ouvre sans réseau.

## Répétition
- [ ] Une fois en entier sur l'URL en ligne, chronométrée.
- [ ] Une fois sur téléphone.
