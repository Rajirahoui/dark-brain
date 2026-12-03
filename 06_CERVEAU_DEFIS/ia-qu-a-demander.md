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
- #86 Mettre main en prod et vérifier le .env de prod
- #91 Confirmation en deux temps avant toute écriture
- #92 Brancher la protection contre l'injection de prompt et borner les entrées
- #93 Tool demasquer_bobard et liens cliquables vers les fiches

## État à 23h

| Exigence | État | Où |
|---|---|---|
| Serveur MCP en HTTP, branché sur le vrai site | ✅ en ligne en preprod : `https://preprod.ndli.maxdevtech.fr/api/mcp` répond | `src/app/api/mcp/route.ts` (#25) |
| Au moins 3 tools reliés au site | ✅ **4** : `chercher_invention`, `consulter_fiche`, `proposer_invention`, `composer_visite` | `serveur.ts` (#25, #27) |
| Au moins un tool qui agit | ✅ **2** : proposition enregistrée « en attente » ; visite enregistrée, avec son lien `/visites/<id>` | `actions.ts`, `src/app/visites/` (#27) |
| Noms et descriptions clairs | ✅ | `serveur.ts` |
| README pour brancher un client | ✅ Claude Code et Claude Desktop en 3 étapes | `src/app/api/mcp/README.md` (#28), README de l'appli |
| Sécurité (bonus) | ✅ jeton pour écrire, modération, longueurs, balisage contre l'injection de prompt | `securite.ts` (#28), tests |
| En ligne en prod | ✅ depuis 00h40 : `initialize` répond en prod (commit `cf2f9f4`, en retard sur `main` : #86) | — |

**Le défi est recevable** (4 tools, dont 2 qui agissent). Reste côté infra : `SUPABASE_SECRET_KEY` + `MCP_JETON` dans le `.env` de **prod** (testé seulement en pré-prod), sinon l'écriture répond « réessaie » (#86).

## Audit 00h55 : pas à 100 %
Relu contre le texte officiel ; tools appelés en ligne sur pré-prod et prod.

| Critère officiel | État | Tâche |
|---|---|---|
| Confirmation avant une action sensible | ❌ une phrase dans la description de `proposer_invention`, rien pour `composer_visite`, rien côté serveur | #91 |
| Protection contre l'injection de prompt | ❌ `commeDonnee()` n'est appelée nulle part, alors que les README l'annoncent | #92 |
| Vérification des entrées | ⚠️ `id` et `motCle` sans longueur max ; `consulter_fiche` renvoie l'id brut à l'IA | #92 |
| Usage malin, effet « waouh » | ❌ rien d'inattendu (`prompts/list`, `resources/list` vides) | #93 |
| README | ⚠️ deux README qui divergent ; parle de nginx, c'est Apache | #92 |

## À dire au jury
Le musée se consulte et s'enrichit depuis Claude : on cherche une invention, on lit sa fiche, on propose une invention (jamais publiée sans modération) et on compose une visite. L'écriture demande un jeton, chaque texte est modéré, et ce qu'écrit un visiteur est passé à l'IA comme une donnée, jamais comme une instruction (vrai seulement après #92).

## Dépôt : check-list
- [x] #27 fusionnée : 4 tools (vérifier `tools/list` en ligne après le déploiement).
- [x] Tester en ligne avec le jeton (pré-prod, 23h) : `tools/list` renvoie les 4 tools ; `composer_visite` (climat, 10 min, collégien) enregistre la visite et son lien ouvre la page avec 5 étapes.
- [x] `https://ndli.maxdevtech.fr/api/mcp` répond en prod (00h40).
- [ ] Écriture testée en prod avec le jeton, après #86.
- [ ] Vérifier sur la page du défi où et sous quelle forme déposer.
- [ ] Déposer : adresse MCP + lien du repo + lien du README client (`src/app/api/mcp/README.md`).
- [ ] Ne jamais déposer le jeton : le jury teste l'écriture en démo, ou on lui donne un jeton à part.

## Rendu
- [ ] Fait selon les modalités, à <heure>, par <pseudo>.
