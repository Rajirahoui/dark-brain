# Écran géant — sons, voix et bandeau

> Spec · 2026-12-02 · complète `docs/superpowers/specs/2026-12-01-ecran-geant-design.md` (l'écran géant). Décidé avec Raji en brainstorming.

## 1. Intention

Pendant la Nuit, l'écran géant est branché sur la TV de la salle (le PC de Raji, haut-parleurs de la TV). L'équipe veut **entendre** l'activité sans regarder l'écran : une voix annonce qui a coché une étape, poussé du code ou fusionné dans `main` ; une musique célèbre chaque objectif atteint. Le but : ambiance, conscience de l'avancement de chacun, et des petites victoires partagées toute la nuit. Chaque annonce s'affiche aussi à l'écran, pour une salle bruyante ou les membres au casque.

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Un son et une voix française pour chaque événement du tableau § 5, au plus ~20 s après qu'il est arrivé sur GitHub (collecte 15 s + lecture de la page 5 s).
- Une musique pour chaque objectif atteint : tâche finie, cerveau à 100 %, palier global, jalon tenu.
- Un bandeau à l'écran pour chaque annonce, lisible sans le son.
- Pouvoir écouter tous les sons avant la Nuit (mode démo).

**Non-objectifs** : sons sur les PC des membres, annonce des commits locaux non poussés (invisibles depuis GitHub), réglage fin du volume dans la page (le volume du PC/TV suffit), choix de musique par membre, historique des annonces.

**Anti-objectifs**
- Rejouer l'historique au démarrage de l'écran ou au rechargement de la page.
- Annoncer deux fois le même événement (collecte ratée puis réussie, page rechargée).
- Des voix qui parlent en même temps, ou une musique coupée par une autre.
- Un son bloqué en silence par le navigateur sans que personne ne le voie.
- Une musique sous droits dans le repo (public) : toutes les mélodies sont originales et générées par la page.

## 3. Contraintes

- S'appuie sur l'écran existant : `scripts/ecran/calcul.py` (fonctions pures), `scripts/ecran/serveur.py` (collecte + HTTP sur `127.0.0.1`), `scripts/ecran/index.html` (page vanilla). Python standard seulement, aucune librairie JS.
- Le son sort du navigateur (Chrome, macOS) : Chrome exige **un geste de l'utilisateur** avant de jouer un son, et bride les onglets en arrière-plan.
- Voix : synthèse vocale du navigateur (`speechSynthesis`), `fr-FR`, gratuite et hors ligne (voix « Thomas » de macOS si présente).
- Seul ce qui est sur GitHub est visible : commits poussés, PR, issues.

## 4. Approches envisagées

| Approche | Pour | Contre |
|---|---|---|
| **A. Le serveur détecte (diff entre deux collectes), la page joue** ✅ choisie | réutilise la collecte, diff pur et testable, son + voix + bandeau au même endroit, rien à installer | un clic pour activer le son, onglet au premier plan |
| B. Le Mac joue (`say` + `.wav` générés en Python), la page ne fait que le bandeau | aucun clic, marche onglet caché | Mac seulement, musique pauvre, son et bandeau désynchronisés |
| C. Chaque PC prévient l'écran (hook → HTTP vers le serveur) | instantané | Wi-Fi d'école souvent isolé, serveur ouvert au réseau ; fusions et tâches passent de toute façon par GitHub |
| (écartée) API « events » de GitHub | donne l'auteur directement | latence de 30 s à plusieurs heures selon la doc GitHub |

## 5. Décisions prises avec Raji

| Événement (détecté sur GitHub) | Son | Voix (exemple) | Affichage |
|---|---|---|---|
| **Case cochée** : une étape de plan passe de `- [ ]` à `- [x]` | « tic » | « Léa a coché : brancher la liste sur l'API » | bandeau |
| **Push de code** : nouveaux commits sur la branche d'un membre, hors commits `plan: avancement` | « ding » | « Tom a poussé 3 commits sur sa branche » | bandeau |
| **Fusion dans `main`** : une PR passe à fusionnée | gong | « Raji a fusionné dans main » | bandeau |
| **Tâche finie** : une tâche (au sens de l'écran) est fermée en `COMPLETED` | jingle court | « Léa a fini la tâche 7, écran d'accueil » | plein écran coloré |
| **Cerveau à 100 %** | fanfare | « Cerveau FRONT terminé ! » | plein écran coloré |
| **Palier global** 25 / 50 / 75 / 100 % franchi vers le haut | grande fanfare | « Le projet est à 50 % ! » | plein écran coloré |
| **Jalon tenu** (§ 6.3) | grande musique | « Jalon tenu : appli en ligne avant 20 h ! » | plein écran coloré |

- Voix en **français**. Sons et musiques **générés par la page** (Web Audio), style jeu vidéo, mélodies originales.
- **Plusieurs événements dans la même collecte** : seule la plus grosse musique ou le plus gros son joue ; puis les voix une par une, de la plus importante à la moins importante ; au-delà de 4, une dernière voix « … et N autres ».
- **Au démarrage** de l'écran : rien n'est rejoué, seuls les événements après la première collecte réussie sont annoncés.
- **Collecte toutes les 15 s** (au lieu de 30).
- **Bouton « Activer le son »** à cliquer une fois au lancement ; **touche M** = muet / son.
- **Bandeau** pour chaque annonce, **plein écran coloré** pour les objectifs.

## 6. Le design

### 6.1 Données collectées en plus (`serveur.collecter`)

- **Têtes de branches** : `git for-each-ref --format='%(refname:short) %(objectname)' refs/remotes/origin` → `{branche: sha}` (remplace la lecture actuelle des noms de branches ; `branches_distantes` garde son rôle de filtre).
- **Nouveaux commits** : pour chaque branche ≠ `main` dont la tête a changé depuis la collecte précédente, `git log --no-merges --format=%H%x1f%s <ancienne tête>..<nouvelle tête> ^origin/main` ; branche apparue : `git log --no-merges --format=%H%x1f%s origin/main..origin/<b>`. Résultat : `{branche: [sujets de commits]}`. *Choix de Claude :* `--no-merges` et `^origin/main` retirent le commit de fusion et le travail des autres que `/sync` ramène de `main` avant chaque push ; sans ça, « Tom a poussé 14 commits » compterait le code des autres. Un push qui ne fait que ramener `main` ne donne donc aucune annonce. (Le repo ne supprime pas les branches après fusion : `delete_branch_on_merge` = `false`.)
- **PR** : `gh pr list --state all --limit 100 --json number,state,mergedAt,headRefName,author,title` (ajoute `headRefName`, `author`, `title`).
- **Profils** : `lire_profil` garde aussi le slug (nom du fichier `equipe/<slug>.md`) pour relier une branche à un prénom.

`collecter(repo, tetes_avant)` reçoit les têtes de la collecte précédente pour ne lire que les commits nouveaux.

### 6.2 Détection : `calcul.evenements(avant, apres, maintenant, deja) -> list[dict]`

Fonction pure. `avant` / `apres` = les `sources` de deux collectes réussies (`avant` = `None` à la première : aucun événement). `deja` = ensemble des clés déjà annoncées (paliers, cerveaux, jalons), pour n'annoncer chacun **qu'une fois par nuit**.

| Type | Règle | Qui |
|---|---|---|
| `case` | dans les plans fusionnés (`fusionner_plans`), une étape cochée dans `apres` et non cochée (ou absente) dans `avant` ; texte de l'étape tronqué à 80 caractères | prénom(s) assigné(s) à l'issue du plan ; sinon « Quelqu'un » |
| `push` | commits nouveaux d'une branche ≠ `main` (hors fusions et hors commits déjà sur `main`, § 6.1) dont le sujet ne commence pas par `plan: avancement` ; un événement par branche avec le nombre de commits ; zéro commit restant → pas d'événement | prénom du profil dont le slug = la branche ; sinon le nom de la branche |
| `fusion` | PR avec `mergedAt` non nul dans `apres` et nul (ou absente) dans `avant` | prénom du profil dont `github:` = auteur de la PR ; sinon le login |
| `tache` | tâche (`est_tache`) ouverte dans `avant`, fermée `COMPLETED` (ou sans raison) dans `apres` | prénom(s) assigné(s) |
| `cerveau` | `pct` d'un cerveau 01-07 ≠ 100 dans `avant`, = 100 dans `apres`, clé `cerveau:<id>` pas dans `deja` | — |
| `palier` | global franchit 25 / 50 / 75 / 100 vers le haut (`avant < p <= apres`), clé `palier:<p>` pas dans `deja` | — |
| `jalon` | § 6.3, clé `jalon:<nom>` pas dans `deja` | — |

Chaque événement : `{"type", "rang", "texte"}` ; rang : `jalon` 7 > `palier` 6 > `cerveau` 5 > `tache` 4 > `fusion` 3 > `push` 2 > `case` 1. Textes exacts du § 5 (accord : « 1 commit » / « 3 commits » ; « Léa et Tom ont coché… » si deux assignés).

### 6.3 Jalons détectables

Annoncé au moment où la condition devient vraie, **seulement avant l'heure du jalon** :
- `taches` (17h15) : chaque profil a au moins une tâche ouverte assignée → « Jalon tenu : chacun a sa tâche avant 17 h 15 ! »
- `maquette` (18h) : la tâche `pole:design` dont le titre contient « maquette » est fermée → « Jalon tenu : maquette validée avant 18 h ! »
- `en-ligne` (20h) : la tâche `pole:infra` dont le titre contient « mise en ligne » est fermée → « Jalon tenu : appli en ligne avant 20 h ! »

23h (appli minimale), 3h, 7h et 7h45 restent des jugements humains : pas d'annonce automatique.

### 6.4 Serveur

- Garde en mémoire les dernières `sources` réussies, leurs têtes de branches et `deja`.
- **Redémarrage pendant la Nuit** (correctif, plantage) — *choix de Claude, sans fichier sur disque* : `/data.json` porte `session` (instant de lancement du serveur) ; à la première collecte réussie, `deja` est rempli avec ce qui est **déjà vrai** (paliers ≤ global actuel, cerveaux déjà à 100 %, jalons déjà tenus) : rien n'est réannoncé, et la répétition sur le vrai repo avant le 3/12 ne « consomme » aucun jalon.
- À chaque collecte réussie : `evenements(avant, apres, maintenant, deja)`, ajoute à `deja` les clés annoncées, numérote chaque événement (`id` croissant depuis 1 au lancement du serveur) et les ajoute à `cache["evenements"]`, qui garde **les 50 derniers**.
- Une collecte ratée ne touche ni `avant` ni `deja` : la suivante réussie compare à la dernière bonne, sans doublon ni perte.
- Intervalle de collecte : **15 s**.
- `--demo` : en plus de `demo.json`, le serveur émet **un événement factice de chaque type à tour de rôle, toutes les 15 s** (prénoms de la démo), pour entendre et voir tous les sons avant la Nuit.

### 6.5 Page

- **Activation** : au chargement, un grand bouton « Activer le son » couvre le bas de l'écran ; le clic crée l'`AudioContext`, prépare la voix et disparaît. Tant qu'il n'est pas cliqué, les annonces s'affichent quand même (bandeau), sans son.
- **Muet** : touche **M** ; un pictogramme « son coupé » dans l'en-tête quand c'est coupé.
- **Pas de rattrapage** : au premier `/data.json` reçu, la page retient le plus grand `id` présent et n'annonce que les `id` suivants. Si `session` change (serveur relancé), elle repart de zéro de la même façon : ni silence ni rejeu.
- **Un seul onglet parle** — *choix de Claude* : via `BroadcastChannel`, le dernier onglet ouvert prend le son ; les autres continuent d'afficher mais se taisent (« son repris par un autre onglet »). Évite deux voix si le serveur relancé ouvre un deuxième onglet.
- **Lecture** de `/data.json` toutes les **5 s** (au lieu de 10).
- **File** : par lot (les nouveaux événements d'un même `/data.json`), un seul son (celui du rang le plus haut), puis les voix par rang décroissant, au plus 4, puis « … et N autres » ; un lot n'interrompt jamais le précédent, il attend la fin.
- **Sons** (Web Audio, oscillateurs + enveloppes) : tic (bref, aigu), ding (deux notes de cloche), gong (grave, longue extinction), jingle (~1,5 s), fanfare (~3 s), grande fanfare (~4 s), grande musique (~6 s). Mélodies **originales**, aucune reprise d'un air connu.
- **Voix** : `speechSynthesis`, `lang = "fr-FR"`, voix française préférée (« Thomas » si présente), après la fin du son.
- **Affichage** : bandeau en bas de l'écran pendant la voix (texte de l'annonce, couleur selon le type) ; pour `tache` / `cerveau` / `palier` / `jalon`, plein écran coloré avec le texte en très gros pendant la musique, puis retour à l'écran normal. Texte toujours inséré avec `textContent`.

### 6.6 Tests

- `test_ecran.py` : un test par type d'événement de `evenements` (dont « première collecte : aucun événement », « commit `plan: avancement` ne compte pas comme push », « palier annoncé une seule fois même après redescente », « jalon après l'heure : rien », « deux événements → rangs »), le numérotage et la limite de 50 dans le serveur, la collecte ratée qui ne crée ni doublon ni perte, le `deja` initial après redémarrage, la lecture des têtes et des commits sur un repo git jetable (dont : un `/sync` qui ramène `main` ne compte que les commits du membre, une fusion seule ne donne rien).
- Page : vérification en `--demo` (chaque type entendu et vu une fois ; rechargement de la page → rien de rejoué ; serveur relancé → ni rejeu ni silence ; deux onglets → un seul parle ; M coupe et remet le son ; sans clic → bandeaux sans son).
- Mesurer une fois la durée d'une collecte sur le vrai repo : si elle dépasse ~5 s, le délai annoncé (~20 s) est à revoir.

## 7. Laissé au constructeur

- Les mélodies exactes, timbres et durées (dans les fourchettes du § 6.5), originales.
- Les couleurs du bandeau et du plein écran par type, dans la palette de l'écran (accent `#5B4BD6`, orange `#F5A524`, vert `#2DD4BF`).
- Le découpage interne du moteur de son dans `index.html`.
