"""Machine read-back of one recorded take. This is not a person listening.

It prints, per scene, what a second look at the audio can show without ears:
  - where the read-back text differs from the script (digits versus spelled numbers are folded first),
  - whether the first or last syllable is missing in the read-back,
  - how the recording starts and ends (speech already loud in the first 8 ms, speech still loud in the
    last 20 ms, or a sudden drop just before the end),
  - pauses longer than 0.9 s inside the scene and the level of each third of the scene.

Example: hear.py --work local/sakurai-we13/<digest>
"""
import argparse
import difflib
import re
from pathlib import Path

import numpy as np
import soundfile as sf

from inventory import HERE, LOCAL, load

UNITS = {'영': 0, '공': 0, '일': 1, '이': 2, '삼': 3, '사': 4, '오': 5, '육': 6, '칠': 7, '팔': 8, '구': 9}
NATIVE = '하나 한 둘 두 셋 세 넷 네 다섯 여섯 일곱 여덟 아홉 열 스무 스물 서른 마흔 쉰 첫 번 째'.split()


def plain(text):
    return re.sub(r'[\W_]', '', text).casefold()


def digitless(text):
    """Drop digits and the syllables that usually spell them, so 1초 and 일 초 compare as equal."""
    text = re.sub(r'\d+', '#', plain(text))
    text = re.sub('[' + ''.join(UNITS) + '십백천만억분의점]+', '#', text)
    for word in NATIVE:
        text = text.replace(word, '#')
    return re.sub('#+', '#', text)


def db(x):
    return 20 * np.log10(max(float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0, 1e-6))


def edges(wave, rate):
    ms = lambda n: int(rate * n / 1000)
    frame = ms(5)
    level = np.array([db(wave[i:i + frame]) for i in range(0, len(wave) - frame, frame)])
    loud = np.flatnonzero(level > -38)
    first = loud[0] * 5 if len(loud) else None
    last = (len(level) - 1 - loud[-1]) * 5 if len(loud) else None
    tail = [db(wave[-ms(a):-ms(b)] if b else wave[-ms(a):]) for a, b in ((60, 40), (40, 20), (20, 0))]
    quiet, run, pauses = level < -45, 0, []
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run * 5 == 900:
            pauses.append(round((i * 5 - 900) / 1000, 2))
    third = len(wave) // 3
    voiced = [db(part[np.abs(part) > 10 ** (-40 / 20)]) for part in (wave[:third], wave[third:2 * third], wave[2 * third:])]
    return dict(startMs=first, head8=round(float(db(wave[:ms(8)])), 1), endGapMs=last,
                tail=[round(float(x), 1) for x in tail], pauses=pauses, thirds=[round(float(x), 1) for x in voiced])


def differences(expected, heard):
    a, b = plain(expected), plain(heard)
    marks = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            marks.append((a[max(0, i - 3):i] + '[' + a[i:j] + '>' + b[k:m] + ']' + a[j:j + 3]))
    da, dbb = digitless(expected), digitless(heard)
    words = difflib.SequenceMatcher(None, da, dbb, autojunk=False).ratio()
    return marks, round(words, 4), a[:2] == b[:2], a[-2:] == b[-2:]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--work', type=Path, required=True)
    work = (HERE / parser.parse_args().work).resolve()
    assert work.is_relative_to(LOCAL)
    name = load(work / 'tts-manifest.json')['slug']
    report = load(work / 'voice' / (name + '.asr-review.json'))
    for row in report['scenes']:
        sid = row['scene']
        wave, rate = sf.read(work / 'voice/chunks' / (sid + '-scene.wav'), dtype='float32')
        if wave.ndim > 1:
            wave = wave.mean(axis=1)
        e = edges(wave, rate)
        marks, ratio, head, tail = differences(row['expected'], row['recognized'])
        flags = []
        if not head:
            flags.append('first syllable differs')
        if not tail:
            flags.append('last syllable differs')
        if e['head8'] > -30:
            flags.append('loud in first 8 ms')
        if e['tail'][2] > -32:
            flags.append('loud in last 20 ms')
        if e['tail'][1] - e['tail'][2] > 20 and e['tail'][1] > -30:
            flags.append('sudden drop before end')
        if e['pauses']:
            flags.append('pause over 0.9 s at ' + ','.join(map(str, e['pauses'])))
        if max(e['thirds']) - min(e['thirds']) > 9:
            flags.append('level differs between thirds')
        if ratio < .97:
            flags.append('wording differs beyond numbers')
        print(f"{sid} {len(wave) / rate:6.2f}s sim {row['similarity']:.3f} nonNumber {ratio:.3f} "
              f"start {e['startMs']}ms head {e['head8']} tail {e['tail']} gap {e['endGapMs']}ms thirds {e['thirds']}")
        if marks:
            print('    diff:', ' '.join(marks)[:300])
        if flags:
            print('    CHECK:', '; '.join(flags))


if __name__ == '__main__':
    main()
