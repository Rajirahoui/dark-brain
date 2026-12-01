#!/usr/bin/env bash
# Hook PostToolUse : pousse un plan superpowers dès qu'il change, pour l'écran géant.
# Ne commite QUE ce plan, jamais sur main, jamais de force ; sort toujours en 0.
# Seule la détection est synchrone : le reste (gh, fetch, commit, push) part en arrière-plan.
set -u
root=${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}
f=$(sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1 | sed 's#\\\\#/#g')
case "$f" in *docs/superpowers/plans/*.md) ;; *) exit 0 ;; esac
rel=docs/superpowers/plans/${f##*docs/superpowers/plans/}
pousser() {
  cd "$root" || return
  b=$(git symbolic-ref -q --short HEAD) || return
  [ "$b" != main ] && [ "$b" = "$(bash scripts/branche.sh --slug)" ] || return
  git show-ref -q --verify "refs/remotes/origin/$b" || return   # /setup publie la branche, pas nous
  git add -- "$rel" && git commit -q -m "plan: avancement $(basename "$rel" .md)" -- "$rel" || return
  git push -q origin "$b"                                         # pre-push lance check.sh
}
if [ -n "${PLAN_PUSH_SYNC:-}" ]; then pousser >/dev/null 2>&1; else pousser </dev/null >/dev/null 2>&1 & fi
exit 0
