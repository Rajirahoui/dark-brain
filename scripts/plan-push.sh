#!/usr/bin/env bash
# Hook PostToolUse : pousse un plan superpowers dès qu'il change, pour l'écran géant.
# Ne commite QUE ce plan, jamais sur main, jamais de force ; sort toujours en 0.
# Seule la détection est synchrone : le reste (gh, fetch, commit, push) part en arrière-plan.
set -u
root=${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}
f=$(sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1 | sed 's#\\\\#/#g')
case "$f" in *docs/superpowers/plans/*.md) ;; *) exit 0 ;; esac
rel=docs/superpowers/plans/${f##*docs/superpowers/plans/}
case "/$rel/" in */../*) exit 0 ;; esac                           # …/plans/../../x.md n'est pas un plan
pousser() {
  cd "$root" || return
  export GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND='ssh -o BatchMode=yes'   # jamais de question sur le terminal du membre
  b=$(git symbolic-ref -q --short HEAD) || return
  [ "$b" != main ] && [ "$b" = "$(bash scripts/branche.sh --slug)" ] || return
  git show-ref -q --verify "refs/remotes/origin/$b" || return   # /setup publie la branche, pas nous
  git add -- "$rel" && git -c commit.gpgsign=false commit -q -m "plan: avancement $(basename "$rel" .md)" -- "$rel"
  git push -q origin "$b"   # même sans commit : la session a pu commiter le plan avant nous ; pre-push lance check.sh
}
if [ -n "${PLAN_PUSH_SYNC:-}" ]; then pousser >/dev/null 2>&1; else pousser </dev/null >/dev/null 2>&1 & fi
exit 0
