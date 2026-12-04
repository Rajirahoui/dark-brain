# Défi : IA qu'à demander

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `ia-qu-a-demander.md`.

- **Partenaire :** Cyberg
- **Lien :** https://www.nuitdelinfo.com/defis/01a21d6c-59ac-7989-829e-9b1e89e6bf0b
- **Propriétaire :** Aya (`ayahandiri`), en renfort via #42
- **Label des tâches :** `defi:ia-qu-a-demander`
- **Objectif :** gagner (un seul lauréat, 17 équipes inscrites).

## Ce qui est demandé
Un serveur MCP branché sur le vrai site du musée, pas une démo à part, pour qu'un assistant IA puisse chercher, consulter et agir. Nos tools : chercher une invention, consulter une fiche, proposer une invention (modérée), composer une visite. Démo : une visite composée en direct dans Claude.

## Modalités de rendu (exactes)
- **Format :** serveur MCP avec au moins 3 tools réellement reliés au site, dont au moins un qui agit ; noms et descriptions clairs ; README pour brancher un client. Bonus : en ligne (HTTP), sécurité, usage original.
- **Où déposer :** non précisé sur la page, à vérifier sur le site dès 18h.
- **Heure limite :** non précisée, au plus tard le gel de 7h45.

## Critères du jury
- Intégration au site
- Utilité des tools
- Sécurité (authentification, validation, confirmation avant action, protection contre l'injection de prompt)
- Effet « waouh » de la démo

## Tâches
- #25 MCP en HTTP : tools chercher et consulter (TDD)
- #27 MCP actions : proposer une invention + composer une visite
- #28 MCP sécurité + README client
- #42 Fiches défis à jour + dépôt de chaque défi

## État à 23h

| Exigence | État | Où |
|---|---|---|
| Serveur MCP en HTTP, branché sur le vrai site | ✅ en ligne en preprod : `https://preprod.ndli.maxdevtech.fr/api/mcp` répond | `src/app/api/mcp/route.ts` (#25) |
| Au moins 3 tools reliés au site | ✅ **4** : `chercher_invention`, `consulter_fiche`, `proposer_invention`, `composer_visite` | `serveur.ts` (#25, #27) |
| Au moins un tool qui agit | ✅ **2** : proposition enregistrée « en attente » ; visite enregistrée, avec son lien `/visites/<id>` | `actions.ts`, `src/app/visites/` (#27) |
| Noms et descriptions clairs | ✅ | `serveur.ts` |
| README pour brancher un client | ✅ Claude Code et Claude Desktop en 3 étapes | `src/app/api/mcp/README.md` (#28), README de l'appli |
| Sécurité (bonus) | ✅ jeton pour écrire, modération, longueurs, balisage contre l'injection de prompt | `securite.ts` (#28), tests |
| En ligne en prod | ❌ `https://ndli.maxdevtech.fr/api/mcp` renvoie 404 (nginx) : à régler par l'infra | — |

**Le défi est recevable** (4 tools, dont 2 qui agissent). Reste côté infra : la prod (404), et `SUPABASE_SECRET_KEY` + `MCP_JETON` dans le `.env` du VPS, sinon l'écriture répond « réessaie ».

## État à 5h20 (vérifié en prod par Johan)

- La prod sert `50a58ee`, qui contient la confirmation en deux temps et la protection contre l'injection (#91, #92) : le déploiement en attente signalé à 4h15 est passé.
- `https://ndli.maxdevtech.fr/api/mcp` répond : `tools/list` renvoie les **5** tools (`demasquer_bobard` en plus, #93).
- Lecture sans jeton : `demasquer_bobard` sur « téléportation » répond « Bobard démasqué ».
- Écriture sans jeton refusée : `composer_visite` répond qu'il faut un jeton (`Authorization: Bearer`).

## À dire au jury
Le musée se consulte et s'enrichit depuis Claude : on cherche une invention, on lit sa fiche, on propose une invention (jamais publiée sans modération) et on compose une visite. L'écriture demande un jeton, chaque texte est modéré, et ce qu'écrit un visiteur est passé à l'IA comme une donnée, jamais comme une instruction.

## Dépôt : check-list
- [x] #27 fusionnée : 4 tools (vérifier `tools/list` en ligne après le déploiement).
- [x] Tester en ligne avec le jeton (pré-prod, 23h) : `tools/list` renvoie les 4 tools ; `composer_visite` (climat, 10 min, collégien) enregistre la visite et son lien ouvre la page avec 5 étapes.
- [x] `https://ndli.maxdevtech.fr/api/mcp` répond en prod, 5 tools (vérifié à 5h20).
- [ ] Vérifier sur la page du défi où et sous quelle forme déposer.
- [ ] Déposer : adresse MCP + lien du repo + lien du README client (`src/app/api/mcp/README.md`).
- [ ] Ne jamais déposer le jeton : le jury teste l'écriture en démo, ou on lui donne un jeton à part.

## Rendu
- [x] Fait selon les modalités, à 05h30 le 4/12, par Frizx (dépôt sur nuitdelinfo.com).
