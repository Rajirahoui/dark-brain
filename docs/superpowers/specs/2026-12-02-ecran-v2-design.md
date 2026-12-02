# Écran géant — V2 (clair façon Apple, cerveaux en orbite 3D)

> Spec courte · 2026-12-02 · remplace le style de `scripts/ecran/index.html` ; données, sons et voix inchangés. Maquette validée par Raji sur Claude Design (« V2 — clair façon Apple + orbite 3D qui tourne »).

## Intention
Le style sombre et le graphe en peigne ne plaisaient pas. Raji garde la disposition de la V1 mais la veut **claire, moderne, futuriste, façon Apple**, avec les cerveaux en **orbite 3D qui tourne**, et le **fil « en direct »** repris de la V2 néon (rejetée pour ses couleurs fluo).

## Décisions (Raji)
- Disposition V1 : en-tête, chrono + avancement, frise des jalons, alertes, puis 3 colonnes : **Cerveaux** (880 px) · **À faire** · **En direct** (360 px).
- Palette claire : fond `#F5F5F7`, cartes blanches arrondies 28 px avec ombre douce, texte `#1D1D1F`, gris `#6E6E73`, accent `#0071E3`, fini vert `#34C759` (texte `#248A3D`), alerte orange `#FF9F0A` (texte `#A04500`), pistes `#E8E8ED`.
- Cerveaux : Mère au centre (anneau 150 px), les 7 sur une ellipse en perspective (rx 350, ry 120) ; devant = plus grand, net, ombré ; derrière = plus petit et pâle ; **un tour en 45 s** ; anneau de progression épais façon Apple Watch (bleu actif, vert fini, orange personne dessus), % et nom au centre.
- En direct : les 6 derniers événements annoncés (heure + texte), le plus récent en haut.

## Design
- Serveur : chaque événement numéroté gagne `"heure": "HH:MM"` (heure de Paris de la collecte qui l'a vu ; démo : heure courante).
- Page : même rendu et mêmes sources (`/data.json`) ; l'orbite est reconstruite à chaque `/data.json` et repositionnée en continu (`requestAnimationFrame`, angle = temps / 45 s) ; bandeau, plein écran et bouton « Activer le son » passent aux couleurs claires (contraste ≥ 4,5:1).
- Correctif : le premier bandeau d'un lot affichait l'objet `{texte, clip}` au lieu du texte.

## Non-objectifs
Courbe de la nuit, classement des membres (V2 néon) ; mode sombre automatique la nuit.

## Tests
`heure` sur les événements (serveur) ; page vérifiée en headless (capture, aucune erreur console, orbite et fil remplis, file d'annonces qui avance).
