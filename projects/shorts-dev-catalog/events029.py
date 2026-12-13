"""Check continuity of the five candidate hair views in source order within each shot."""
import time
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

from series import D, Q, read, reserve, sha, store


def scan(vid, item, tag, directory):
    stream = vid.streams.video[0]
    x, y, width = item['square']
    pts = item['pts']
    assert y==0 and width==1080 and item['adjacentEqual']==0
    sheet = Image.new('RGB', (7*156, 172*((len(pts)+83)//84)))
    vid.seek(pts[0], stream=stream)
    frames = (frame for frame in vid.decode(stream) if frame.pts >= pts[0])
    previous = None
    values = []
    for i, stamp in enumerate(pts):
        frame = next(frames)
        assert frame.pts==stamp and frame.time_base==Fraction(1, 1000)
        if not i:
            start = time.perf_counter()
        wait = start + i/60 - time.perf_counter()
        if wait>0:
            time.sleep(wait)
        plane = frame.planes[0]
        luma = np.frombuffer(plane, np.uint8).reshape(-1, plane.line_size)[:1080, x:x+1080].astype(np.float32)
        change = float(abs(luma-previous).mean()) if i else None
        values.append([stamp, round(frame.time, 5), round(float(luma.mean()), 3), round(change, 7) if i else None])
        previous = luma
        if i%12==0:
            j = i//12
            offset = (j%7*156, j//7*172)
            im = frame.to_image().crop((x, 0, x+1080, 1080))
            sheet.paste(im.resize((155,155), Image.Resampling.LANCZOS), offset)
            ImageDraw.Draw(sheet).text((offset[0],offset[1]+155),f'{frame.time:.3f}')
    elapsed = time.perf_counter()-start
    assert len(values)==len(pts) and item["adjacentEqual"]==0
    print("Unchanged luma only:",[r[0] for r in values[1:] if not r[3]])
    preview = directory/f'hair-{tag}-v1.jpg'
    sheet.save(preview, quality=95)
    print(tag, len(values), round(elapsed, 3), max(values[1:], key=lambda row:row[3]))
    return dict(shot=tag, window=item['shot'], preview=sha(preview), elapsed=elapsed, frames=values)


def check():
    b = Q/'029'
    f = b/'windows-7356284331460902.json'
    assert sha(f)=='fc9637dfc09b8a3bb4e93ebcb23ce2bb35adfec9632eec5ed0fc3282e98d5836'
    windows = read(f)
    src = D/'game/r0vN-OXFdhs/game.mp4'
    assert sha(src)==windows['header']['video']
    out = b/'hair-events-v1.json'
    if out.exists():
        prior = read(out)
        assert sha(f)==prior['cuts'] and sha(Path(__file__))==prior['source']
        assert all(sha(b/f"hair-{s['shot']}-v1.jpg")==s['preview'] for s in prior['samples'])
        return
    shots = {item['shot']:item for item in windows['items']}
    with reserve('029-hair'):
        assert not out.exists()
        with av.open(str(src)) as vid:
            stream = vid.streams.video[0]
            stream.thread_count = 2
            assert not vid.streams.audio and str(stream.average_rate)=='20021500/333631'
            samples = [scan(vid, shots[tag], tag, b) for tag in shots]
        store(out, dict(cuts=sha(f), source=sha(Path(__file__)), samples=samples, humanPlayback=False,
                        method='Native 60 fps decode of independent silent shots. Each row records PTS, seconds, mean cropped luma and mean absolute luma change. Contact sheets sample every twelfth frame.'))
        print(sha(out))


if __name__=='__main__':
    check()
