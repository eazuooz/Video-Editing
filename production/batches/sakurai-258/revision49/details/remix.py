"""Rebuild the six programme mixes from their original local stems and existing channel bed."""
import os
from pathlib import Path
import subprocess
import sys

import soundfile as sf

BATCH = Path(__file__).resolve().parents[2]
AUDIT = Path('D:/YamyamProduction/sakurai-audit-20261230')
OUTPUT = AUDIT.parent / 'sakurai-revision49'
WORK = OUTPUT / 'detail-work'
WORK.mkdir(exist_ok=True, parents=True)
os.environ.update(TEMP=str(WORK), TMP=str(WORK))
sys.path.insert(0, str(BATCH))
from inventory import load, save
from lesson_sound import _alignment, mix_prepared_audio, sha


def background(music):
    """Repeat the head on the aligned downbeat, before the recording fades to silence."""
    assert music.name == 'Nimbus-Eveningland.mp3' and music.with_suffix('.LICENSE.md').is_file()
    dest = WORK / 'aligned.flac'
    # The two three-second regions are highly correlated. Linear gains sum to unity.
    graph = ('[0:a]aresample=48000,asplit=3[a][b][c];'
             '[a]atrim=end=274.875[tail1];[b]atrim=end=274.875[tail2];'
             '[tail1][tail2]acrossfade=d=3:c1=tri:c2=tri[ab];'
             '[ab][c]acrossfade=d=3:c1=tri:c2=tri')
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '2',
                    '-filter_complex_threads', '1', '-i', str(music), '-filter_complex', graph,
                    '-sample_fmt', 's32', '-c:a', 'flac', str(dest)], check=True)
    assert sf.info(dest).duration > 800
    return dest


def render(row, music):
    code = row['code']
    source = Path(row['file']).parents[2]
    folder = OUTPUT / code
    folder.mkdir(exist_ok=True)
    info = load(source / 'audio/mix.json')
    clock = load(source / 'clock/clock.json')
    levelled = source / 'audio/narration-balanced.wav'
    voice = levelled if levelled.is_file() else source / 'clock/narration.wav'
    assert sha(voice) == info['levels']['outputSha256']
    assert Path(info['music']) == music and clock['bodyFrames'] + 720 == info['frameCount']
    listing = source / 'audio/ambient-list.txt'
    assert listing.read_text(encoding='utf8').strip() == "file 'game.wav'"
    assert sf.info(source / 'audio/game.wav').frames == clock['bodyFrames'] * 800
    dest = WORK / f'{code}.m4a'
    bed = folder / f'{code}.music-and-effects.flac'
    gain = info['levels'].get('integratedGainDb')
    mix_prepared_audio(voice, WORK / 'aligned.flac', listing, clock['bodyFrames'], dest,
                       music_pauses=info['musicPausesSeconds'], bed=bed, voice_gain_db=gain)
    assert sf.info(bed).frames == info['frameCount'] * 800
    match = _alignment(dest, voice, clock)
    assert all(s['passed'] for s in match), match
    save(WORK / f'{code}.mix.json', dict(voice=sha(voice), game=sha(source / 'audio/game.wav'),
         originalMusic=sha(music), overlaps=[t for t in (271.875, 543.75) if t < info['frameCount']/60],
         gain=gain, bed=sha(bed), final=sha(dest), alignment=match))
    print(code, len(match), min(s['correlation'] for s in match), flush=True)


if __name__ == '__main__':
    episodes = {item['code']:item for item in load(AUDIT / 'core.json')}
    codes = sys.argv[1:] or ['B07', 'K05', 'L09', 'M13', 'M14', 'N13']
    track = Path(load(Path(episodes[codes[0]]['file']).parents[2] / 'audio/mix.json')['music'])
    background(track)
    for requested in codes:
        print('Mixing', requested, flush=True)
        render(episodes[requested], track)
