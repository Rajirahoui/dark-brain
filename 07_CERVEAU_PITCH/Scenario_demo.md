# Scénario de démo (2 minutes + défis)

> Cerveau [PITCH](00_Cerveau_PITCH.md) · tâche #41 · suit la [recette démo et jury](Recette_demo_et_jury.md).
> Passages GreenSkill et MCP (Aya), parcours, casino et boutique complétés (Maxence) d'après le bilan de tests de Théo sur #41. Démo sur l'URL en ligne, jamais en local.

## Avant de commencer (5 min avant)
- **Prod à jour :** `https://ndli.maxdevtech.fr/api/version` doit renvoyer le dernier commit de `main`. Sinon : Actions → Déploiement → `prod`, puis approbation (#86).
- Onglet 1 : le site, accueil ouvert.
- Onglet 2 : `rapport-greenskill.html`, déjà produit (voir plus bas).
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
1. Taper `/greenskill-analyser` dans Claude Code, sur le repo de l'appli.
2. Le skill lance l'analyse et affiche le score du jour. **Attention :** depuis l'arrivée du musée 3D, il est à **48/100 (D)** (78/100, B, sans le moteur 3D, voir README). Ne pas annoncer « A, 100/100 ». Pour l'effet avant/après, lancer plutôt `npm run greenskill -- --demo` : un code exemple passe de **C à A**.
3. Montrer la **passe guidée** : 3 gaspillages trouvés quand même (une police jamais utilisée, deux jeux qui envoyaient tout le texte du musée au navigateur), corrigés sans changer le comportement.
4. Ouvrir `rapport-greenskill.html` et le tableau du README : **−11 à −13 % de poids par page, une requête de moins**. « On dit aussi ce qui n'a pas bougé : le score de performance Lighthouse. »

Produire le rapport avant la démo, à la racine de l'appli :
```bash
npm run -s greenskill -- --json > .greenskill/resultat.json && node .claude/skills/greenskill-analyser/rapport.mjs
```

## Les défis, une phrase chacun (fin du pitch)
- **GreenSkill :** un skill Claude qui repère, corrige et chiffre le code gourmand, passé sur notre propre appli avec une mesure avant/après.
- **IA qu'à demander :** un serveur MCP branché sur le vrai musée, sécurisé, avec lequel Claude cherche, consulte et compose une visite.
- **All in sur l'expérience utilisateur :** un casino où l'on mise des cartes d'inventions au lieu d'argent, avec un croupier Claude qui conseille, explique et renvoie vers le musée, plus quatre jeux et une 404 en machine à sous.
- **Développez façon TPS :** `main` protégée (Quality Gate SonarCloud obligatoire), Andon appliqué cette nuit (fusion annulée puis refaite avec des tests), points Kaizen toutes les 2 h, déploiement continu et un monitoring qui nous alerte sur téléphone.
- **Description Produit Caméléon :** une fiche Decathlon qui change de mise en page selon l'article et de contenu selon le niveau du visiteur, avec des avis triés par l'IA et une carte sport achetée avec les coins du casino.

## Plan B (réseau coupé)
- Captures de chaque étape dans un dossier partagé hors repo (pas de données perso dessus).
- Le passage MCP rejoué en vidéo courte.
- `rapport-greenskill.html` s'ouvre sans réseau.

## Répétition
- [ ] Une fois en entier sur l'URL en ligne, chronométrée.
- [ ] Une fois sur téléphone.
