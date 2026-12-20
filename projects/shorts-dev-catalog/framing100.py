"""Second framing pass for 100. The caller owns the production guard and output directory.

The source of truth for PTS and raw pixel hashes remains the immutable rush.
Only build() requests video decode. The two images in each 60 Hz pair share
one PNG, indexed by absolute master frame in both the filenames and return map.
"""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import rush100 as rush
import vanfocus100 as focus
from series import read, sha


RECEIPT = rush.BASE/'rush100-c770ba2407a006b3.json'
RECEIPT_SHA = '01f2f1e6b57f8872d1c565e324ff5b1d2e70f482fa6e133d06c4a753dd0fa867'
# First master frame and narration line. Both windows have 102 original PTS.
WINDOWS = {'G2': (1018, 9), 'G3': (2918, 23)}
# Measured against G2-wide/G3-wide and the first-pass plates. Source frame
# index and centre in 1920x1080. Keep a constant 41:22 aperture in each shot.
TRACKS = {
    # Leave the ground under the rear axle visible through landing and rebound.
    # The truck starts at the right edge, so the first key uses all available
    # source width on that side. Widen the view to include both mudguards.
    'G2': ((0, 1387, 645), (12, 1387, 634), (29, 1304, 646), (38, 1275, 654),
           (52, 1224, 681), (63, 1191, 717), (72, 1175, 741), (81, 1159, 733),
           (101, 1127, 705)),
    # Keep the tyre and dirt boundary below the bonnet as the car approaches.
    # The camera meets the lower source boundary at y=926+154.
    'G3': ((0, 1044, 658), (27, 998, 679), (46, 958, 749), (55, 948, 781),
           (63, 947, 804), (72, 965, 844), (80, 1001, 882), (89, 1046, 914),
           (97, 1095, 926), (101, 1120, 926)),
}


def box_for(shot: str, j: int) -> tuple[int, int, int, int]:
    """Return the same-frame source rectangle as left/top/right/bottom, end exclusive."""
    if type(j) is not int or not 0 <= j < 102:
        raise ValueError('Invalid original frame index')
    if shot not in TRACKS:
        return focus.box_for(100, shot, j)
    keys = TRACKS[shot]
    for (first, x0, y0), (last, x1, y1) in zip(keys, keys[1:]):
        if first <= j <= last:
            u = (j-first)/(last-first)
            x = round(x0+(x1-x0)*u)
            y = round(y0+(y1-y0)*u)
            unit = 13 if shot == 'G2' else 7
            w, h = 41*unit, 22*unit
            if not w <= x <= 1920-w or not h <= y <= 1080-h:
                raise ValueError((shot, j, 'framing outside source'))
            return x-w, y-h, x+w, y+h
    raise ValueError((shot, j, 'missing control point'))


def corners(box):
    l, t, r, b = box
    return [(108+round(.4*x), 58+round(.4*y), dx, dy)
            for x, dx in ((l, 1), (r, -1)) for y, dy in ((t, 1), (b, -1))]


class Exposure(NamedTuple):
    shot: str
    index: int
    frame: int
    pts: int


def exposures(game, limits):
    """Cross-check both original rush rows for every replacement, before writing."""
    decision = game['decision']
    if (decision['sourceSha'] != limits['source'] or decision['originalAudio'] is not False
            or decision['scale'] != '1/1000' or decision['outputRate'] != '60/1'
            or decision['speed'] != 1 or decision['wide'] != [0, 0, 1920, 1080]):
        raise ValueError('Unrecognised game source, timing or viewport')
    frames = [r for r in game['frames'] if r['shot'] in WINDOWS]
    if len(frames) != 408:
        raise ValueError('Expected two complete game windows')
    output = []
    for shot, (start, cue) in WINDOWS.items():
        stamps = limits['shots'][shot]['pts']
        if len(stamps) != 102 or any(b-a not in (33, 34) for a, b in zip(stamps, stamps[1:])):
            raise ValueError((shot, 'unexpected cadence'))
        for j, pts in enumerate(stamps):
            n = start+2*j
            offset = 2*len(output)
            pair = frames[offset:offset+2]
            if pair[0]['sha256'] != pair[1]['sha256']:
                raise ValueError((shot, j, 'inconsistent held frame'))
            for i, row in enumerate(pair):
                if (row['frame'], row['id'], row['shot'], row['sourceIndex'], row['sourcePts'],
                    row['detailBox']) != (n+i, cue, shot, j, pts, list(focus.box_for(100, shot, j))):
                    raise ValueError((shot, j, 'original rush has changed'))
            output.append(Exposure(shot, j, n, pts))
    if len({r.pts for r in output}) != 204:
        raise ValueError('Overlapping inserts')
    return tuple(output)


def _inputs(game):
    if not __debug__:
        raise RuntimeError('The original rush requires Python assertions')
    # prepare() only reads and validates. It hashes the original movie and
    # the pinned frame log, and checks the plan, 60 Hz clock and voice gate.
    _, receipt, meta, _, limits, video, clock = rush.prepare()
    if (receipt != RECEIPT or sha(receipt) != RECEIPT_SHA or game != read(receipt)
            or any(game[k] != value for k, value in meta.items())):
        raise ValueError('Use the original unaltered 100 rush receipt')
    return exposures(game, limits), limits, video, clock


def _pictures(video, clock, limits, rows):
    import av

    with av.open(str(video)) as movie:
        stream, = movie.streams
        if (stream.type != 'video' or (stream.width, stream.height) != (1920, 1080)
                or stream.time_base != Fraction(1, 1000) or stream.base_rate != 30
                or clock != dict(scale=1000, start=stream.start_time, duration=stream.duration,
                                 rate=str(stream.average_rate), base=30)):
            raise ValueError('Changed source format')
        stream.thread_count = 2
        for shot in WINDOWS:
            ref = limits['shots'][shot]
            seq = [e for e in rows if e.shot == shot]
            x, y, w, h = ref['viewport']
            movie.seek(seq[0].pts, stream=stream, backward=True)
            j = 0
            for frame in movie.decode(stream):
                if frame.pts is None or frame.time_base != stream.time_base:
                    raise ValueError((shot, j, 'missing source clock'))
                if frame.pts < seq[0].pts and j == 0:
                    continue  # Seek preroll from the preceding keyframe.
                if frame.pts != seq[j].pts:
                    raise ValueError((shot, j, 'unexpected PTS', frame.pts))
                image = frame.to_image()
                if (image.size != (1920, 1080) or image.mode != 'RGB'
                        or sha256(image.tobytes()).hexdigest() != ref['fullFrameHashes'][j]
                        or sha256(image.crop((x, y, x+w, y+h)).tobytes()).hexdigest() != ref['pixels'][j]):
                    raise ValueError((shot, j, 'source pixel mismatch'))
                yield seq[j], image
                j += 1
                if j == len(seq):
                    break
            if j != len(seq):
                raise ValueError((shot, j, 'short decode'))


def _panel(image, row):
    from PIL import Image, ImageDraw

    box = box_for(row.shot, row.index)
    tile = focus.plate(100, row.shot).copy()
    tile.paste(image.resize((768, 432), Image.Resampling.LANCZOS), (108, 58))
    pen = ImageDraw.Draw(tile)
    for x, y, dx, dy in corners(box):
        line = [(x+dx*28, y), (x, y), (x, y+dy*23)]
        pen.line(line, '#172a44', 8)
        pen.line(line, '#ffe589', 5)
    tile.paste(image.crop(box).resize((820, 440), Image.Resampling.LANCZOS), (82, 544))
    return tile


def build(out: Path, game: dict) -> dict[int, str]:
    """Called inside the editor's reservation. Leave any prior attempt intact."""
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise FileExistsError(out)
    rows, limits, video, clock = _inputs(game)
    out.mkdir(exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError(out)
    hashes = {}
    for expected, (row, image) in zip(rows, _pictures(video, clock, limits, rows), strict=True):
        if row != expected:
            raise ValueError('Out-of-sequence decode')
        n = row.frame
        first, held = out/f'{n:05}.png', out/f'{n+1:05}.png'
        tile = _panel(image, row)
        if tile.size != (984, 984) or tile.mode != 'RGB':
            raise ValueError('Unexpected game plate')
        with first.open('xb') as stream:
            tile.save(stream, format='PNG', compress_level=3)
        held.hardlink_to(first)
        if not held.samefile(first):
            raise ValueError((row, 'missing paired exposure'))
        hashes[n] = hashes[n+1] = sha(first)
    if len(hashes) != 408 or len(set(hashes.values())) != 204:
        raise ValueError('Missing or repeated gameplay image')
    return hashes
