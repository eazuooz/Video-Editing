"""Show equal external loading and the restoring stiffness ratio for D25–27."""
from PIL import ImageDraw

import guide100 as guide
import teach100
from score100 import pose
from springs100 import assists

# Local 984 px canvas coordinates, repeated 492 px lower for camera two.
# In the original take the longest arrow reaches y=322. The van stays left
# of x=610, and the roof reference line is above the inset at y=124.
BOX = (638, 144, 878, 348)
PITCH = 492
CUES = (45, 46, 47, 48)


def coefficient(i, tick):
    """Ratio of restoring coefficients at the same external roll moment."""
    row = pose(i, tick)
    if i not in CUES or row['view'] not in (25, 26, 27):
        raise ValueError('Expected one of the paired tilt views')
    model = assists(row['u'])
    # At the unloaded first pose both coefficients are still at baseline.
    if model['bank_deg'] == 0:
        return 1.
    return model['bank_deg'] / model['assisted_bank_deg']


def labels(i, tick):
    ratio = coefficient(i, tick)
    return ('×1', '×' + guide.measure(ratio, '', 2))


def mark(canvas, i, tick):
    """Replace the old arrows on an already labelled, private panel."""
    if canvas.size != (984, 984):
        raise ValueError(canvas.size)
    draw = ImageDraw.Draw(canvas)
    left, top, right, bottom = BOX
    x = (left + right)//2
    for k, value in enumerate(labels(i, tick)):
        y = k * PITCH
        color = guide.mint if k else guide.blue
        draw.rounded_rectangle((left, top+y, right, bottom+y), radius=19,
                               fill='#0c192b', outline='#395372', width=3)
        guide.put(draw, (x, 179+y), '같은 외력', guide.text, 36, 210)
        draw.line((left+24, 211+y, right-24, 211+y), fill='#395372', width=3)
        guide.put(draw, (x, 245+y), '복원 계수', guide.text, 35, 210)
        guide.put(draw, (x, 301+y), value, color, 49, 210)
    return canvas


def panel(rgb, i, tick):
    canvas = teach100.panel(rgb, i, tick)
    return mark(canvas, i, tick) if i in CUES else canvas
