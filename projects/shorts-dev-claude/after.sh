#!/bin/bash
# usage: after.sh <log-to-wait-for> <ep> <stage>   — run a build after another build's log reports DONE or stops growing with an error
W=/d/YamyamProduction/shorts-dev-claude/v1/work
while ! grep -q " DONE$\|Traceback\|Error" "$1" 2>/dev/null; do sleep 10; done
bash /d/Github/VideoEditing/projects/shorts-dev-claude/build.sh "$2" "$3" > "$W/build-$2.log" 2>&1
