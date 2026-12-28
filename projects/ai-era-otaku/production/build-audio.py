"""Narration stem from the approved-reference PCM (constant per-scene gain, global
-16 LUFS gain + short limiter) and the approved YouTube Audio Library track ducked
under speech. Recordings that carry only the game's own sound keep it at -28 LUFS, the
Unity demos get their own made-from-scratch effects; commentary and trailer music stay out.
Also writes narration-free-mix.wav (game, effects and music only) for dubbed versions."""
from pathlib import Path
import json, math, subprocess, hashlib, sys
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; O = P / 'production/local/edit'
project = json.loads((P / 'project.json').read_text(encoding='utf8')); N = R / project['tts']['outputDir']
def run(args, name):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-y', *args], cwd=R, capture_output=True); (O / (name + '.log')).write_bytes(p.stderr)
    if p.returncode: raise RuntimeError(p.stderr.decode(errors='replace')[-3000:])
    return p.stderr.decode(errors='replace')
def db(v): return float(20 * np.log10(max(float(v), 1e-10)))
def rms(a): return float(np.sqrt(np.mean(a * a))) if len(a) else 0.
def speech_mask(n, rate, words):
    mask = np.zeros(n, dtype=bool)
    for w in words:
        a, b = w['timestamp']
        if a is None or b is None: continue
        mask[max(0, round(a * rate)):min(n, round(b * rate))] = True
    return mask
plan = json.loads((O / 'edit-plan.json').read_text(encoding='utf8')); duration = plan['totalFrames'] / 60; LEAD = plan['leadSeconds']
assert plan.get('timing') == 'measured-and-asr-aligned'
sr = 48000; voice = np.zeros(round(duration * sr), dtype=np.float32); reports = []
sys.path.insert(0, str(R / 'projects/shorts-dev-claude/kit')); import sfx
for s in plan['scenes']:
    f = N / 'chunks' / (s['id'] + '-scene.wav'); a, r = sf.read(f, dtype='float32'); assert r == sr
    q = json.loads((N / 'asr' / (s['id'] + '.json')).read_text(encoding='utf8')); assert q['audio_sha256'] == hashlib.sha256(f.read_bytes()).hexdigest()
    mask = speech_mask(len(a), sr, q['words']); level = db(rms(a[mask]))
    # Equalize scenes on the median of 1 s speech windows (perceptual level), not on peak-weighted RMS.
    wl = [db(rms(a[i:i + sr][mask[i:i + sr]])) for i in range(0, len(a) - sr, round(sr * .5)) if mask[i:i + sr].sum() >= sr * .25]
    median = float(np.median(wl)) if wl else level; gain = float(10 ** ((-21 - median) / 20))
    out = a * gain; edge = min(round(.006 * sr), len(out) // 2); out[:edge] *= np.linspace(0, 1, edge); out[-edge:] *= np.linspace(1, 0, edge)
    start = round((s['paragraphs'][0]['start'] + LEAD) * sr); voice[start:start + len(out)] = out
    windows = []
    for i in range(0, len(a) - sr, round(sr * .5)):
        m = mask[i:i + sr]; v = a[i:i + sr][m]
        if len(v) >= sr * .25: windows.append({'time': i / sr, 'sourceSpeechDbfs': db(rms(v)), 'afterConstantGainDbfs': db(rms(v * gain))})
    reports.append({'scene': s['id'], 'sourceSha256': q['audio_sha256'], 'sourceSpeechRmsDbfs': level, 'fixedGainDb': db(gain), 'windows': windows, 'noSourcePcmOverwrite': True})
sf.write(O / 'voice-fixed-gain.wav', voice, sr, subtype='FLOAT')
# Qwen syllable onsets carry 40–110 ms bursts 15–18 dB above the speech median (crest 23–30 dB in
# every take). Taming only those peaks (threshold 8 dB above the −22 dBFS speech median, peak
# detection) keeps ordinary speech untouched and stops the −16 LUFS gain from driving the limiter.
TAME = 'acompressor=threshold=0.2:ratio=4:attack=2:release=80:knee=2:detection=peak:makeup=1'
run(['-i', str(O / 'voice-fixed-gain.wav'), '-af', TAME, '-c:a', 'pcm_f32le', str(O / 'voice-tamed.wav')], 'voice-tame')
# Measure the delivered dual-mono image: BS.1770 sums both channels, so a mono file reads 3 LU quieter than the stereo stem it becomes.
logs = run(['-i', str(O / 'voice-tamed.wav'), '-af', 'pan=stereo|c0=c0|c1=c0,loudnorm=I=-16:TP=-2:LRA=9:print_format=json', '-f', 'null', '-'], 'voice-measure')
stats = json.loads(logs[logs.rfind('{'):logs.rfind('}') + 1]); gainDb = -16 - float(stats['input_i'])
norm = f'volume={gainDb}dB:precision=double,alimiter=limit=0.7499:attack=5:release=50:level=false:latency=true'
run(['-i', str(O / 'voice-tamed.wav'), '-af', norm + ',pan=stereo|c0=c0|c1=c0', '-ar', '48000', '-c:a', 'pcm_s24le', str(O / 'narration-stem.wav')], 'voice-normalize')
music = R / 'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert hashlib.sha256(music.read_bytes()).hexdigest() == '06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
musicDuration = float(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', str(music)]))['format']['duration'])
repeat = max(1, math.ceil((duration - 1) / (musicDuration - 1))); inputs = sum((['-i', str(music)] for _ in range(repeat)), []); filters = []; last = '0:a'
for i in range(1, repeat): filters.append(f'[{last}][{i}:a]acrossfade=d=1:c1=tri:c2=tri[m{i}]'); last = f'm{i}'
filters.append(f'[{last}]atrim=duration={duration},loudnorm=I=-32:TP=-6:LRA=7,afade=t=in:st=0:d=0.45,afade=t=out:st={duration - .45}:d=0.45[music]')
run([*inputs, '-filter_complex', ';'.join(filters), '-map', '[music]', '-t', str(duration), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', str(O / 'music-stem.wav')], 'music-level')
# --- the games' own sound and the demo effects
game = np.zeros((round(duration * sr), 2), dtype=np.float32); used = []
for c in plan['cuts']:
    a0 = round(c['startFrame'] / 60 * sr); n = round(c['frames'] / 60 * sr)
    if c.get('gameSound'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['sourceStart']), '-t', str(c['frames'] / 60), '-i', c['sourceFile'], '-vn', '-af', 'loudnorm=I=-28:TP=-6:LRA=9', '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)[:n].copy(); f = min(round(.12 * sr), len(y) // 3); y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]; game[a0:a0 + len(y)] += y; used.append({'cut': c['id'], 'source': c['source'], 'kind': 'the recording\'s own game sound'})
    elif c['footage'] == 'own-unity-demo':
        ev = []
        for line in (Path(c['sourceFile']).parent / 'trace.jsonl').read_text(encoding='utf8').splitlines():
            q = json.loads(line)
            if q['shot'] == c['unity']['shot'] and q.get('snd') and q['f'] < c['frames'] - 6: ev.append((round(q['f'] / 60 * sr), q['snd']))
        if ev: y = sfx.track(ev, n); y = y if y.ndim == 2 else np.repeat(y[:, None], 2, 1); game[a0:a0 + n] += .30 * y[:n]; used.append({'cut': c['id'], 'source': c['source'], 'kind': 'own effects', 'events': len(ev)})
sf.write(O / 'game-stem.wav', game, sr, subtype='FLOAT')
DUCK = 'sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350'
graph = f'[0:a]asplit=3[voice][s1][s2];[1:a][s1]{DUCK}[bg];[2:a][s2]{DUCK}[gm];[bg]asplit=2[bg1][bg2];[gm]asplit=2[gm1][gm2];[voice][bg1][gm1]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.794:level=false:latency=true[out];[bg2][gm2]amix=inputs=2:normalize=0:duration=first[free]'
run(['-i', str(O / 'narration-stem.wav'), '-i', str(O / 'music-stem.wav'), '-i', str(O / 'game-stem.wav'), '-filter_complex', graph, '-map', '[out]', '-t', str(duration), '-ar', '48000', '-c:a', 'pcm_s24le', str(O / 'final-mix.wav'), '-map', '[free]', '-t', str(duration), '-ar', '48000', '-c:a', 'pcm_s24le', str(O / 'narration-free-mix.wav')], 'final-mix')
report = {'scenes': reports, 'gameAudio': used, 'gameAudioRule': 'commentary tracks and the store trailer music are not used', 'duration': duration, 'normalizationMeasurementOnly': stats, 'voiceGainMode': 'line-level-equalized-takes + onset-peak-taming + constant-global-gain + short-peak-limiter', 'onsetTaming': TAME, 'globalGainDb': gainDb, 'musicInitialLufs': -32, 'music': 'Nimbus — Eveningland (YouTube Audio Library, approved license file)', 'voiceDucked': False, 'amixNormalize': False, 'sourcePcmPreserved': True, 'sourceToStemToEncodedContinuity': 'pending', 'fullFinalAsr': 'pending', 'humanWholeListening': 'pending'}
(O / 'audio-build.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print('Mixed', duration, 'seconds')
