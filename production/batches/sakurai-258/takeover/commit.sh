#!/bin/bash
# isolated-index commit of explicit paths. usage: commit.sh <message-file> <path>...
set -euo pipefail
cd /d/Github/VideoEditing
S="$(cd "$(dirname "$0")" && pwd)"; MSG="$1"; shift
BR=refs/heads/codex/rendering-special-01-20261015
[ "$(git symbolic-ref HEAD)" = "$BR" ] || { echo "branch changed"; exit 1; }
OLD=$(git rev-parse HEAD)
export GIT_INDEX_FILE="$S/idx.$$"
git read-tree HEAD
git -c core.safecrlf=false add -- "$@"
if git diff --cached --name-only | grep -Ei '\.(mp4|wav|mp3|webm|mkv|mov|zip|7z|exr|png|jpe?g)$'; then echo "media staged - abort"; rm -f "$GIT_INDEX_FILE"; exit 1; fi
git diff --cached --stat
TREE=$(git write-tree)
NEW=$(git commit-tree "$TREE" -p "$OLD" -F "$MSG")
rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
git update-ref "$BR" "$NEW" "$OLD"
git reset -q "$NEW" -- "$@" || true
git push -q origin "$BR"
echo "local  $NEW"; echo "remote $(git ls-remote origin "$BR" | cut -f1)"
