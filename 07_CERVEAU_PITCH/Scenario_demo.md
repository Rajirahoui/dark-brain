# Scénario de démo (2 minutes + défis)

> Cerveau [PITCH](00_Cerveau_PITCH.md) · tâche #41 · suit la [recette démo et jury](Recette_demo_et_jury.md).
> Squelette à compléter par l'équipe ; passages GreenSkill et MCP prêts. Démo sur l'URL en ligne, jamais en local.

## Avant de commencer (5 min avant)
- Onglet 1 : le site, accueil ouvert.
- Onglet 2 : `rapport-greenskill.html`, déjà produit (voir plus bas).
- Terminal : Claude Code avec le serveur `musee` connecté (`/mcp` → connecté), jeton chargé.
- Compte de démo connecté, avec des cartes et des coins (pas de « test test 123 »).
- Son coupé, notifications coupées, zoom du navigateur à 125 %.

## Le scénario

| Temps | Qui | Quoi | Ce qu'on dit |
|---|---|---|---|
| 0:00 | *à remplir* | Accroche | « Un prompt nous a projetés en 2046. On est revenus avec le souvenir des grandes réussites de 2006 à 2046 : voici leur musée. » |
| 0:10 | *à remplir* | Parcours : accueil → une salle → une fiche invention | *à compléter quand les pages salles et fiches (#16, #17) sont en ligne* |
| 0:40 | *à remplir* | Moment fort : casino, course d'inventions, cotes, croupier IA | *à compléter avec #20, #21, #23* |
| 1:10 | *à remplir* | Boutique caméléon + volet « en 2046 » | *à compléter avec #24, #31* |
| 1:30 | Aya | Assistant IA (MCP) | voir passage MCP |
| 1:50 | *à remplir* | Fin : l'URL, ce qu'on ferait avec plus de temps | « ndli.maxdevtech.fr, ouvert à toutes et tous. » |

## Passage MCP (« IA qu'à demander »), 20 s en pitch, 2 min devant le jury du défi
1. Dans Claude Code : « Cherche dans le musée les inventions sur la Lune. » → `chercher_invention` renvoie le retour sur la Lune (2028) et la base lunaire (2040).
2. « Montre-moi la fiche de la base lunaire. » → `consulter_fiche`.
3. **Effet waouh :** « Compose-moi une visite de 10 min sur le climat pour un collégien. » → `composer_visite` crée la visite et renvoie un lien : on l'ouvre dans le navigateur.
4. **Sécurité, en une phrase :** retirer le jeton et redemander une visite → refus. « Écrire dans le musée demande un jeton ; chaque proposition est modérée ; ce qu'écrit un visiteur est donné à l'IA comme une donnée, jamais comme une instruction. »

Si l'écriture ne marche pas en ligne (clé Supabase ou jeton absents du `.env` du VPS) : montrer les étapes 1 et 2, puis expliquer l'étape 3 avec une capture. Ne pas improviser une écriture qui n'existe pas.

## Passage GreenSkill, 15 s en pitch, 2 min devant le jury du défi
1. Taper `/greenskill-analyser` dans Claude Code, sur le repo de l'appli.
2. Le skill lance l'analyse : note **A, 100/100**. « Le script ne trouve aucun motif gourmand. »
3. Montrer la **passe guidée** : 3 gaspillages trouvés quand même (une police jamais utilisée, deux jeux qui envoyaient tout le texte du musée au navigateur), corrigés sans changer le comportement.
4. Ouvrir `rapport-greenskill.html` et le tableau du README : **−11 à −13 % de poids par page, une requête de moins**. « On dit aussi ce qui n'a pas bougé : le score de performance Lighthouse. »

Produire le rapport avant la démo, à la racine de l'appli :
```bash
npm run -s greenskill -- --json > .greenskill/resultat.json && node .claude/skills/greenskill-analyser/rapport.mjs
```

## Les défis, une phrase chacun (fin du pitch)
- **GreenSkill :** un skill Claude qui repère, corrige et chiffre le code gourmand, passé sur notre propre appli avec une mesure avant/après.
- **IA qu'à demander :** un serveur MCP branché sur le vrai musée, sécurisé, avec lequel Claude cherche, consulte et compose une visite.
- **All in sur l'expérience utilisateur :** *à remplir (casino)*
- **Développez façon TPS :** *à remplir (Andon, Kaizen, Quality Gate SonarCloud)*
- **Description Produit Caméléon :** *à remplir (boutique)*

## Plan B (réseau coupé)
- Captures de chaque étape dans un dossier partagé hors repo (pas de données perso dessus).
- Le passage MCP rejoué en vidéo courte.
- `rapport-greenskill.html` s'ouvre sans réseau.

## Répétition
- [ ] Une fois en entier sur l'URL en ligne, chronométrée.
- [ ] Une fois sur téléphone.
