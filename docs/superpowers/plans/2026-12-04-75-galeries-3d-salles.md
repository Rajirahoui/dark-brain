# Brancher les 4 galeries 3D sur les salles Santé, Espace, Numérique, Climat

Issue: #75

- [x] Attendre que le moteur revienne dans main et passe `plan` aux zones (`a.plan`) : fait par dark-brain#103
- [x] Lire le moteur (`hang` accepte un élément du plan) et les 4 zones
- [ ] Tester d'abord `zones/accrocher.js` : les cadres du plan aux places de la zone, dans l'ordre, sans planter s'il en manque
- [ ] Remplacer les `hang(inv("<id>"), …)` par `accrocherCadres(a, "<zone>", places)` dans `sante`, `espace`, `numerique`, `climat` ; l'enseigne de Numérique prend le nom de la salle
- [ ] Mettre à jour le test du moteur : `allerA("crispr-cas9")` place le visiteur devant le cadre
- [ ] Vérifier : tests, lint, tsc, build, et le musée dans le navigateur
- [ ] Livrer : /sync livrer
