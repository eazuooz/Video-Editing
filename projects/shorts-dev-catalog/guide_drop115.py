"""In-memory 115 previews. Callers verify the native PNG and trace hashes first.

Use original capture poses for D1..11. Their cue numbers overlap the new
D12 clock, so the view and trace format must agree before drawing.
"""
from PIL import Image, ImageDraw

import drop115 as drop
import guide115_v2 as original
from guide115 import DARK, GOLD, MINT, PAPER, text


def panel(rgb, row, trace, lang='ko', *, frame=None):
    """Return a fresh v2 tile for a native RGB image, pose and matching trace.

    D12 takes one trace object with three boards. Original scenes take two
    camera records. Pass frame to bind the records to the native frame index.
    """
    if rgb.mode != 'RGB' or rgb.size != (1080, 1080) or lang not in ('ko', 'en'):
        raise ValueError('Expected a 1080-square RGB image and ko or en')
    if frame is not None and (type(frame) is not int or frame < 0):
        raise ValueError('Invalid frame index')
    if row['view'] != 12:
        if not isinstance(trace, (tuple, list)) or len(trace) != 2:
            raise ValueError('Expected the original camera pair')
        if frame is not None and trace[0]['frame'] != frame:
            raise ValueError('Wrong original frame')
        return original.panel(rgb, row, trace, lang)

    if not isinstance(trace, dict) or type(trace.get('frame')) is not int or trace['frame'] < 0:
        raise ValueError('Expected one D12 sample')
    drop.match(row, trace['frame'] if frame is None else frame, trace)
    header, sand, water = drop.captions(row, lang)
    # The drawer, rings and floor marks are already inside the native views.
    # Keep the text in the two gutters so none of those marks are covered.
    tile = Image.new('RGB', (984, 984), DARK)
    for y in (0, 540):
        part = rgb.crop((0, y, 1080, y + 540))
        tile.paste(part.resize((864, 432), Image.Resampling.LANCZOS), (60, 60 if y == 0 else 552))
    pen = ImageDraw.Draw(tile)
    text(pen, 492, 29, header, 39, GOLD, 860)
    close_water = trace['boards'][0]['water']
    text(pen, 282, 522, sand, 38, PAPER if close_water else MINT, 395)
    text(pen, 702, 522, water, 38, MINT if close_water else PAPER, 395)
    return tile


def phone(tile):
    """Preview at 375px body width with the original 48px margins on each side."""
    if tile.mode != 'RGB' or tile.size != (984, 984):
        raise ValueError('Expected a 984-square v2 RGB panel')
    body = Image.new('RGB', (1080, 1080), DARK)
    body.paste(tile, (48, 48))
    return body.resize((375, 375), Image.Resampling.LANCZOS)
