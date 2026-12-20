"""Audit a rendered take before recording editorial decisions or sharing it on localhost."""
import argparse
from pathlib import Path
import re
import subprocess

import av
from PIL import Image

from inventory import HERE, load, save
from inspect_design import audio_hash, check, readcues, sha


def decode(movie, *, check_picture=False):
    """Decode both streams. Flag sustained blank action areas even with bright overlays."""
    args = ['ffmpeg', '-hide_banner', '-nostats', '-v', 'info' if check_picture else 'error',
            '-xerror', '-nostdin', '-threads', '3', '-filter_threads', '1',
            '-i', str(movie), '-map', '0:v:0', '-map', '0:a:0']
    if check_picture:
        args += ['-vf', 'fps=10,crop=iw*0.56:ih*0.54:iw*0.22:ih*0.15,'
                        'scale=160:90:flags=fast_bilinear,blackdetect=d=0.3:pic_th=.995:pix_th=.04']
    result = subprocess.run(args+['-f', 'null', '-'], stderr=subprocess.PIPE,
                            creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    log = result.stderr.decode(errors='replace')
    if result.returncode:
        raise RuntimeError(f'{movie.name} decode failed: {log[-1200:]}')
    return [[float(a),float(b)] for a,b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',log)]


def contact_sheet(movie, clock, target):
    """Sample at caption centers, not around the silent gaps."""
    sheet = Image.new('RGB', (375*3, 211*len(clock['scenes'])))
    with av.open(str(movie)) as reader:
        stream = reader.streams.video[0]
        stream.thread_count = 2
        for row, scene in enumerate(clock['scenes']):
            cues = [c for c in clock['cues'] if c['scene']==scene['id']]
            for col, cue in enumerate((cues[0], cues[len(cues)//2], cues[-1])):
                i = (cue['startFrame'] + cue['endFrameExclusive']) // 2
                reader.seek(int(i/60/stream.time_base), stream=stream)
                frame = next(x for x in reader.decode(stream) if round(x.time*60) >= i)
                assert round(frame.time*60) == i
                image = frame.to_image().resize((375,211),Image.Resampling.LANCZOS)
                sheet.paste(image, (375*col,211*row))
    sheet.save(target, quality=95)


def inspect(work):
    work = work.resolve()
    assert work.is_relative_to(HERE/'local') and work.drive.upper()=='D:'
    clock = load(work/'clock/clock.json')
    ep = clock['episode']
    folder = work/'output'/ep
    rec = load(folder/'receipt.json')
    assert rec['episode']==ep and rec['clock']==sha(work/'clock/clock.json')
    assert rec['frames']==clock['bodyFrames']+720 and rec['captionPairs']==len(clock['cues'])
    assert set(rec['hashes'])=={f'{ep}.{n}' for n in ('captioned.mp4','clean.mp4','ko.srt','en.srt')}
    for lang in ('ko', 'en'):
        entries = readcues(folder/f'{ep}.{lang}.srt')
        for (a,b,words),cue in zip(entries,clock['cues'],strict=True):
            assert (round(a*60),round(b*60)) == (cue['startFrame'],cue['endFrameExclusive'])
            assert words == ''.join(cue[lang].splitlines())
    dark = decode(folder/f'{ep}.clean.mp4', check_picture=True)
    movie = folder/f'{ep}.captioned.mp4'
    decode(movie)
    mix = work/'audio/mix.m4a'
    assert sha(mix)==load(work/'audio/mix.json')['sha256'] and audio_hash(movie)==audio_hash(mix)
    record = dict(rec,duration=rec['frames']/60,cues=rec['captionPairs'])
    result = check(record,folder,work/'audio/narration-balanced.wav')
    qa = work/'qa'
    qa.mkdir(exist_ok=True)
    contact_sheet(movie,clock,qa/'captioned.jpg')
    result.update(receipt=sha(folder/'receipt.json'),decodedBoth=True,
                  darkPictureSeconds=dark,stage='pending-editorial-review')
    save(qa/'delivery-audit.json',result)
    print(ep,result['frames'],result['cues'],'check by ear:',result['inspect'])
    if dark:
        print('Check for blank shots at', dark)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--work',type=Path,required=True)
    inspect(parser.parse_args().work)
