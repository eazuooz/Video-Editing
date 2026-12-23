"""Even out the level inside one narration take without touching its timing.

Each lesson scene is one Qwen take of two to four sentences. The takes were
matched to each other, but inside a take the voice starts loud and sinks, so
the next scene jumps back up (measured 2026-12-23: first sentence about 3 dB
above the last on average, up to 9.5 dB).

The correction is clip gain, the way a dialogue editor would do it: the take is
cut at its own pauses into phrases, every phrase gets one constant gain toward
the take's level, and the gain only moves inside the pauses. Syllable and word
dynamics inside a phrase are left as spoken. No sample is added or removed.

Some sentences run into the next one without a pause long enough to be found
(measured 2026-12-24 on the finished lessons: about one scene per lesson kept a
sentence 5 to 9 dB under its neighbour for that reason). The caller therefore
passes the aligned sentence starts, and a phrase that holds one is also cut
there, at the quietest point near it.

What is left inside a phrase is the speaker's own stress pattern: the approved
voice reference shows the same short-term range (0.8 s windows: 3.0 dB standard
deviation, takes 2.9 to 3.2 dB), so it is not flattened further.
"""
import numpy as np

FRAME = 0.02          # level frame, seconds
PAUSE = 0.14          # shortest silence that may separate two phrases
SHORT = 0.45          # phrases shorter than this join a neighbour
STRENGTH = 0.9        # share of the measured difference that is corrected
DOWN, UP = -8.0, 9.0  # gain limits in dB
RAMP = 0.12           # longest gain move, centred in the pause
SEARCH = 0.30         # how far from an aligned sentence start its quietest point may lie
PIECE = 0.80          # shortest piece a sentence cut may leave on either side


def _levels(x, sr):
    hop = int(sr * FRAME)
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop).astype(np.float64)
    return 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9), hop


def _active(db):
    return db > max(-50.0, np.percentile(db, 90) - 25)


def _cut(spans, db, cuts):
    """Cut a phrase where a new sentence starts inside it. Leaves a 60 ms gap for the gain move."""
    least = round(PIECE / FRAME)
    reach = round(SEARCH / FRAME)
    smooth = np.convolve(np.pad(db, 1, mode='edge'), np.ones(3) / 3, mode='valid')
    made = 0
    for second in sorted(cuts):
        f = round(second / FRAME)
        for i, (a, b) in enumerate(spans):
            # Only when the sentence start lies well inside the phrase. Near an
            # edge the pause that ends the phrase already is that boundary, and
            # a cut would split off the soft last syllables of a sentence.
            if a + least <= f <= b - least:
                lo, hi = max(a + least, f - reach), min(b - least, f + reach) + 1
                m = lo + int(np.argmin(smooth[lo:hi]))
                spans[i:i + 1] = [[a, m - 1], [m + 2, b]]
                made += 1
                break
    return made


def phrases(x, sr, cuts=()):
    """Phrase spans in level frames: [(first, last_exclusive), ...]."""
    db, hop = _levels(x, sr)
    on = _active(db)
    need = max(1, round(PAUSE / FRAME))
    spans, start, quiet = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet >= need:
                spans.append([start, i - quiet + 1])
                start, quiet = None, 0
    if start is not None:
        spans.append([start, len(on) - quiet])
    # A lone short burst (a particle, a breath) is levelled with its neighbour.
    short = round(SHORT / FRAME)
    merged = []
    for span in spans:
        if merged and (span[1] - span[0] < short or merged[-1][1] - merged[-1][0] < short):
            merged[-1][1] = span[1]
        else:
            merged.append(span)
    made = _cut(merged, db, cuts)
    return [tuple(s) for s in merged], db, on, hop, made


def _loudness(db, on, a, b):
    seg = db[a:b][on[a:b]]
    # The upper part of the active frames follows the vowels, not the consonants.
    return float(np.percentile(seg, 70)) if len(seg) else None


def level(x, sr, cuts=()):
    """Return (levelled copy, report). Length and sample positions are unchanged.

    cuts: seconds into the take at which a new sentence starts (from the cue alignment).
    """
    spans, db, on, hop, made = phrases(x, sr, cuts)
    if len(spans) < 2:
        return x.copy(), dict(phrases=len(spans), gainsDb=[0.0] * len(spans), spreadBeforeDb=0.0, spreadAfterDb=0.0)
    loud = [_loudness(db, on, a, b) for a, b in spans]
    weights = [int(on[a:b].sum()) for a, b in spans]
    target = float(np.average(loud, weights=weights))
    gains = [float(np.clip(STRENGTH * (target - v), DOWN, UP)) for v in loud]
    curve = np.empty(len(x), dtype=np.float64)
    curve[:] = gains[-1]
    edge = 0
    for i, (a, b) in enumerate(spans):
        if i + 1 < len(spans):
            gap_a, gap_b = b * hop, spans[i + 1][0] * hop
            mid = (gap_a + gap_b) // 2
            half = min(int(RAMP * sr / 2), max(1, (gap_b - gap_a) // 2))
            lo, hi = mid - half, mid + half
            curve[edge:lo] = gains[i]
            curve[lo:hi] = np.linspace(gains[i], gains[i + 1], hi - lo)
            edge = hi
    out = (x.astype(np.float64) * 10 ** (curve / 20)).astype(x.dtype)
    after_db, _ = _levels(out, sr)
    after = [_loudness(after_db, on, a, b) for a, b in spans]
    return out, dict(phrases=len(spans), cutAtSentenceStarts=made, targetDb=round(target, 2),
                     phraseSeconds=[[round(a * FRAME, 2), round(b * FRAME, 2)] for a, b in spans],
                     beforeDb=[round(v, 2) for v in loud], gainsDb=[round(g, 2) for g in gains],
                     afterDb=[round(v, 2) for v in after],
                     spreadBeforeDb=round(max(loud) - min(loud), 2), spreadAfterDb=round(max(after) - min(after), 2))
