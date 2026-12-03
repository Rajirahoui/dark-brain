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

## État à 22h30

| Exigence | État | Où |
|---|---|---|
| Serveur MCP en HTTP, branché sur le vrai site | ✅ en ligne en preprod : `https://preprod.ndli.maxdevtech.fr/api/mcp` répond | `src/app/api/mcp/route.ts` (#25) |
| Au moins 3 tools reliés au site | ❌ **2 seulement** : `chercher_invention`, `consulter_fiche` | `serveur.ts` (#25) |
| Au moins un tool qui agit | ❌ **manque** : `proposer_invention`, `composer_visite` attendus de #27 | #27 (ouverte) |
| Noms et descriptions clairs | ✅ | `serveur.ts` |
| README pour brancher un client | ✅ Claude Code et Claude Desktop en 3 étapes | `src/app/api/mcp/README.md` (#28), README de l'appli |
| Sécurité (bonus) | ✅ jeton pour écrire, modération, longueurs, balisage contre l'injection de prompt | `securite.ts` (#28), tests |
| En ligne en prod | ❌ `https://ndli.maxdevtech.fr/api/mcp` renvoie 404 (nginx) : à régler par l'infra | — |

**Sans #27, le défi n'est pas recevable** (3 tools dont un qui agit). C'est la priorité du défi.

## À dire au jury
Le musée se consulte et s'enrichit depuis Claude : on cherche une invention, on lit sa fiche, on propose une invention (jamais publiée sans modération) et on compose une visite. L'écriture demande un jeton, chaque texte est modéré, et ce qu'écrit un visiteur est passé à l'IA comme une donnée, jamais comme une instruction.

## Dépôt : check-list
- [ ] #27 fusionnée : 4 tools listés par `tools/list` en ligne.
- [ ] `https://ndli.maxdevtech.fr/api/mcp` répond en prod (sinon déposer l'adresse preprod).
- [ ] Vérifier sur la page du défi où et sous quelle forme déposer.
- [ ] Déposer : adresse MCP + lien du repo + lien du README client (`src/app/api/mcp/README.md`).
- [ ] Ne jamais déposer le jeton : le jury teste l'écriture en démo, ou on lui donne un jeton à part.

## Rendu
- [ ] Fait selon les modalités, à <heure>, par <pseudo>.
