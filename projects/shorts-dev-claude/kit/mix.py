"""Voice + quiet ducked BGM master for one episode (speech-first-quieter-game-music-v1: voice -16 LUFS, added BGM -32 LUFS).
usage: mix.py <ep>"""
import sys
from common import *
import numpy as np, soundfile as sf
from compose import timeline, HEAD, FPS
import sfx, score
MUSIC = R / 'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
TAME = 'acompressor=threshold=0.2:ratio=4:attack=2:release=80:knee=2:detection=peak:makeup=1'
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def loud(f, extra=''):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', (extra + ',' if extra else '') + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode('utf8', 'replace')
    tail = s[s.rindex('Summary'):]; I = float(tail.split('I:')[1].split('LUFS')[0]); pk = float(tail.split('Peak:')[1].split('dBFS')[0]); return I, pk
def sound_events(ep, pl, runs):
    """(start sample, name) for every sound the captured demo names; needs the full capture first."""
    if not pl.get('sfx'): return []
    rows = [json.loads(l) for l in (CAP / f'{ep:03}' / 'full' / 'trace.jsonl').read_text(encoding='utf-8').splitlines()]; out = []; g = 0
    for r in runs:
        if pl['shots'][r['shot']]['type'] != 'demo': out += [((r['a'] + round(at * 60)) * 800, name) for at, name in pl['shots'][r['shot']].get('snd', [])]; continue          # our own effect over footage: [second of the shot, name]
        for i in range(r['b'] - r['a']):
            assert rows[g]['shot'] == r['shot'], ('capture does not match the narration timing', r['shot'], rows[g]['shot'])
            if rows[g].get('snd') and not (i and rows[g - 1].get('snd') == rows[g]['snd']): out.append(((r['a'] + i) * 800, rows[g]['snd']))
            g += 1
    assert g == len(rows) and out; return out
def own_music(ep, pl, runs, n):
    """Our own pieces for demos about hearing. The plan sets the loudness ("score": {"lufs": -21}); the scene names the piece on every frame (trace value "music")."""
    if not pl.get('score'): return None
    rows = [json.loads(l) for l in (CAP / f'{ep:03}' / 'full' / 'trace.jsonl').read_text(encoding='utf-8').splitlines()]; frames = [{} for _ in range(n // 800)]; g = 0
    for r in runs:
        if pl['shots'][r['shot']]['type'] != 'demo':
            if pl['shots'][r['shot']].get('quiet'): frames[r['a']:r['b']] = [dict(music='')] * (r['b'] - r['a'])          # no background piece while our own tune plays over footage
            continue
        for i in range(r['a'], r['b']): assert rows[g]['shot'] == r['shot'], ('capture does not match the narration timing', r['shot'], rows[g]['shot']); frames[i] = rows[g]; g += 1
    assert g == len(rows); made = {}
    def gain(name):
        if name not in made: f = AUD / f'{ep:03}' / 'piece.wav'; sf.write(f, score.piece(name), 48000, subtype='FLOAT'); made[name] = 10 ** ((pl['score']['lufs'] - loud(f)[0]) / 20); f.unlink()
        return made[name]
    y, keep = score.music_track(frames, n, gain); amb = pl['score'].get('amb')
    if amb: y = y + score.amb_track(frames, n, amb, gain(amb))          # a sound with its own loudness and direction on every frame
    return y, keep, sorted(made)
def mix(ep):
    check_storage(); d = AUD / f'{ep:03}'; pl, cues, runs, total = timeline(ep); n = total * 800; tm = read(d / 'timing.json')
    v, sr = sf.read(d / 'voice.wav', dtype='float32'); r2 = 48000 // sr; assert sr in (24000, 48000) and sha(d / 'voice.wav') == tm['voiceSha']   # r2: samples of the mix per voice sample
    lead = np.zeros(round(HEAD * sr), np.float32); v = np.concatenate([lead, v]); v = np.pad(v, (0, max(0, n // r2 - len(v))))[:n // r2]; sf.write(d / 'voice-timeline.wav', v, sr, subtype='FLOAT')
    ff('-i', d / 'voice-timeline.wav', '-af', TAME + ',aresample=48000,pan=stereo|c0=c0|c1=c0', '-c:a', 'pcm_f32le', d / 'voice-tamed.wav')
    I, _ = loud(d / 'voice-tamed.wav'); vg = -16 - I
    ff('-ss', '13', '-stream_loop', '-1', '-i', MUSIC, '-t', f'{n / 48000:.4f}', '-af', 'aresample=48000,aformat=channel_layouts=stereo', '-c:a', 'pcm_f32le', d / 'music-raw.wav')
    Im, _ = loud(d / 'music-raw.wav'); target = pl.get('musicLufs', -32); mg = target - Im; dur = n / 48000
    own = own_music(ep, pl, runs, n); bg = mg
    if own: m, _ = sf.read(d / 'music-raw.wav', dtype='float32', always_2d=True); m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n] * 10 ** (mg / 20) * own[1][:, None] + own[0]; sf.write(d / 'music-raw.wav', m, 48000, subtype='FLOAT'); bg = 0.0
    graph = (f'[0:a]volume={vg:.3f}dB,alimiter=limit=0.75:attack=5:release=50:level=false:latency=true,asplit=2[vo][key];'
             f'[1:a]volume={bg:.3f}dB,afade=t=in:d=0.25,afade=t=out:st={dur - 0.8:.3f}:d=0.8[bg];'
             '[bg][key]sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350:makeup=1[duck];'
             f'[vo][duck]amix=inputs=2:normalize=0,atrim=end_sample={n},alimiter=limit=0.8:level=false:latency=true[mix]')
    ff('-i', d / 'voice-tamed.wav', '-i', d / 'music-raw.wav', '-filter_complex', graph, '-map', '[mix]', '-c:a', 'pcm_f32le', d / 'mix.wav')
    events = sound_events(ep, pl, runs)
    mono = sf.read(d / 'mix.wav', dtype='float32')[0].mean(axis=1)          # speech levels are read before the effects are added, so a drum hit is not mistaken for a loud word
    if events:          # effects sit under the voice: they are added after the music has been ducked, then the peaks are limited again
        m, _ = sf.read(d / 'mix.wav', dtype='float32', always_2d=True); fx = sfx.track(events, len(m)); sf.write(d / 'mix-fx.wav', m + (fx if fx.ndim == 2 else fx[:, None]), 48000, subtype='FLOAT')
        ff('-i', d / 'mix-fx.wav', '-af', 'alimiter=limit=0.72:attack=3:release=60:level=false:latency=true', '-c:a', 'pcm_f32le', d / 'mix.wav'); (d / 'mix-fx.wav').unlink()
    corr = 0.0
    for _ in range(3):
        ff('-i', d / 'mix.wav', '-af', f'volume={corr:.3f}dB', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', d / 'master.m4a'); If, pk = loud(d / 'master.m4a')
        if pk <= -1.4 and abs(If + 16) <= 0.6: break
        corr += min(-16 - If, -1.6 - pk) if pk > -1.4 else (-16 - If)
    # per-cue speech level in the final master (same speech windows as the source takes)
    lv = []
    for c in cues:
        a = c['a'] * 800; b = c['b'] * 800; seg = mono[a:b]; k = 2400; fr = seg[:len(seg) // k * k].reshape(-1, k); e = 10 * np.log10((fr * fr).mean(axis=1) + 1e-12); vs = v[a // r2:b // r2]; vf = vs[:len(fr) * (k // r2)].reshape(-1, k // r2); ve = 10 * np.log10((vf * vf).mean(axis=1) + 1e-12); act = e[:len(ve)][ve >= ve.max() - 22]   # only frames where the narrator is speaking
        lv.append(round(float(np.median(act)) + corr, 2))
    store(d / 'mix.json', dict(ep=ep, soundEffects=len(events), frames=total, samples=n, voiceGainDb=round(vg, 3), musicGainDb=round(mg, 3), musicTargetLufs=target, duck=dict(threshold=0.045, ratio=3.2, attackMs=15, releaseMs=350), onsetTaming=TAME,
          correctionDb=round(corr, 3), finalLufs=If, finalPeakDbfs=pk, cueSpeechMedianDb=lv, cueLevelRangeDb=round(max(lv) - min(lv), 2), adjacentMaxStepDb=round(max(abs(a - b) for a, b in zip(lv, lv[1:])), 2), music='Nimbus — Eveningland (YouTube Audio Library)', musicSha=sha(MUSIC), ownMusic=dict(pieces=own[2], targetLufs=pl['score']['lufs'], source='kit/score.py, synthesised by us without samples') if own else None, masterSha=sha(d / 'master.m4a'), humanListening='pending'))
    for f in ('voice-timeline.wav', 'voice-tamed.wav', 'music-raw.wav'): (d / f).unlink()
    print('mix', round(If, 2), 'LUFS peak', pk, 'cue level range', round(max(lv) - min(lv), 2), 'dB')
if __name__ == '__main__': mix(int(sys.argv[1]))
