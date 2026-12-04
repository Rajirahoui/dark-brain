#!/usr/bin/env bash
# Teste scripts/check.sh dans un repo jetable (les fixtures sont générées, jamais écrites en clair ici).
set -u
here=$(cd "$(dirname "$0")" && pwd)
ko=0
run() { bash scripts/check.sh >/dev/null 2>&1; echo $?; }
expect() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1 (attendu $2, obtenu $3)"; ko=1; fi; }

# Windows (autocrlf) ne doit jamais convertir les scripts en CRLF.
expect "check.sh forcé en LF" "eol: lf" "$(cd "$here/.." && git check-attr eol -- scripts/check.sh | sed 's/^[^:]*: //')"

t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
cd "$t" && git init -q && mkdir -p scripts .githooks && cp "$here/check.sh" scripts/ 2>/dev/null
cp "$here/../.githooks/pre-push" .githooks/ 2>/dev/null

echo propre > a.txt; git add a.txt
expect "repo propre passe" 0 "$(run)"

printf '0%s 12 34 56 78\n' 6 > b.txt; git add b.txt
expect "téléphone bloqué" 1 "$(run)"; git rm -qf b.txt

# Faux positifs : un numéro ne fait jamais partie d'une suite de chiffres plus longue.
printf 'migration 2026120%s195500_musee.sql, hasard 0.5%s5753926784\n' 3 039845 > b.txt; git add b.txt
expect "horodatage et décimale passent" 0 "$(run)"; git rm -qf b.txt
printf 'appel le 0%s12345678 ou (0%s 12 34 56 78)\n' 6 6 > b.txt; git add b.txt
expect "téléphone collé ou entre parenthèses bloqué" 1 "$(run)"; git rm -qf b.txt

printf 'prenom.nom%sexemple.fr\n' @ > c.txt; git add c.txt
expect "e-mail bloqué" 1 "$(run)"; git rm -qf c.txt

# Clés d'API : fabriquées par morceaux (préfixe|corps) pour que ce fichier n'en contienne aucune.
for k in 'sk-|ant-api03-abcdefghijklmnopqrstuv' 'ghp_|abcdefghijklmnopqrstuvwxyzABCDEFGHIJ' \
         'github_pat_|11ABCDEFGHIJKLMNOP_abcdef' 'AKIA|ABCDEFGHIJKLMNOP' \
         'AIza|SyAbcdefghijklmnopqrstuvwxyzABCDEFG' 'xoxb-|12345-abcdefghij' \
         '-----BEGIN RSA |PRIVATE KEY-----'; do
  printf 'cle = %s%s\n' "${k%%|*}" "${k#*|}" > k.txt; git add k.txt
  expect "clé ${k%%|*}… bloquée" 1 "$(run)"; git rm -qf k.txt
done
printf 'task-management-and-risk-free-scikit-learn AKIA\n' > k.txt; git add k.txt
expect "texte ordinaire (task-…, AKIA seul) passe" 0 "$(run)"; git rm -qf k.txt

printf '0%s 12 34 56 78\n' 6 > u.txt
expect "fuite dans un fichier non suivi bloquée" 1 "$(run)"; rm -f u.txt

mkdir -p .claude/skills/foo
printf -- '---\nname: bar\ndescription: x\n---\n' > .claude/skills/foo/SKILL.md; git add -A
expect "skill au mauvais nom bloqué" 1 "$(run)"

printf -- '---\nname: foo\ndescription: x\n---\n' > .claude/skills/foo/SKILL.md; git add -A
expect "skill valide passe" 0 "$(run)"

mkdir -p d && echo x > d/a.txt && printf '[ok](d/a.txt) [web](https://x.y) [ancre](#t) [a2](d/a.txt#l)\n' > l.md && git add -A
expect "lien relatif valide passe" 0 "$(run)"
printf '[ko](absent.md)\n' > l.md; git add l.md
expect "lien relatif cassé bloqué" 1 "$(run)"; git rm -qf l.md

echo x > 'd/é.md'; echo x > 'd/f(1).md'; git add -A
printf '[accent](d/%%C3%%A9.md) [paren](d/f(1).md) [query](d/a.txt?x=1)\n' > l.md; git add l.md
expect "lien encodé, parenthèses, query acceptés" 0 "$(run)"
printf 'du code `[x](absent.md)` ici\n\n```\n[bloc](absent.md)\n```\n' > l.md; git add l.md
expect "lien dans du code ignoré" 0 "$(run)"
echo x > 'd/a b.md'; git add -A
printf '[chevrons](<d/a b.md>) [encode](d/a%%20b.md)\n' > l.md; git add l.md
expect "lien avec espace (<…> ou %%20) accepté" 0 "$(run)"
printf '[casse](d/A.txt)\n' > l.md; git add l.md
expect "lien à la mauvaise casse bloqué" 1 "$(run)"
git rm -qf l.md; git rm -rqf d

# Le hook pre-push bloque une fuite même poussée à la main (hors /sync).
c() { git -c user.name=test -c user.email=test@test commit -qm "$1"; }
git init -q --bare "$t/remote.git" && git remote add origin "$t/remote.git" && git config core.hooksPath .githooks
git add -A && c init
printf '0%s 11 22 33 44\n' 7 > e.txt; git add e.txt && c fuite
git push -q origin HEAD:refs/heads/x >/dev/null 2>&1; expect "pre-push bloque une fuite" 1 "$?"
git rm -qf e.txt && c nettoyage
git push -q origin HEAD:refs/heads/x >/dev/null 2>&1; expect "pre-push laisse passer un repo propre" 0 "$?"

exit $ko
