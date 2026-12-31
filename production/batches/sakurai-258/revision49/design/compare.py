"""Check actual encoded chapter starts, before/after transitions and untouched subtitle areas."""
import sys
import json

import numpy as np
from PIL import Image, ImageDraw

from build import ROOT, WORK, PLAN, timeline, CODES


SAMPLES = {
    'D03': (22713, 22714, 22778, 22833, 22834, 23122, 23164, 23242),
    'D04': (13704, 13705, 13856, 13930, 14007, 14019, 14099, 14100),
    'D09': (6083, 6084, 6120, 6259, 6503, 6504, 6722, 6875, 6942, 6943),
    'D15': (2069, 2070, 2248, 2472, 2484, 2485, 2609, 2610, 2759, 2760),
    'D18': (11512, 11513, 11517, 11580, 11581, 11642, 11643, 11826, 11848, 11849)
}


def compare(code):
    frames = SAMPLES[code]
    work, out = WORK / code, ROOT / code
    ep = "DS" + code[1:]
    metrics = []
    # Each row shows the original and revised frame at the same timestamp.
    page = Image.new("RGB", (1520, 238*((len(frames)+1)//2)), "#101614")
    draw = ImageDraw.Draw(page)
    with timeline.images(work/f'{ep}.clean.mp4') as clean, \
         timeline.images(work/f'{ep}.captioned.mp4') as old, \
         timeline.images(out/f'{code}.captioned.mp4') as new:
        for i, n in enumerate(frames):
            stamp = n/60
            before, after = old(stamp), new(stamp)
            fn = next((fn for start,end,fn in PLAN[code] if start <= n < end), None)
            expected = fn(n, clean) if fn else clean(stamp)
            reference = np.asarray(expected, dtype=np.int16)
            result = np.asarray(after, dtype=np.int16)
            original = np.asarray(before, dtype=np.int16)
            top = float(np.abs(reference[:875]-result[:875]).mean())
            # Match the white subtitle panel and its lettering, excluding the changed stage backdrop.
            panel = (original[898:,:,0] > 206) | (result[898:,:,0] > 206)
            yy, xx = np.nonzero(panel)
            subtitles = 0.0
            if len(xx):
                box = np.s_[898+yy.min():899+yy.max(), xx.min():xx.max()+1]
                subtitles = float(np.abs(original[box]-result[box]).mean())
            delta = float(np.abs(original[:875]-result[:875]).mean())
            assert top < 8.0 and subtitles < 3.0, (code, n, top, subtitles)
            if fn is None:
                assert delta < 8.0
            metrics.append({'frame': n, 'expectedError': round(top,3),
                            'subtitleError': round(subtitles,3), 'visualDelta': round(delta,3)})
            x, y = i%2*760, i//2*238
            draw.text((x+4, y+3), f'{code}   {stamp:.3f}s   {n}  |  Original   /   Revision',
                      font=timeline.dodge.font(14), fill='#fdd991')
            for j, img in enumerate((before, after)):
                page.paste(img.resize((376,212)), (x+380*j, y+23))
    page.save(work/'qa/compare.jpg', quality=95)
    (work/'qa/cuts.json').write_text(json.dumps(metrics, indent=2), encoding='utf8')
    print(code, len(metrics), 'cuts', max(r['expectedError'] for r in metrics),
          'subtitle error', max(r['subtitleError'] for r in metrics), flush=True)


if __name__ == "__main__":
    for key in sys.argv[1:] or CODES:
        compare(key)
