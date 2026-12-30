"""Assemble C13 after recording its TSV rows with voxcpm-tts/channel_voice.py.

The narration clock starts at zero. The editor adds the intro and outro.
Usage: voice.py path/to/c13-voice [--prepare]
"""
import argparse
import hashlib
import json
import math
import re
import sys
import wave
from itertools import groupby
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'voxcpm-tts'))
from level import _active, _levels

SOURCE = Path(__file__).with_name('script.tsv')
RATE = 48000


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def script():
    rows = []
    for line in SOURCE.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():
            continue
        scene, ko, en = line.split('\t')
        if not re.fullmatch(r'\d{2}', scene) or not ko or not en:
            raise ValueError(line)
        rows.append(dict(id=f'{len(rows) + 1:03d}', scene=scene, ko=ko, en=en))
    return rows


def read_take(path, text):
    with wave.open(str(path), 'rb') as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
            raise ValueError(f'Unexpected recording format: {path}')
        data = w.readframes(w.getnframes())
    x = np.frombuffer(data, '<i2').astype(np.float32) / 32768
    levels, _ = _levels(x, RATE)
    active = _active(levels)
    if not active.any() or np.abs(x).max() >= .999:
        raise ValueError(f'Missing speech or clipping: {path}')
    median = float(np.median(levels[active]))
    peak = 20 * math.log10(float(np.abs(x).max()))
    speed = len(re.findall(r'[가-힣]', text)) * RATE / len(x)
    # A pause can look like a 6 dB drop. Keep the 400 ms windows for listening,
    # not for automatic compression of a natural pause.
    hop = RATE // 10
    frames = x[:len(x) // hop * hop].reshape(-1, hop)
    power = np.convolve(np.mean(frames ** 2, axis=1), np.ones(4) / 4, 'valid')
    rms = 10 * np.log10(power + 1e-12)
    dips = []
    for low, group in groupby(enumerate(rms < np.median(rms) - 6), key=lambda p: p[1]):
        if low:
            indices = [i for i, _ in group]
            if len(indices) >= 5:
                dips.append([indices[0] / 10, (indices[-1] + 4) / 10])
    return data, dict(activeDb=round(median, 2), peakDb=round(peak, 2),
                      syllablesPerSecond=round(speed, 2), quietWindowsSeconds=dips)


def assemble(out, rows):
    takes = json.loads((out / 'takes.json').read_text(encoding='utf-8'))
    timing, levels = [], []
    clock = 0
    with wave.open(str(out / 'voice.part.wav'), 'wb') as mix:
        mix.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        for r in rows:
            key = r['id']
            take = takes[key]
            if take['text'] != r['ko']:
                raise ValueError(f'Take {key} belongs to a different script')
            data, stats = read_take(out / (key + '.wav'), r['ko'])
            if timing:
                # The channel renderer already retains a short lead and tail.
                pause = .42 if r['scene'] != timing[-1]['scene'] else .22 if timing[-1]['ko'].endswith('?') else .15
                silence = round(RATE * pause)
                mix.writeframesraw(bytes(2 * silence))
                clock += silence
            samples = len(data) // 2
            timing.append(dict(**r, startSample=clock, endSample=clock + samples,
                               start=clock / RATE, end=(clock + samples) / RATE, duration=samples / RATE))
            mix.writeframesraw(data)
            clock += samples
            levels.append(dict(id=key, off=take['off'], **stats))
    (out / 'voice.part.wav').replace(out / 'voice.wav')
    save(out / 'timing.json', timing)
    jumps = [b['id'] for a, b in zip(levels, levels[1:]) if abs(a['activeDb'] - b['activeDb']) >= 3]
    save(out / 'voice-review.json', dict(sampleRate=RATE, lineCount=len(rows), seconds=clock / RATE,
                                         scriptSha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                                         joinLevelCheck=jumps,
                                         readBackCheck=[x['id'] for x in levels if x['off'] > 1],
                                         levels=levels))
    print(f'{len(rows)} takes, {clock/RATE:.3f} seconds, narration only')


if __name__ == '__main__':
    arg = argparse.ArgumentParser()
    arg.add_argument('out', type=Path)
    arg.add_argument('--prepare', action='store_true')
    args = arg.parse_args()
    if args.out.resolve().drive.upper() not in ('D:', 'E:'):
        raise SystemExit('Choose D: or E: for the recording directory.')
    lines = script()
    if args.prepare:
        args.out.mkdir(parents=True, exist_ok=True)
        save(args.out / f'lines-{len(lines)}.json', [dict(id=r['id'], text=r['ko']) for r in lines])
    else:
        assemble(args.out, lines)
