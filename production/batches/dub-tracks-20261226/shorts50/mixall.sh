# mixall.sh: loudness of every video first, then all languages in four groups at low priority
cd /d/Github/VideoEditing; O=E:/YamyamProduction/dub-tracks/shorts50; export TEMP="$O/temp" TMP="$O/temp"; P=qwen3-tts/.venv/Scripts/python.exe
until grep -q "beds ready" $O/work/unmix.log; do sleep 2; done
$P -I -X utf8 $O/mix.py levels || exit 1
for g in es,pt fr,de it,ru zhs,ja,en; do $P -I -X utf8 $O/mix.py $g > $O/work/mix-$g.log 2>&1 & done; wait
cat $O/work/mix-*,*.log
