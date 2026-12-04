# Défi : GreenSkill

> Cerveau [DÉFIS](00_Cerveau_DEFIS.md). Copié par `/sujet` en `greenskill.md`.

- **Partenaire :** Salvia Développement
- **Lien :** https://www.nuitdelinfo.com/defis/01a21f23-42c9-7c60-89c8-11ec0c8b6ee4
- **Propriétaire :** Aya (`ayahandiri`), en renfort via #42
- **Label des tâches :** `defi:greenskill`
- **Objectif :** gagner (un seul lauréat, 10 équipes inscrites).

## Ce qui est demandé
Un ou plusieurs skills Claude qui repèrent et corrigent, pendant le développement, le code qui gaspille des ressources (mémoire, CPU, réseau), appliqués au code de notre projet. Notre version s'inspire de la maquette Infoscope Green V3 : score /100 et note A–E, recommandations classées avec gain chiffré, avant/après, historique.

## Modalités de rendu (exactes)
- **Format :** un skill, déclenché par une demande de « réduire la consommation » ou par `/greenskill-analyser`.
- **Où déposer :** non précisé sur la page, à vérifier sur le site dès 18h.
- **Heure limite :** non précisée, au plus tard le gel de 7h45.

## Critères du jury
- Non détaillés sur la page. On vise : détections justes, corrections appliquées, gain prouvé par une mesure avant/après.

## Tâches
- #26 Script GreenSkill : 4 familles, score /100, note A–E, gain (TDD)
- #29 Skill greenskill-analyser + rapport HTML style Infoscope
- #30 Passe GreenSkill sur l'appli + mesure avant/après
- #42 Fiches défis à jour + dépôt de chaque défi
- #88 Supprimer les faux positifs et remettre un score honnête dans le README
- #89 Le skill vise une portion de code et corrige avec des avant/après
- #90 Règles mémoire et entrées-sorties, et démo avant/après rejouable

## Ce qu'on a livré (état à 22h30)
Tout est sur `main` de `Rajirahoui/Nuit-de-l-info-2026`.

| Pièce | Où | Preuve |
|---|---|---|
| Détecteur : 4 familles (réseau, re-rendus, poids, algorithmes), score /100, note A–E | `outils/greenskill/src/analyse.ts` (#26) | tests `outils/greenskill/tests/` |
| Commande `npm run greenskill [-- --json]` | `outils/greenskill/src/cli.ts`, `contrat.ts` (#29) | tests `contrat.test.ts`, `faux-positifs.test.ts` |
| Skill `/greenskill-analyser` (ou « réduire la consommation ») : analyse, confirmation par Claude, correction sur accord, statuts, historique | `.claude/skills/greenskill-analyser/SKILL.md` (#29) | — |
| Rapport Markdown + `rapport-greenskill.html` autonome : score, recommandations dépliables, avant/après, courbe | `.claude/skills/greenskill-analyser/rapport.mjs` (#29) | 6 tests `rapport.test.mjs` |
| Passe sur notre appli, corrections, mesure avant/après | README de l'appli, section « Sobriété » (#30) | Lighthouse : −11 à −13 % de poids par page, −1 requête, 1 police au lieu de 2 |

## Modalités : vérification
- [x] Un skill Claude, déclenché par `/greenskill-analyser` ou « réduire la consommation ».
- [x] Il repère (script), corrige (sur accord, tests relancés) et chiffre (gain en Ko, requêtes, rendus ; mesure avant/après).
- [x] Appliqué au code de notre projet, avec le résultat dans le README.

## Audit 00h55 : pas à 100 %
Relu contre le texte officiel. Sur `main`, `npm run greenskill` donne **44/100 (D)**, pas 100/100 : 7 faux positifs.

| Exigence officielle | État | Tâche |
|---|---|---|
| Déclenché par « réduis la consommation de [portion] » | ⚠️ la description dit « réduire la consommation » ; le skill analyse toujours tout `src`, le CLI plante sur un fichier | #89 |
| Détecter mémoire, CPU, entrées-sorties | ⚠️ rien sur la mémoire ; E-S = `fetch`/`axios` seulement (ni Supabase, ni `await` en boucle, ni disque) | #90 |
| Corriger | ⚠️ une ligne par famille, sans avant/après ; le `Promise.all` conseillé est de nouveau signalé | #89 |
| Appliqué à notre code | ⚠️ 7 faux positifs, README faux | #88 |
| Preuve avant/après du skill | ⚠️ mesure Lighthouse seulement, pas de démo rejouable | #90 |

## À dire au jury
À corriger avec #88 : tant que le détecteur donne 44/D sur `main`, ne pas annoncer 100/100. Le script note notre code 100/100 : il ne trouve aucun motif gourmand. La passe guidée par le skill a quand même trouvé 3 gaspillages que les motifs ne voient pas (une police jamais utilisée, deux jeux qui envoyaient tout le texte du musée au navigateur). La mesure est honnête : le poids baisse, le score de performance Lighthouse ne bouge pas de façon mesurable.

## Dépôt : check-list
- [x] Vérifier sur la page du défi où et sous quelle forme déposer (le lien du repo suffit-il ?).
- [x] Déposer : lien du repo + chemin du skill (`.claude/skills/greenskill-analyser/`) + lien vers la section « Sobriété » du README.
- [x] Joindre `rapport-greenskill.html` si un fichier est demandé (le produire : `npm run -s greenskill -- --json > .greenskill/resultat.json && node .claude/skills/greenskill-analyser/rapport.mjs`). Remplacé par le PDF de rendu (deux passes, coût en tokens mesuré contre le gain).

## Rendu
- [x] Fait selon les modalités, à 05h30 le 4/12, par Frizx (dépôt sur nuitdelinfo.com).
