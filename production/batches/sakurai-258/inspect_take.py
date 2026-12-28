"""Audit a rendered take before recording editorial decisions or sharing it on localhost."""
import argparse
from pathlib import Path
import re
import subprocess

import av
from PIL import Image, ImageDraw

from inventory import HERE, LOCAL, DRIVES, load, save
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
    """Keep the three scene landmarks and sample every spoken cue at mobile size."""
    width, height, gap = 375, 211, 22
    cues = clock['cues']
    assert cues and all(a['endFrameExclusive'] <= b['startFrame'] for a, b in zip(cues, cues[1:]))
    by_scene = {}
    for index, cue in enumerate(cues):
        by_scene.setdefault(cue['scene'], []).append(index)
    summary = Image.new('RGB', (3*width, height*len(clock['scenes'])))
    tiles = {}
    for row, scene in enumerate(clock['scenes']):
        group = by_scene[scene['id']]
        for col, index in enumerate((group[0], group[len(group)//2], group[-1])):
            tiles.setdefault(index, []).append((col*width, row*height))

    pages = []
    with av.open(str(movie)) as reader:
        stream = reader.streams.video[0]
        stream.thread_count = 2
        assert stream.average_rate == 60
        for index, cue in enumerate(cues):
            slot = index % 15
            if not slot:
                count = min(len(cues)-index, 15)
                page = Image.new('RGB', (3*width, (height+gap)*((count+2)//3)), '#17231e')
                labels = ImageDraw.Draw(page)
            i = (cue['startFrame'] + cue['endFrameExclusive']) // 2
            assert cue['startFrame'] <= i < cue['endFrameExclusive']
            reader.seek(int(i/60/stream.time_base), stream=stream)
            frame = next(x for x in reader.decode(stream) if round(x.time*60) >= i)
            assert round(frame.time*60) == i
            image = frame.to_image().resize((width,height), Image.Resampling.LANCZOS)
            for position in tiles.get(index, ()):
                summary.paste(image, position)
            x, y = (slot % 3)*width, (slot // 3)*(height+gap)
            page.paste(image, (x,y))
            tag = f"{index+1:03d}    Scene {cue['scene']}    {i//3600:02d}:{i%3600/60:05.2f}    f{i}"
            labels.text((x+8, y+height+4), tag, fill='#d4f8ed')
            if slot == count-1:
                name = f'cues-{len(pages)+1:02d}.jpg'
                page.save(target.with_name(name), quality=95)
                pages.append(dict(file=name, first=index+2-count, last=index+1))
    summary.save(target, quality=95)
    return pages


def inspect(work):
    work = work.resolve()
    assert work.is_relative_to(LOCAL) and work.drive.upper() in DRIVES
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
    voice = work/('clock/narration.wav' if clock.get('channelVoice') else 'audio/narration-balanced.wav')
    if clock.get('channelVoice'):
        assert sha(voice) == clock['narrationSha256']
    result = check(record, folder, voice)
    audio = load(work/'audio/mix.json')
    if 'dubbingBed' in audio:
        bed = audio['dubbingBed']
        assert sha(work/'audio'/bed['name']) == bed['sha256']
        assert bed['samples'] == rec['frames'] * 800
        result['dubbingBed'] = bed
    qa = work/'qa'
    qa.mkdir(exist_ok=True)
    pages = contact_sheet(movie,clock,qa/'captioned.jpg')
    result.update(cuePages=pages,receipt=sha(folder/'receipt.json'),decodedBoth=True,
                  darkPictureSeconds=dark,stage='pending-editorial-review')
    save(qa/'delivery-audit.json',result)
    print(ep,result['frames'],result['cues'],'check by ear:',result['inspect'])
    if dark:
        print('Check for blank shots at', dark)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--work',type=Path,required=True)
    inspect(parser.parse_args().work)
