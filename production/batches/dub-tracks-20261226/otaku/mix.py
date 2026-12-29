"""The sound of the finished video with a foreign voice in place of the Korean one: the same music and game stems, ducked by the new voice.
usage: mix.py <lang,lang>   ("ko" mixes the Korean stem the same way into temp/ and compares it with the finished sound, to prove the recipe)"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parents[4]; E = R / 'projects/ai-era-otaku/production/local/edit'; O = Path('E:/YamyamProduction/dub-tracks/otaku'); SR = 48000
job = json.loads((O / 'jobs/a.json').read_text(encoding='utf8')); D = job['duration']; n = round(D * SR)
DUCK = 'sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350'   # as in projects/ai-era-otaku/production/build-audio.py
def ff(*a): subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y', *map(str, a)], check=True)
def lufs(p):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-map', '0:a:0', '-af', 'aformat=channel_layouts=stereo,ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode('utf8', 'ignore'); s = t[t.rindex('Summary:'):]
    return float(s.split('I:')[1].split('LUFS')[0]), float(s.split('Peak:')[1].split('dBFS')[0])
master = lufs(E / 'final-mix.wav')[0]; ko = lufs(E / 'narration-stem.wav')[0]
for l in sys.argv[1].split(','):
    v = E / 'narration-stem.wav' if l == 'ko' else O / f'work/{l}.voice.wav'; g = ko - lufs(v)[0]; out = O / ('temp' if l == 'ko' else 'output') / l; out.mkdir(parents=True, exist_ok=True); raw = O / f'temp/{l}.mix.wav'
    ff('-i', v, '-i', E / 'music-stem.wav', '-i', E / 'game-stem.wav', '-filter_complex',
       f'[0:a]aresample={SR},aformat=channel_layouts=stereo,volume={g}dB,apad=whole_len={n},asplit=3[voice][s1][s2];[1:a]apad=whole_len={n}[m];[2:a]apad=whole_len={n}[q];[m][s1]{DUCK}[bg];[q][s2]{DUCK}[gm];[voice][bg][gm]amix=inputs=3:normalize=0:duration=first,atrim=end_sample={n},alimiter=limit=0.794:level=false:latency=true[out]',
       '-map', '[out]', '-ar', SR, '-c:a', 'pcm_f32le', raw)
    if l == 'ko':
        a, _ = sf.read(str(raw), dtype='float32'); b, _ = sf.read(str(E / 'final-mix.wav'), dtype='float32'); k = min(len(a), len(b)); print('ko difference', round(20 * np.log10(np.sqrt(((a[:k] - b[:k]) ** 2).mean()) / np.sqrt((b[:k] ** 2).mean()) + 1e-9), 1), 'dB'); raw.unlink(); continue
    gain = master - lufs(raw)[0]; ceil = -2.0; f = out / f'otaku.{l}.mp3'
    for _ in range(3):
        ff('-i', raw, '-af', f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10 ** (ceil / 20):.6f}:level=false:latency=true,aresample={SR}', '-c:a', 'libmp3lame', '-b:a', '128k', f); I, P = lufs(f)
        if abs(I - master) < .7 and P < -1: break
        gain += master - I; ceil -= max(0, P + 1.3)
    s = sf.info(str(f)).duration; assert abs(s - D) < .1, (l, s, D); assert f.stat().st_size < 10e6, f.stat().st_size
    rep = dict(lang=l, file=str(f), seconds=round(s, 3), video=D, lufs=I, master=master, peak=P, voiceGainDb=round(g, 1), bytes=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest()); (O / f'work/mix-{l}.json').write_text(json.dumps(rep, indent=0)); raw.unlink(); print(rep)
