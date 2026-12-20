#!/bin/bash
# Full build of one episode after the script and pilot are settled:
# (tts+)asr -> Unity full capture -> mix -> compose -> package -> verify
# usage: bash projects/shorts-dev-claude/build.sh <ep> [from-stage: voice|asr|capture|mix|compose|package|verify]
set -euo pipefail
cd /d/Github/VideoEditing
EP="$1"; FROM="${2:-voice}"; K=projects/shorts-dev-claude/kit; RUN="bash projects/shorts-dev-claude/run.sh qwen3-tts/.venv/Scripts/python.exe -X utf8"
stages=(voice asr capture mix compose package verify); go=0
for s in "${stages[@]}"; do
  [ "$s" = "$FROM" ] && go=1; [ $go = 1 ] || continue
  echo "[$(date +%H:%M:%S)] $EP $s"
  case $s in
    voice) $RUN $K/voice.py $EP tts ;;
    asr) $RUN $K/voice.py $EP asr ;;
    capture) $RUN $K/compose.py $EP job full; $RUN $K/unity_run.py $EP full; grep -c . /d/YamyamProduction/shorts-dev-claude/v1/captures/$(printf %03d $EP)/full/trace.jsonl ;;
    mix) $RUN $K/mix.py $EP ;;
    compose) $RUN $K/compose.py $EP render ;;
    package) $RUN $K/package.py $EP ;;
    verify) $RUN $K/verify.py $EP ;;
  esac
done
echo "[$(date +%H:%M:%S)] $EP DONE"
