# Brancher les 4 galeries 3D sur les salles Santé, Espace, Numérique, Climat

Issue: #75

- [ ] Attendre la fusion de la PR #58 (moteur et zones, Lucien) et que le moteur passe `plan` aux zones (`a.plan`) et sache ouvrir `/inventions/<id>` pour un cadre du plan
- [ ] Lire la tâche 5 du plan de Lucien (`origin/lucien`, `docs/superpowers/plans/2026-12-04-musee-3d-front.md`) et les 4 zones
- [ ] Remplacer les tableaux `hang(inv("<id>"), …)` par `hang(cadres[i], …)` aux mêmes places dans `sante`, `espace`, `numerique`, `climat`, et afficher `a.plan.zones.<zone>.nom`
- [ ] Vérifier : chaque galerie montre ses 5 inventions et le cartel, un clic ouvre `/inventions/<id>`, `/?voir=crispr-cas9` place le visiteur devant le cadre
- [ ] Livrer : /sync livrer
