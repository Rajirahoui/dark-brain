#!/usr/bin/env bash
# Teste scripts/plan-push.sh (hook PostToolUse) dans un repo jetable, avec un faux `gh` (aucun appel réseau).
set -u
here=$(cd "$(dirname "$0")" && pwd)
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
ko=0
expect() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1 (attendu « $2 », obtenu « $3 »)"; ko=1; fi; }
c() { git -c user.name=test -c user.email=test@test commit -qm "$1"; }

# Faux gh : seul le login sert (branche.sh --slug le trouve dans les profils).
mkdir -p "$t/bin"
cat > "$t/bin/gh" <<'EOF'
#!/bin/sh
case "$*" in
  "api user --jq .login") echo "$FAKE_LOGIN" ;;
esac
EOF
chmod +x "$t/bin/gh"
export PATH="$t/bin:$PATH"

# Remote : main avec deux profils, les scripts et le dossier des plans ; puis un clone de travail.
git init -q --bare "$t/remote.git"
git clone -q "$t/remote.git" "$t/seed" 2>/dev/null
( cd "$t/seed" && git switch -q -c main && mkdir -p equipe scripts docs/superpowers/plans \
  && printf -- '---\nprenom: Léa\ngithub: lea99\n---\n' > equipe/lea.md \
  && printf -- '---\nprenom: Tom\ngithub: tom7\n---\n' > equipe/tom.md \
  && touch docs/superpowers/plans/.gitkeep && echo readme > README.md \
  && cp "$here/branche.sh" "$here/plan-push.sh" scripts/ 2>/dev/null; git add -A && c init && git push -q origin main )
git -C "$t/remote.git" symbolic-ref HEAD refs/heads/main
git clone -q "$t/remote.git" "$t/w"
cd "$t/w" || exit 1
git config user.name test && git config user.email test@test   # identité des commits du hook
export CLAUDE_PROJECT_DIR="$t/w" PLAN_PUSH_SYNC=1 FAKE_LOGIN=lea99
git switch -q --no-track -c lea origin/main && git push -q origin lea 2>/dev/null && git fetch -q origin

hook() { printf '{"tool_name":"Edit","tool_input":{"file_path":"%s"}}' "$1" | bash scripts/plan-push.sh; echo $?; }
n() { git rev-list --count HEAD; }

avant=$(n); echo modif >> README.md
expect "hors plans : exit 0" 0 "$(hook "$PWD/README.md")"
expect "hors plans : aucun commit" "$avant" "$(n)"

expect "toujours exit 0 (JSON invalide)" 0 "$(echo 'pas du json' | bash scripts/plan-push.sh; echo $?)"

printf '# P\n\nIssue: #1\n\n- [ ] a\n' > docs/superpowers/plans/p.md
expect "plan : exit 0" 0 "$(hook "$PWD/docs/superpowers/plans/p.md")"
expect "plan + autre fichier : seul le plan est commité" "docs/superpowers/plans/p.md" "$(git show --name-only --format= HEAD)"
case "$(git status --porcelain)" in *" M README.md"*) r=oui ;; *) r=non ;; esac
expect "l'autre fichier reste à commiter" oui "$r"
expect "le plan arrive sur origin/lea" "$(git rev-parse HEAD)" "$(git ls-remote origin refs/heads/lea | cut -f1)"

avant=$(n); printf -- '- [x] b\n' >> docs/superpowers/plans/p.md
hook 'C:\\w\\docs\\superpowers\\plans\\p.md' >/dev/null
expect "chemin Windows reconnu" "$((avant + 1))" "$(n)"

printf -- '- [x] c\n' >> docs/superpowers/plans/p.md
git add docs/superpowers/plans/p.md && c "commit de la session"
hook "$PWD/docs/superpowers/plans/p.md" >/dev/null
expect "plan déjà commité par la session : poussé quand même" "$(git rev-parse HEAD)" "$(git ls-remote origin refs/heads/lea | cut -f1)"

avant=$(n)
hook "$PWD/docs/superpowers/plans/../../../README.md" >/dev/null
expect "chemin avec .. : aucun commit" "$avant" "$(n)"

printf '#!/bin/sh\nexit 1\n' > "$t/bin/gpg-ko" && chmod +x "$t/bin/gpg-ko"
git config commit.gpgsign true && git config gpg.program "$t/bin/gpg-ko"
avant=$(n); printf -- '- [ ] d\n' >> docs/superpowers/plans/p.md
hook "$PWD/docs/superpowers/plans/p.md" >/dev/null
expect "signature gpg activée : commit sans rien demander" "$((avant + 1))" "$(n)"
git config --unset commit.gpgsign

git switch -q main
avant=$(n); printf '# Q\n\n- [ ] a\n' > docs/superpowers/plans/q.md
hook "$PWD/docs/superpowers/plans/q.md" >/dev/null
expect "sur main : aucun commit" "$avant" "$(n)"

export FAKE_LOGIN=tom7
git switch -q --no-track -c tom origin/main
avant=$(n); printf '# R\n\n- [ ] a\n' > docs/superpowers/plans/r.md
hook "$PWD/docs/superpowers/plans/r.md" >/dev/null
expect "branche absente sur origin : aucun commit" "$avant" "$(n)"

exit $ko
