# voices.sh <job> <report>: speak and transcribe in turns of eight minutes, leaving the graphics card free for a minute in between
cd /d/Github/VideoEditing; O=E:/YamyamProduction/dub-tracks/shorts50; export TEMP="$O/temp" TMP="$O/temp"; P=qwen3-tts/.venv/Scripts/python.exe; D=production/batches/dub-tracks-20261226
while true; do $P -X utf8 $D/dub_voice.py $O/jobs/$1.json $O/audio --batch 8 --wait 7200 --minutes 8 >> $O/work/tts-$1.log 2>&1; c=$?; [ $c -eq 3 ] || break; sleep 60; done
[ $c -eq 0 ] || { echo "voice stopped with code $c"; tail -5 $O/work/tts-$1.log; exit $c; }
$P -X utf8 $D/dub_check.py $O/jobs/$1.json $O/audio $O/work/check-$1.json --below 0.85 --wait 7200 > $O/work/check-$1.log 2>&1; echo "check code $?"; grep speed $O/work/tts-$1.log | tail -3; grep '^##' $O/work/check-$1.log
