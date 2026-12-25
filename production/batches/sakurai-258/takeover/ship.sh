#!/bin/bash
# After my review note is written: register, verify, set the next active take, commit, phone copy.
# usage: ship.sh <code> <EP> <draftRoot> <take folder under batch> <message file> [<next code> <next take folder>]
# RESUME=1 skips the registration when an earlier run got past it (the review pages on 9355 and 9357 must be running).
set -euo pipefail
cd /d/Github/VideoEditing
S="$(cd "$(dirname "$0")" && pwd)"
P=qwen3-tts/.venv/Scripts/python.exe; B=production/batches/sakurai-258
code=$1; ep=$2; root=$3; take=$4; msg=$5
if [ -z "${RESUME:-}" ]; then
sha=$(certutil -hashfile "$(cygpath -w $B/$take/output/$ep/receipt.json)" SHA256 | sed -n 2p | tr -d '\r ')
$P -B -X utf8 $B/register_review.py $code $sha
if [ $# -ge 7 ]; then
$P -B -X utf8 - "$6" "$7" <<'PY'
import sys; sys.path.insert(0,'production/batches/sakurai-258')
from inventory import HERE, load, save
s=load(HERE/'state.json'); assert s['next']==sys.argv[1] and not s['activeVoice'], (s['next'], s['activeVoice'])
assert (HERE/sys.argv[2]/'tts-manifest.json').is_file()
s['activeVoice']={'code':sys.argv[1],'folder':sys.argv[2]}; save(HERE/'state.json',s); print('active',s['activeVoice'])
PY
fi
fi
$P -B -X utf8 $B/verify.py --hash | tail -1
bash "$S/commit.sh" "$msg" $B/state.json $B/$root/$code/delivery.json $B/$root/$code/review.md ${EXTRA:-} 2>&1 | grep -v "^warning" | tail -6
O=/d/YamyamProduction/sakurai-258/quality-20261220/phone; mkdir -p $O
ffmpeg -v error -y -i $B/$take/output/$ep/$ep.captioned.mp4 -vf scale=1280:720,fps=30 -c:v libx264 -preset medium -crf 26 -c:a aac -b:a 112k -movflags +faststart $O/$ep.phone.mp4
ls -la $O/$ep.phone.mp4 | awk '{print $5, $NF}'
