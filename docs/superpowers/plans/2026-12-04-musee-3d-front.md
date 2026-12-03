# Musée 3D dans l'appli : plan d'implémentation front

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** l'accueil de l'appli devient le musée 3D de la maquette validée (V10), à l'identique, branché sur les vraies données (6 salles, 30 inventions, 2 produits Decathlon, 5 défis, jeux du casino), chaque clic ouvrant la page 2D qui existe déjà.

**Architecture :** portage fidèle du code three.js de la maquette dans `src/components/musee3d/`. Un moteur (`demarrerMusee`) derrière une petite interface, des zones (une par fichier et par propriétaire) qui construisent leur salle via l'`Atelier`, et un module **plan** pur (TDD) qui décide quoi accrocher où. L'interface React (chargement, navigation, vue « Toute la visite ») est testée avec un faux moteur ; le rendu WebGL est vérifié à l'écran.

**Tech Stack :** Next.js 16.5 (App Router, Cache Components), React 19, TypeScript strict, three.js 0.170.0, Vitest 5 + happy-dom, Tailwind 4, SonarCloud.

**Spec :** la maquette validée (issue #6) : musée 3D V10 https://claude.ai/artifact/UhNd9Z8sJV24mXsURqNL91, écrans 2D https://claude.ai/artifact/NtkQD8JqSvTJLV2W5CaD5v. Plus l'issue #4 « Sujet NDLI 2026 » et les décisions D1 à D5 ci-dessous.

## Décisions (contestables dans l'issue concernée, pas dans le code)

> **Mise à jour 01h (socle en cours, PR #54 fusionnée, #58 en revue) :**
> - Le moteur et les zones sont en JavaScript (portage fidèle de la maquette), typés à la frontière par `moteur/demarrer.d.ts`. Chaque zone exporte `construire(a)` : `a` contient le moteur commun (`hang`, `wall`, `model`, `markClick`, `M`, `scene`, `inv`, registres d'obstacles…) ; la ligne `const { … } = a;` en tête de chaque zone liste ce qu'elle utilise.
> - L'accueil garde la navigation commune (#50) : le musée remplit l'écran sous l'en-tête, la section « Visiter sans 3D » (contenu de l'accueil précédent) est en dessous.
> - Tant que les zones ne lisent pas le plan, un clic mène vers les pages de l'appli par une table provisoire (`lienPour` dans le moteur).

- **D1. Salles ↔ zones 3D.** La maquette a 4 galeries ; l'appli a 6 salles. Santé → aile Santé ; Espace → aile Espace ; Numérique → galerie « Communication & Fabrication » ; Climat → galerie « Climat & Mobilité » ; Société → atrium ; Sport → boutique Decathlon. Chaque zone prend le nom de sa salle.
- **D2. Places de cadres.** `atrium 5 · sante 6 · espace 6 · numerique 7 · climat 7 · boutique 5 · defis 5 · jeu 0`. Une zone se remplit avec les inventions de sa salle triées par année, puis le cartel de la salle (nom + accroche) s'il reste une place. Le surplus n'est pas accroché mais reste dans la vue liste.
- **D3. Objets cliquables → pages existantes.** Vélos → `/boutique/342976` ; bac de chaussettes → `/boutique/300219` ; autres articles de la boutique → `/boutique` ; table de course et croupiers → `/casino/course` ; table de blackjack → `/casino/blackjack` ; machines à sous → `/casino/jackpot` ; table de poker → `/casino/bluff` ; roulette géante et Roue du Temps → `/casino/roue` (route créée par #36) ; bouton « Ma collection » → `/casino/collection`.
- **D4. Lien profond.** `/?voir=<id>` place le visiteur devant l'élément. Identifiant inconnu ou vide : on démarre dans l'atrium, sans erreur.
- **D5. Portage fidèle d'abord.** Le socle porte la maquette telle quelle, contenu de la maquette compris (`moteur/contenu-maquette.ts`, temporaire). Les tâches de branchement remplacent ce contenu zone par zone. La dernière à fusionner supprime le fichier. La démo n'est jamais cassée.

## Global Constraints

- Next.js 16.5 : lire `node_modules/next/dist/docs/` avant d'écrire du code Next (règle de l'`AGENTS.md` de l'appli). Le moteur ne tourne que dans le navigateur : import dynamique dans un `useEffect`, jamais au rendu serveur.
- `three` et `@types/three` en version exacte `0.170.0` (celle de la maquette).
- Un fichier = un propriétaire : celui de la tâche du tableau « Fichiers ». S'assigner l'issue avant de commencer. **Petites PR** (une à la fois depuis sa branche), **commits séparés par sujet**, **couverture ≥ 80 % sur le code neuf**, et on ne fusionne qu'une PR **entièrement verte** (lint, tests, build, image Docker, SonarCloud). La PR finale de la tâche porte `Closes Rajirahoui/dark-brain#<n>`, les précédentes `Refs`.
- Quality Gate verte (Andon). `plan/`, `interface/` et les pages sont testés avec Vitest. Seuls `src/components/musee3d/moteur/**` et `src/components/musee3d/zones/**` sont exclus de la couverture et de la détection de duplication (tâche 1).
- Pas de `Math.random` dans `moteur/` et `zones/` : `rng(graine)` de `moteur/hasard.ts`. Sinon SonarCloud lève un hotspot qu'il faut revoir.
- Photos réelles uniquement (Wikimedia Commons : CC0, CC BY, CC BY-SA, domaine public), aucune image générée par IA. Chaque photo, chaque modèle CC BY ou CC BY-SA et le logo sont crédités dans « Toute la visite ».
- Logo Decathlon : celui de la maquette (2024, Wikimedia Commons), crédité avec « maquette étudiante non officielle ».
- Textes en français, mots du glossaire (`01_CERVEAU_SUJET/GLOSSAIRE.md`).
- Accessibilité : tout ce qui se fait en 3D se fait aussi depuis la vue « Toute la visite » (liste de liens). Clavier ; `prefers-reduced-motion` respecté.
- Paliers : 🟡 fusionné avant le gel des fonctions de 3h ; 🔴 peut sauter à 4h.

## Review Focus

1. **WebGL indisponible** (vieux téléphone, navigateur bloqué) : la vue « Toute la visite » s'affiche avec tous les liens et un message, sans erreur en console. Test : tâche 4, « affiche la vue liste si le moteur ne démarre pas ».
2. **`/?voir=` inconnu ou vide** : démarrage dans l'atrium, aucune exception. Tests : tâche 3 (`idVoir`) et tâche 4 (« ignore un voir inconnu »).
3. **Plus d'inventions que de places** (6e invention ajoutée au JSON) : places remplies par année, le surplus reste dans la liste. Test : tâche 3, « ne dépasse jamais le nombre de places ».
4. **Invention sans photo** : cadre en illustration, pas d'image cassée ni de crédit vide. Tests : tâche 3 (`image: null`, `credit: null`) et tâche 11 (pas de `<img>`).
5. **Assets absents en production** : le `Dockerfile` ne copie pas `public/`, donc tous les modèles en 404. Vérifications : tâche 1 (`COPY public`) et tâche 2 (en pré-prod, la console affiche `[musee] modèles chargés : N, en échec : 0`).

## Fichiers et propriétaires

| Chemin (repo de l'appli) | Rôle | Tâche |
|---|---|---|
| `.github/workflows/tests.yml`, `vitest.config.ts`, `Dockerfile`, `public/.gitkeep` | exclusions de couverture, copie de `public/` | 1 |
| `package.json`, `src/app/page.tsx` | dépendances three, accueil = musée | 2 |
| `src/components/musee3d/moteur/demarrer.js` (+ `demarrer.d.ts`) | moteur porté de la maquette : rendu, matériaux, cadres, contrôles, chargeur, `demarrerMusee` | 2 (puis 13) |
| `src/components/musee3d/zones/*.js` | une zone par fichier, portée de la maquette : `construire(a)` reçoit le moteur commun | 2, puis 5 à 9 (une zone chacune) |
| `src/components/musee3d/plan/types.ts` | types partagés (gelés) | 2 |
| `src/components/musee3d/plan/plan.ts`, `liens.ts` | placement et liens (TDD) | 3 |
| `src/components/musee3d/Musee3D.tsx`, `interface/*` | composant client, chargement, HUD, vue liste, aide, crédits | 2 (version minimale), puis 4 |
| `public/musee3d/**` (hors `photos/`) | modèles GLB, textures, HDRI, papiers peints, logo, `manifeste.json` | 2 |
| `public/musee3d/photos/*`, `src/lib/donnees/photos.json` | photos réelles des inventions + crédits | 2 (10 premières), puis 12 |
| `src/lib/donnees/defis.*`, `src/app/defis/**` | données et pages des défis | 9 |
| `src/app/layout.tsx`, `src/app/globals.css` | polices et couleurs de la maquette | 10 |
| `src/app/inventions/[id]/page.tsx` | fiche au style de la maquette | 11 |
| `src/app/boutique/[id]/page.tsx` | lien « Voir dans le musée » | 8 |

## Ordre de la nuit

| Tâche du plan | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Issue | #72 | #15 | #73 | #74 | #75 | #76 | #77 | #78 | #79 | #80 | #81 | #82 | #83 |

| Créneau | En parallèle |
|---|---|
| 00h45-01h45 | 1 (20 min, **à fusionner en premier**) · 2 · 3 · 4 (composants, faux moteur) · 9 (pages) · 10 · 12 |
| 01h45-03h00 (après la fusion de 2) | 5 · 6 · 7 · 8 · 9 (zone) · 11 (après 3) · 4 (branchement) |
| 03h00 | gel des fonctions |
| 03h00-07h00 | 13 (🔴) · corrections · #34 accessibilité |

---

### Task 1 (#72) : CI et image Docker prêtes pour le musée 3D 🟡

**Files :**
- Modify : `.github/workflows/tests.yml` (step « Quality Gate SonarCloud de la PR »)
- Modify : `vitest.config.ts` (`coverage.exclude`)
- Modify : `Dockerfile` (étage final)
- Create : `public/.gitkeep`

**Interfaces :**
- Produces : les dossiers `src/components/musee3d/moteur/**` et `src/components/musee3d/zones/**` ne comptent ni dans la couverture ni dans la duplication ; l'image sert `public/`.

- [ ] **Step 1 :** Dans `tests.yml`, ajouter `,src/components/musee3d/moteur/**,src/components/musee3d/zones/**` à la fin de `-Dsonar.coverage.exclusions`, et une ligne `-Dsonar.cpd.exclusions=src/components/musee3d/moteur/**,src/components/musee3d/zones/**`.
- [ ] **Step 2 :** Dans `vitest.config.ts`, `coverage.exclude: ["**/*.test.{ts,tsx}", "src/components/musee3d/moteur/**", "src/components/musee3d/zones/**"]`.
- [ ] **Step 3 :** Dans le `Dockerfile`, après la copie de `.next/static` : `COPY --from=build --chown=node:node /app/public ./public`. Créer `public/.gitkeep` pour que la copie marche avant l'arrivée des assets.
- [ ] **Step 4 :** Lancer `npm run test:coverage` (attendu : tests verts), puis `docker build --tag ndli-web:test .` (attendu : build OK).
- [ ] **Step 5 :** Commit `ci : exclure le rendu 3D de la couverture, copier public/ dans l'image`, puis PR.

### Task 2 (#15) : Socle : la maquette V10 tourne sur l'accueil 🟡

**Files :**
- Modify : `package.json` (`three@0.170.0`, `@types/three@0.170.0`), `src/app/page.tsx`
- Create : `src/components/musee3d/plan/types.ts`, `moteur/{demarrer,atelier,rendu,eclairage,controles,chargeur,materiaux,cadres,hasard,contenu-maquette}.ts`, `zones/{atrium,sante,espace,numerique,climat,defis,jeu,boutique}.ts`, `Musee3D.tsx`, `public/musee3d/**`, `src/lib/donnees/photos.json`

**Interfaces :**
- Produces : `plan/types.ts`, gelé (le copier tel quel) :

```ts
import type { Grade, IdSalle } from "@/lib/donnees/inventions";

export type IdZone = "atrium" | "sante" | "espace" | "numerique" | "climat" | "defis" | "jeu" | "boutique";
export type IdJeu = "course" | "blackjack" | "jackpot" | "bluff" | "collection" | "roue";

export type ElementMusee =
  | { type: "invention"; id: string; titre: string; annee: number; grade: Grade; image: string | null; credit: string | null }
  | { type: "salle"; id: IdSalle; nom: string; accroche: string }
  | { type: "defi"; id: string; nom: string; objectif: string }
  | { type: "produit"; id: string; nom: string }
  | { type: "jeu"; id: IdJeu; nom: string };

/** `cadres` : accrochés dans l'ordre des places de la zone. `objets` : cliquables hors cadres (produits, jeux). */
export type ZonePlan = { nom: string; cadres: ElementMusee[]; objets: ElementMusee[] };
export type PlanMusee = { zones: Record<IdZone, ZonePlan> };

export type Photo = { fichier: string; auteur: string; licence: string; source: string };
```

- Produces : `moteur/demarrer.ts`, `demarrerMusee(canvas: HTMLCanvasElement, plan: PlanMusee, rappels: RappelsMusee): Promise<Musee>`. Il rejette si WebGL est indisponible. Avec :
  - `RappelsMusee = { ouvrir(lien: string): void; zone(id: IdZone): void; progression(part: number): void }` ;
  - `Musee = { allerA(id: string): boolean; allerZone(id: IdZone): void; mode(m: "photo" | "illustration"): void; arreter(): void }`.

  `allerA` renvoie `false` pour un identifiant inconnu. `arreter` libère le contexte WebGL.
- Produces : `moteur/atelier.ts`, `type ConstruireZone = (a: Atelier) => Promise<void>`. `Atelier` expose `scene`, `M` (matériaux), `plan`, et les aides de la maquette sous leur nom d'origine : `wall`, `floor`, `ceiling`, `strip`, `door`, `sign`, `textCanvas`, `model`, `place`, `add`, `rng`. S'y ajoutent :
  - `hang(e: ElementMusee, cote: "N" | "S" | "E" | "W", x: number, z: number, y: number, l: number, h: number, options?)`, qui dessine une photo ou une illustration pour une invention, un cartel papier pour une salle, un panneau sombre pour un défi ;
  - `markClick(o: THREE.Object3D, e: ElementMusee)`, qui appelle `rappels.ouvrir(lienDe(e))` ;
  - `obstacles` ;
  - `onFrame(fn: (t: number, dt: number) => void)`.

  Chaque zone exporte `construire: ConstruireZone`.
- Produces : `Musee3D.tsx` (client), `Musee3D(props: { plan: PlanMusee; demarrer?: typeof demarrerMusee })`, version minimale : canvas plein écran, démarrage, `router.push` sur `ouvrir`.
- Produces : `public/musee3d/manifeste.json`, avec les modèles en `.glb` binaires (plus de base64, inutile hors artifact) et les crédits de chaque modèle (`label`, `author`, `license`, `source`, `changes`).

- [ ] **Step 1 :** `npm i three@0.170.0 && npm i -D @types/three@0.170.0`, puis `npm audit --audit-level=high` (attendu : 0 faille haute).
- [ ] **Step 2 :** Copier `plan/types.ts` ci-dessus.
- [ ] **Step 3 :** Porter le module de la maquette V10 en TypeScript, à l'identique :
  - en-tête, matériaux, rendu et contrôles → `moteur/` ;
  - un bloc `/* ===== … ===== */` par fichier de `zones/` ;
  - les données `INVENTIONS`, `DEFIS` et `PRODUITS` → `moteur/contenu-maquette.ts` ;
  - `Math.random` → `rng`.
- [ ] **Step 4 :** Exporter les assets de la maquette dans `public/musee3d/` : GLB binaires, textures, HDRI, `murs/`, `marque/decathlon-blanc.png`. Les 10 photos qui correspondent à une invention de l'appli vont dans `public/musee3d/photos/<idInvention>.jpg`, avec leurs crédits dans `src/lib/donnees/photos.json`.
- [ ] **Step 5 :** `src/app/page.tsx` construit le plan avec `planDuMusee` dès que la tâche 3 a fusionné. Avant, il passe un plan vide (`cadres: []`, `objets: []` dans chaque zone) et les zones lisent `contenu-maquette.ts`.
- [ ] **Step 6 :** `npm run dev`. Vérifier sur `/` :
  - les 8 zones ;
  - la console affiche `[musee] modèles chargés : 45, en échec : 0` (44 modèles et le HDRI) ;
  - un clic sur un tableau ouvre une page.

  Puis `npm run lint && npm run build` (attendu : OK).
- [ ] **Step 7 :** Commit `musée 3D : socle porté de la maquette V10`, PR qui ferme #15.

### Task 3 (#73) : Plan du musée : quoi accrocher où (TDD) 🟡

**Files :**
- Create : `src/components/musee3d/plan/plan.ts`, `plan/liens.ts`
- Test : `src/components/musee3d/plan/plan.test.ts`, `plan/liens.test.ts`

**Interfaces :**
- Consumes : `plan/types.ts` (tâche 2) ; `chercher({})`, `listerSalles()` de `src/lib/donnees/inventions.ts` ; `listerProduits()` de `src/lib/boutique/produits.ts`.
- Produces : `planDuMusee(entree: EntreePlan): PlanMusee`, avec :
  - `EntreePlan = { salles: Salle[]; inventions: InventionAvecGrade[]; defis: { id: string; nom: string; objectif: string }[]; produits: { id: string; nom: string }[]; photos: Record<string, Photo> }` ;
  - les constantes exportées `ZONE_DE_SALLE: Record<IdSalle, IdZone>` (D1) et `PLACES: Record<IdZone, number>` (D2).
- Produces : `lienDe(e: ElementMusee): string`, `urlVoir(id: string): string`, `idVoir(search: string): string | null`.

- [ ] **Step 1 : tests rouges.** Dans `plan.test.ts`, avec les vraies données :
  - `place chaque invention dans la zone de sa salle` : pour les 30 inventions, `plan.zones[ZONE_DE_SALLE[i.salle]].cadres` contient un élément `{ type: "invention", id: i.id }` ;
  - `remplit par année puis ajoute le cartel` : `zones.sante.cadres` compte 6 éléments, triés par `annee` croissante, le dernier vaut `{ type: "salle", id: "sante" }` ;
  - `ne dépasse jamais le nombre de places` : avec 8 inventions en santé, `cadres.length === 6`, les deux plus récentes absentes ;
  - `invention sans photo` : `image === null && credit === null` ; avec photo : `image === "/musee3d/photos/crispr-cas9.jpg"` et `credit` contient l'auteur et la licence ;
  - `défis et objets` : `zones.defis.cadres` contient les 5 défis ; `zones.boutique.objets` contient les 2 produits ; `zones.jeu.objets` contient les 6 jeux de `IdJeu`.
- [ ] **Step 2 : tests rouges.** Dans `liens.test.ts` :
  - `lienDe` :
    - invention `crispr-cas9` → `/inventions/crispr-cas9` ;
    - salle `sante` → `/salles/sante` ;
    - défi `greenskill` → `/defis/greenskill` ;
    - produit `342976` → `/boutique/342976` ;
    - jeu `course` → `/casino/course` ;
    - jeu `roue` → `/casino/roue` ;
  - `urlVoir("crispr-cas9") === "/?voir=crispr-cas9"` ;
  - `idVoir("?voir=crispr-cas9") === "crispr-cas9"`, et `idVoir("")` comme `idVoir("?voir=")` valent `null`.
- [ ] **Step 3 :** `npx vitest run src/components/musee3d/plan` (attendu : FAIL, fonctions absentes).
- [ ] **Step 4 :** Implémenter `planDuMusee`, `lienDe`, `urlVoir`, `idVoir`. Le cartel prend la première place libre après les inventions.
- [ ] **Step 5 :** `npx vitest run src/components/musee3d/plan` (attendu : PASS), puis `npm run lint`.
- [ ] **Step 6 :** Commit `musée 3D : plan des salles et liens (TDD)`, PR.

### Task 4 (#74) : Interface du musée : chargement, navigation, vue liste, aide, crédits 🟡

**Files :**
- Create : `src/components/musee3d/interface/{Chargement,Hud,VueListe,Aide}.tsx`
- Modify : `src/components/musee3d/Musee3D.tsx` (après la fusion de la tâche 2)
- Test : `src/components/musee3d/interface/VueListe.test.tsx`, `src/components/musee3d/Musee3D.test.tsx`

**Interfaces :**
- Consumes : `PlanMusee`, `Musee`, `demarrerMusee` (tâche 2) ; `lienDe`, `idVoir` (tâche 3).
- Produces : `VueListe(props: { plan: PlanMusee; credits: CreditModele[] })`, avec `CreditModele = { label: string; author: string; license: string; source: string; changes?: string }` lu dans `/musee3d/manifeste.json`.

Les textes viennent de la maquette : boutons des salles, aide clavier (flèches ou ZQSD, E audioguide, R fiche, J plan, P photo, Tab étiquettes des portes), « Toute la visite », « Crédits des photos et des modèles 3D », message « La 3D n'est pas disponible sur cet appareil. Toutes les œuvres restent accessibles ici. »

- [ ] **Step 1 : tests rouges**, avec un faux moteur passé en prop `demarrer` :
  - `affiche un lien par élément` : `VueListe` rend un `<a href={lienDe(e)}>` pour chaque élément des `cadres` et `objets` de toutes les zones ;
  - `affiche la vue liste si le moteur ne démarre pas` : `demarrer` rejette, le message ci-dessus et la liste sont visibles ;
  - `un bouton de salle appelle allerZone` : clic sur « Santé » → `allerZone("sante")` ;
  - `va devant l'élément de ?voir=` : `location.search = "?voir=crispr-cas9"` → `allerA("crispr-cas9")` appelé une fois ;
  - `ignore un voir inconnu` : `allerA` renvoie `false`, aucune exception ;
  - `arrête le moteur au démontage` : `unmount()` → `arreter()` appelé.
- [ ] **Step 2 :** `npx vitest run src/components/musee3d` (attendu : FAIL).
- [ ] **Step 3 :** Implémenter les 4 composants, puis les brancher dans `Musee3D.tsx`. Le moteur est importé dynamiquement dans `useEffect` ; `prefers-reduced-motion` est transmis au moteur.
- [ ] **Step 4 :** `npx vitest run src/components/musee3d` (attendu : PASS). Puis `npm run dev` : clavier seul, Tab atteint chaque bouton et la vue liste.
- [ ] **Step 5 :** Commit `musée 3D : interface, vue liste accessible et crédits`, PR.

### Task 5 (#75) : Les 4 galeries branchées sur les vraies salles 🟡

**Files :** Modify : `src/components/musee3d/zones/{sante,espace,numerique,climat}.js`

**Interfaces :** Consumes : `a.plan.zones.<zone>.cadres`, `a.hang` (tâche 2).

Places de la maquette, dans l'ordre (index `i` → `cadres[i]`, ignoré si absent) :
- `sante` : crispr, arn, pansement, voix, organe, alphafold ;
- `espace` : fusee, jwst, higgs, fusion, trounoir, batterie ;
- `numerique` : cobot, imprimante3d, drone, raspberrypi, antenne5g, liseuse, montreconnectee ;
- `climat` : trainhydrogene, captureco2, eolienneenmer, veloelectrique, pompechaleur, perovskite, voitureelec.

- [ ] **Step 1 :** Dans chaque zone, remplacer `hang(inv("<id maquette>"), …)` par `hang(cadres[i], …)` aux mêmes positions et dans le même style. Le nom affiché sur la porte et dans l'atelier devient `a.plan.zones.<zone>.nom`.
- [ ] **Step 2 :** `npm run dev`. Vérifier :
  - chaque galerie montre ses 5 inventions et le cartel de la salle ;
  - un clic ouvre `/inventions/<id>` ;
  - `/?voir=crispr-cas9` place le visiteur devant le cadre.
- [ ] **Step 3 :** `npm run lint`, commit `musée 3D : galeries branchées sur les salles`, PR.

### Task 6 (#76) : Atrium = salle Société 🟡

**Files :** Modify : `src/components/musee3d/zones/atrium.js`

- [ ] **Step 1 :** Garder les 2 places de la maquette (mur nord, x = −5,7 et 5,7). Ajouter 3 places :
  - au-dessus du canapé (mur sud, x = −6,4) ;
  - au-dessus des fauteuils (mur sud, x = 6,2) ;
  - une sur le mur ouest entre deux portes, sans masquer de porte ni de plante.

  Puis accrocher `a.plan.zones.atrium.cadres[0..4]`.
- [ ] **Step 2 :** `npm run dev`. Vérifier : 5 cadres Société visibles et cliquables, aucun cadre dans un arbre ni sur une porte.
- [ ] **Step 3 :** `npm run lint`, commit, PR.

### Task 7 (#77) : Salle de jeu : chaque table ouvre son jeu 🟡

**Files :** Modify : `src/components/musee3d/zones/jeu.js`

**Interfaces :** Consumes : `a.plan.zones.jeu.objets` (6 jeux), `a.markClick(objet, jeu)`.

- [ ] **Step 1 :** Brancher selon D3 :
  - table de course et 4 croupiers → `course` ;
  - blackjack → `blackjack` ;
  - machines à sous → `jackpot` ;
  - table de poker → `bluff` ;
  - roulette géante et Roue du Temps → `roue`.

  Retirer les clics vers la page du défi UX.
- [ ] **Step 2 :** `npm run dev`. Vérifier : chaque objet ouvre la bonne route du casino ; `/casino/roue` répond dès que #36 a fusionné.
- [ ] **Step 3 :** `npm run lint`, commit, PR.

### Task 8 (#78) : Boutique Decathlon : salle Sport et les 2 vrais produits 🟡

**Files :**
- Modify : `src/components/musee3d/zones/boutique.js`, `src/app/boutique/[id]/page.tsx`
- Test : `src/app/boutique/[id]/fiche.test.tsx` (ajout)

- [ ] **Step 1 : test rouge**, `la fiche propose de voir le produit dans le musée` : un lien de href `urlVoir("342976")`, soit `/?voir=342976`.
- [ ] **Step 2 :** Ajouter ce lien sous le titre de la fiche produit.
- [ ] **Step 3 :** Dans la zone, accrocher `cadres[0..4]` (les 5 inventions Sport) au-dessus des gondoles « Sports collectifs », sur le mur sud : y = 3,4, cadres de 1,3 m, x de 15,5 à 21,5. Puis :
  - les 6 vélos → produit `342976` ;
  - ajouter un bac de chaussettes en bout de l'îlot running → produit `300219` ;
  - remplacer les étiquettes de prix de la maquette par le nom des 2 produits ;
  - les autres articles → `/boutique`.
- [ ] **Step 4 :** `npx vitest run src/app/boutique` (attendu : PASS). Puis `npm run dev` : vélos et chaussettes ouvrent leur fiche, et la fiche ramène devant le produit.
- [ ] **Step 5 :** Commit, PR.

### Task 9 (#79) : Salle des défis : pages `/defis` 🟡

**Files :**
- Create : `src/lib/donnees/defis.json`, `src/lib/donnees/defis.ts`, `src/app/defis/page.tsx`, `src/app/defis/[id]/page.tsx`
- Modify : `src/components/musee3d/zones/defis.js` (après la fusion de la tâche 2)
- Test : `src/lib/donnees/defis.test.ts`, `src/app/defis/[id]/page.test.tsx`

**Interfaces :** Produces : `type Defi = { id: string; nom: string; objectif: string; texte: string; ou: string }`, `listerDefis(): Defi[]`, `trouverDefi(id: string): Defi | undefined`. Les 5 identifiants sont `greenskill`, `mcp`, `ux`, `tps`, `cameleon`. Les textes viennent de `DEFIS` dans la maquette (`moteur/contenu-maquette.ts`) et des fiches `06_CERVEAU_DEFIS/`.

- [ ] **Step 1 : tests rouges** :
  - `listerDefis().length === 5` ;
  - `trouverDefi("greenskill").nom === "GreenSkill"` ;
  - la page `/defis/[id]` affiche le nom et l'objectif ;
  - un id inconnu → `notFound()`.
- [ ] **Step 2 :** Implémenter les données et les deux pages (`generateStaticParams` comme la fiche invention).
- [ ] **Step 3 :** Dans la zone, les 5 cadres prennent `a.plan.zones.defis.cadres[0..4]`. Le cadre « Description Produit Caméléon » garde son bouton vers la boutique.
- [ ] **Step 4 :** `npx vitest run src/lib/donnees src/app/defis` (attendu : PASS), `npm run lint`, commit, PR.

### Task 10 (#80) : Mise en page commune aux couleurs de la maquette 🟡

**Files :**
- Modify : `src/app/layout.tsx`, `src/app/globals.css`
- Test : `src/app/theme.test.ts`

**Interfaces :** Produces : les variables CSS `--ink #1C1917`, `--night #1E1B4B`, `--gold #F5B301`, `--paper #FAFAF9`, `--line #E7E5E4`, `--muted #57534E`, `--display` (Fraunces) et `--text` (Inter).

- [ ] **Step 1 : test rouge**, avec `contraste()` de `src/components/a11y/contraste.ts` : `contraste("#1C1917", "#FAFAF9") >= 4.5` et `contraste("#57534E", "#FAFAF9") >= 4.5`.
- [ ] **Step 2 :** Dans `layout.tsx`, remplacer Geist par Fraunces (600, 700) et Inter (400, 500, 600, 700) via `next/font/google`. Dans `globals.css`, définir les variables ci-dessus : titres en `--display`, texte en `--text`, pages 2D sur fond `--paper` couleur `--ink`.
- [ ] **Step 3 :** `npm run test` (attendu : tous les tests existants restent verts), `npm run build`, puis un coup d'œil sur `/salles`, `/inventions/crispr-cas9`, `/boutique`, `/casino/course`.
- [ ] **Step 4 :** Commit, PR.

### Task 11 (#81) : Fiche invention au style de la maquette 🟡

**Files :**
- Modify : `src/app/inventions/[id]/page.tsx`
- Test : `src/app/inventions/[id]/page.test.tsx`

**Interfaces :** Consumes : `photos.json` (tâches 2 et 12), `urlVoir` (tâche 3).

- [ ] **Step 1 : tests rouges** :
  - avec photo : `<img alt={titre} src="/musee3d/photos/crispr-cas9.jpg">` et un `<figcaption>` contenant l'auteur, la licence et un lien vers la source ;
  - sans photo : aucun `<img>` ;
  - un lien « Voir dans le musée » de href `/?voir=crispr-cas9`.
- [ ] **Step 2 :** Implémenter : photo et légende en tête de fiche, mise en page papier de la maquette (variables de la tâche 10 si elle a fusionné), lien vers le musée.
- [ ] **Step 3 :** `npx vitest run src/app/inventions` (attendu : PASS), `npm run lint`, commit, PR.

### Task 12 (#82) : Photos réelles des 30 inventions 🟡

**Files :**
- Create : `public/musee3d/photos/<idInvention>.jpg` (les 20 manquantes)
- Modify : `src/lib/donnees/photos.json`
- Test : `src/lib/donnees/photos.test.ts`

- [ ] **Step 1 : tests rouges** :
  - chaque clé de `photos.json` est un id de `inventions.json` ;
  - chaque `fichier` existe dans `public/` (`fs.existsSync`) ;
  - `licence` est l'une de `CC0`, `CC BY 2.0`, `CC BY 3.0`, `CC BY 4.0`, `CC BY-SA 2.0`, `CC BY-SA 3.0`, `CC BY-SA 4.0`, `Domaine public`.
- [ ] **Step 2 :** Pour chaque invention sans photo, choisir une vraie photo sur Wikimedia Commons (licence ci-dessus, aucune image d'IA, aucun logo de marque en gros plan). JPEG ≤ 1600 px et ≤ 400 ko, crédits complets.
- [ ] **Step 3 :** `npx vitest run src/lib/donnees` (attendu : PASS), commit, PR.

### Task 13 (#83) : Mobile et performance du musée 3D 🔴

**Files :** Modify : `src/components/musee3d/moteur/{rendu,controles,chargeur}.ts`

- [ ] **Step 1 :** Sur un vrai téléphone à 390 px, en pré-prod : le mode léger (`LOWQ`) s'active seul au toucher, et on mesure les images par seconde dans l'atrium et la boutique.
- [ ] **Step 2 :** Sous 30 images par seconde : charger les modèles d'une zone à l'approche de sa porte (chargeur par zone), baisser la résolution du rendu sur mobile.
- [ ] **Step 3 :** Commit, PR.
