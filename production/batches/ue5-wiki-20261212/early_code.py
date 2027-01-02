"""Which version of early.py a picture part depends on.

2027-01-02: early.settled() stopped overlays from fading in again at every step, and hidden letters of a capture
from shining through while the picture changes. Scenes without such overlays are drawn exactly as before
(compared frame by frame), so their finished parts keep the fingerprint of the version before.
Any later change of early.py draws every scene again.
"""
from course_scope import HERE, sha
import early

BEFORE = '4036a746679eae20c0ef335c251a8401747d878f0d54231d6afd802f9f351a6f'
SETTLED = 'a735540b37c1a0dff077ccaf425b60d13651b76d1870ee673829933e88a5e55e'
# late_mix.Renumbered as it was when the kept scenes were drawn; put a new value here when that class changes.
RENUMBERED = 'ffb897c8a4ac06b37e1b68e77887f09eb9c4349131c304bfa47a1d4f9b8a0ca0'


def code(key, n):
    now = sha(HERE / 'early.py')
    return BEFORE if now == SETTLED and not early.touched(key, n) else now
