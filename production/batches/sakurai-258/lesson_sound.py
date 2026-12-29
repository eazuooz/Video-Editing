"""Mix Work Ethic episodes on the same 60 fps clock used for the picture."""
from pathlib import Path
import math
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import correlate

from inspect_design import ROOT, TEACH, pcm, sha
from inventory import load, save

# Use the approved D-series paragraph leveling, sidechains, music and limiter.
sys.path.insert(0, str(TEACH))
from narration_levels import prepare
from render_episode import mix_prepared_audio

BRAND, OUTRO, FPS = 120, 600, 60
RATE = 48000
SPF = RATE // FPS


def windows(module, clock):
    """Map [start, end) progress intervals onto the first sampled frame at each edge."""
    previous = BRAND
    for sc in clock['scenes']:
        a, b = sc['startFrame'], sc['endFrameExclusive']
        end = sc['actionEndFrameExclusive']
        if not (previous == a < end <= b):
            raise ValueError(('Unexpected scene clock', sc))
        previous = b
        last = a
        for key, u, v, x, y in module.audio_windows(sc['id']):
            start = a + math.ceil(u * (end-a) - 1e-7)
            stop = a + math.ceil(v * (end-a) - 1e-7)
            if not (last <= start < stop <= end and 0 <= x < y):
                raise ValueError(('Sound crosses a cut or a hold', sc, start, stop))
            yield sc['id'], key, start, stop, x, y
            last = stop
    if previous != BRAND + clock['bodyFrames']:
        raise ValueError('Scene lengths disagree with bodyFrames')


def _native(path, x, y, frames, *, solo=False, preserve_dynamics=False):
    """Fit a single audible cut. Reset each source clock to avoid cumulative drift."""
    count = SPF * frames
    rate = (y-x)*FPS / frames
    if not .5 <= rate <= 2:
        raise ValueError(f'Check the picture speed of {path.name}: {rate:.3f}x')
    # The two-second lead is added by the shared mixer, never by a source decoder.
    tempo = '' if abs(rate-1) < 1e-8 else f'atempo={rate:.10f},'
    # In a level comparison, normalize the clip once. Automatic gain riding
    # would partially erase the differences between consecutive footfalls.
    level = '' if preserve_dynamics else f'loudnorm=I={-17 if solo else -23}:TP=-4:LRA=10,'
    graph = (f'asetpts=N/SR/TB,{tempo}{level}'
             f'aresample=48000,apad,atrim=end_sample={count},'
             f'afade=t=in:ns=480,afade=t=out:ss={count-480}:ns=480')
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-filter_threads', '2',
        '-ss', str(x), '-t', str(y-x), '-i', str(path), '-map', '0:a:0', '-af', graph,
        '-ac', '2', '-ar', str(RATE), '-f', 's16le', '-'],
        creationflags=subprocess.CREATE_NO_WINDOW)
    part = np.frombuffer(raw, dtype='<i2').reshape(-1, 2)
    if len(part) != count or not np.any(part):
        raise ValueError(('Silent or truncated native sound', path, x, y))
    if preserve_dynamics:
        if not solo or tempo:
            raise ValueError('Only isolated, normal-speed examples may retain their dynamics')
        peak = np.abs(part.astype(np.int32)).max()
        target = round(32768 * 10**(-7/20))  # -7 dBFS sample peak
        return np.rint(part.astype(np.float64) * (target / peak)).astype('<i2')
    return part


def _excerpt(module, sid, path, x, y, frames, *, solo):
    # Continuous test tones need more headroom than percussive demonstrations.
    keep = sid in getattr(module, 'PRESERVE_DYNAMICS', ())
    trim = getattr(module, 'LISTENING_TRIM_DB', {}).get(sid, 0)
    if trim and (not solo or not -18 <= trim <= 0):
        raise ValueError(f'Invalid listening trim for {sid}: {trim}')
    data = _native(path, x, y, frames, solo=solo, preserve_dynamics=keep)
    if not trim:
        return data
    return np.rint(data.astype(float) * 10**(trim/20)).astype('<i2')


def _levels(work, narration, clock):
    info = sf.info(narration)
    duration = info.frames / info.samplerate
    if info.channels != 1 or abs(duration*FPS-clock['bodyFrames']) > 1:
        raise ValueError('Supply the mono body narration, before branding and outro')
    receipt = narration.with_suffix('.json')
    if receipt.is_file():
        data = load(receipt)
        if isinstance(data, dict) and data.get('paragraphs') and data.get('outputSha256') == sha(narration):
            return narration, data
    timing = narration.with_suffix('.timing.json')
    if not timing.is_file():
        timing = work/'speech-clock.json'
        entries = [dict(scene_id=s['id'], start=(s['startFrame']-BRAND)/FPS,
                        end=(s.get('voiceEndFrameExclusive', s['endFrameExclusive'])-BRAND)/FPS)
                   for s in clock['scenes']]
        entries[-1]['end'] = min(entries[-1]['end'], duration)
        save(timing, dict(entries=entries, sample_rate=info.samplerate, duration_seconds=duration))
    balanced = work/'narration-balanced.wav'
    if balanced == narration:
        balanced = work/'leveled.wav'
    return balanced, prepare(narration, timing, balanced)


def _alignment(mix, voice, clock):
    """Check the actual AAC against the leveled mono reference at every scene."""
    ref, audio = pcm(voice), pcm(mix)
    expected = (clock['bodyFrames'] + BRAND + OUTRO) * 200  # decoded at 12 kHz
    if abs(len(audio)-expected) > 720:
        raise ValueError(('Wrong final AAC duration', len(audio), expected))
    rows = []
    for s in clock['scenes']:
        start, end = s['startFrame']*200, s['endFrameExclusive']*200
        probe = ref[start-BRAND*200:end-BRAND*200]
        region = audio[start-4200:end+4200]
        i = int(correlate(region, probe, mode='valid', method='fft').argmax())
        actual = region[i:i+len(probe)]
        den = math.sqrt(float(np.sum(probe**2))*float(np.sum(actual**2)))
        score = float(np.sum(probe*actual))/den if den else 0.
        rows.append(dict(scene=s['id'], offsetMs=(i-4200)/12, correlation=score,
                         passed=abs(i-4200) <= 480 and score >= .65))
    return rows


def music_pauses(module, clock, cuts):
    """Join adjacent listening examples. Use the same absolute clock as captions."""
    solo = set(getattr(module, 'SOLO_AUDIO_SCENES', ()))
    if not solo.issubset({sid for sid, *_ in cuts}):
        raise ValueError('A listening exercise is missing its sound')
    spans = []
    for scene in clock['scenes']:
        if scene['id'] not in solo:
            continue
        a, b = scene['startFrame']/FPS, scene['endFrameExclusive']/FPS
        if spans and spans[-1][1] == a:
            a = spans.pop()[0]
        spans.append((a,b))
    # The mixer updates gain by audio block. Clear the bed ahead of exact A/B listening tests.
    lead = getattr(module, 'MUSIC_PREROLL_FRAMES', 0) / FPS
    return [(max(0, begin - lead), end) for begin, end in spans]


def integrated_gain(path):
    """Measure the mono programme once. Never raise room tone between words."""
    result = subprocess.run(
        ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', str(path),
         '-af', 'ebur128=framelog=verbose', '-f', 'null', '-'],
        stderr=subprocess.PIPE, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    matches = re.findall(rb'\bI:\s+(-?[0-9.]+) LUFS', result.stderr)
    if not matches or not -36 < float(matches[-1]) < -6:
        raise ValueError('Check integrated voice loudness before mixing')
    return round(-16.0 - float(matches[-1]), 3)


def make_mix(work: Path, module, clock: dict, sources: dict, narration: Path) -> Path:
    """Return an AAC mix. Inputs are a body-only mono WAV and absolute video frames."""
    work = Path(work).resolve()
    if work.drive.upper() not in ('D:', 'E:'):
        raise ValueError('Audio work belongs on the production drives')
    work.mkdir(parents=True, exist_ok=True)
    music = ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    if not music.is_file() or not music.with_suffix('.LICENSE.md').is_file():
        raise FileNotFoundError('Missing channel bed or its licence')
    expected = {'fps': FPS, 'brandFrames': BRAND, 'bodyEndFrameExclusive': BRAND+clock['bodyFrames']}
    if any(clock.get(k, v) != v for k, v in expected.items()):
        raise ValueError('Clock and mixer frame conventions disagree')
    if 'narrationSha256' in clock and sha(Path(narration)) != clock['narrationSha256']:
        raise ValueError('Voice take changed after subtitles were timed')
    cuts = list(windows(module, clock))
    if clock.get('channelVoice'):
        voice = Path(narration).resolve()
        levels = dict(channel=clock['channelVoice'], method='channel paragraph normalization', outputSha256=sha(voice))
    else:
        voice, levels = _levels(work, Path(narration).resolve(), clock)
    ambient = np.zeros((clock['bodyFrames']*SPF, 2), dtype='<i2')
    tracks = []
    for sid, key, start, end, x, y in cuts:
        # The pillar audio was cut to the same time zero as the local video.
        audio_key = 'pillarAudio' if key == 'pillar' else key
        src = ROOT / sources[audio_key]
        scene = next(s for s in clock['scenes'] if s['id'] == sid)
        lead = scene.get('listenFirstFrames', 0)
        if lead and (sid not in getattr(module, 'SOLO_AUDIO_SCENES', ()) or end > scene['startFrame']+lead):
            raise ValueError(f'Listening example overlaps the narration in {sid}')
        data = _excerpt(module, sid, src, x, y, end-start, solo=bool(lead))
        ambient[(start-BRAND)*SPF:(end-BRAND)*SPF] = data
        tracks.append(dict(scene=sid, video=key, audio=audio_key, startFrame=start,
                           endFrameExclusive=end, sourceStart=x, sourceEnd=y))
    audio_path = work/'game.wav'
    sf.write(audio_path, ambient, RATE, subtype='PCM_16')
    del ambient
    listing = work/'ambient-list.txt'
    listing.write_text("file 'game.wav'\n", encoding='utf-8')
    target = work/'mix.m4a'
    pauses = music_pauses(module, clock, cuts)
    bed = work/'music-and-effects.flac'
    gain = integrated_gain(voice) if clock.get('channelVoice') else None
    if gain is not None:
        levels['integratedGainDb'] = gain
    mix_prepared_audio(voice, music, listing, clock['bodyFrames'], target, music_pauses=pauses,
                       bed=bed, voice_gain_db=gain)
    stem = sf.info(bed)
    if (stem.samplerate, stem.channels, stem.frames) != (RATE, 2, (clock['bodyFrames']+BRAND+OUTRO)*SPF):
        raise ValueError(f'Check the dubbing bed length: {stem}')
    scores = _alignment(target, voice, clock)
    save(work/'mix.json', dict(sha256=sha(target), levels=levels, music=str(music),
                               dubbingBed=dict(name=bed.name,sha256=sha(bed),samples=stem.frames),
                               frameCount=BRAND+clock['bodyFrames']+OUTRO, tracks=tracks,
                               alignment=scores, musicPausesSeconds=pauses, humanListened=False))
    if not all(r['passed'] for r in scores):
        raise ValueError(f'Review the scene alignment in {work / "mix.json"}')
    return target
