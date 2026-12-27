"""UE5 6.1 narration-only assembly and 60 fps bilingual cue plan.

Run with the project's Invoke-ProductionJob.ps1 and qwen3-tts Python.
Partial builds (e.g. timeline61.py 14) write only to lesson61/test.
No generation, time-stretching, trimming of takes or changes to the scripts.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

from voice import BASE, HERE, plan, speech
from take_leveling import level

FPS, RATE, MASTER = 60, 24000, 48000
SPF = RATE // FPS


def use(rate):
    """Sample rate of the takes: 24000 for Qwen, 48000 for the channel voice."""
    global RATE, SPF
    RATE, SPF = rate, rate // FPS


DEST = BASE / "work" / "lesson61"
FIRST_LEAD = 6  # opening.py's t = max(0, j / 60 - .10)
WATCH_TAILS = (6, 11, 15)


def _db(samples):
    return 20 * np.log10(np.maximum(1e-7, samples))


def _measure(x, width, step):
    """Short-time RMS in dBFS. Cumulative power avoids large strided matrices."""
    power = np.cumsum(np.r_[0.0, np.square(x, dtype=np.float64)])
    return _db(np.sqrt((power[width::step] - power[:-width:step]) / width))


def _median(x, sr):
    levels = _measure(x, sr // 20, sr // 20)
    active = levels[levels > max(-50.0, np.percentile(levels, 90) - 25)]
    if not len(active):
        raise ValueError("Empty speech in a narration take")
    return float(np.median(active))


def _letters(text):
    return re.sub(r"[^가-힣A-Za-z0-9]", "", text)


def _align(x, cues):
    """Infer clause locations with a syllable clock, then prefer local RMS valleys.

    This is an estimate, not ASR. Search all cue boundaries jointly so that
    neighboring clauses cannot both select the same pause.
    """
    n = len(x) // SPF
    spectral = _measure(x[:n * SPF], SPF, SPF)
    # Discount pauses, retain quiet syllables and unvoiced consonants.
    threshold = np.percentile(spectral, 80) - 23
    activity = .16 + .84 * np.clip((spectral - threshold + 6) / 12, 0, 1)
    clock = np.r_[0.0, np.cumsum(activity)]
    syllables = np.array([len(_letters(speech(ko))) for ko, _ in cues], dtype=float)
    expected = np.cumsum(np.r_[0.0, syllables / syllables.sum() * clock[-1]])
    nominal = np.interp(expected, clock, np.arange(n + 1))
    start = np.array([0])
    costs = np.zeros(1)
    trace = []
    for i in range(1, len(cues) + 1):
        if i == len(cues):
            grid = np.array([n])
            pause = 0
        else:
            middle = round(nominal[i])
            grid = np.arange(max(9, middle - 42), min(n - 8, middle + 43))
            # Prefer just before the next onset, rather than the first quiet
            # frame of a longer pause. Look farther back for sentence breaks.
            stop = cues[i-1][0].endswith((".", "?", "!"))
            before = 9 if stop else 4
            near = spectral[grid[:, None] + np.arange(-before, 2)]
            silence = np.mean(np.clip((threshold + 8 - near) / 13, 0, 1), axis=1)
            onset = np.max(activity[grid[:, None] + np.arange(1, 7)], axis=1)
            valley = np.min(near[:, -3:], axis=1)
            pause = ((3.5 if stop else 1.8) * (1 - silence)
                     + 1.4 * np.clip((valley - threshold) / 16, 0, 1)
                     + .45 * (1 - onset) + ((grid - nominal[i]) / 21)**2)
        target = expected[i] - expected[i-1]
        duration = clock[grid, None] - clock[start]
        transition = costs + ((duration - target) / max(7, .22 * target))**2
        transition[grid[:, None] - start < 45] = np.inf
        best = transition.argmin(axis=1)
        costs = transition[np.arange(len(grid)), best] + pause
        trace.append((start, best))
        start = grid
    if not np.isfinite(costs[0]):
        raise ValueError("Narration too short for cue count")
    positions, index = [], 0
    for origins, best in reversed(trace):
        index = best[index]
        positions.append(int(origins[index]))
    return positions[::-1], nominal[:-1]


def _assemble(items, script):
    from opening import cuts

    rows, reports, chunks = [], [], []
    start = 0
    for number, (spoken, path) in enumerate(items, 1):
        pairs = script[str(number)]
        if not pairs or any(len(pair) != 2 or not all(pair) for pair in pairs):
            raise ValueError(f"Missing cues for {number}")
        if _letters(spoken) != _letters(speech(" ".join(pair[0] for pair in pairs))):
            raise ValueError(f"Narration text and captions disagree in {number}")
        x, sr = sf.read(path, dtype="float32")
        if sr != RATE or x.ndim != 1 or not np.isfinite(x).all() or len(x) < RATE:
            raise ValueError(f"Expected valid 24k mono take at {path}")
        take = x
        # Phrase levelling changes gain only. Cue estimates below still read
        # the take as recorded, so the 6.1 timeline stays as it was.
        first = FIRST_LEAD if number == 1 else 0
        # Gap after the *complete* take, quantized up to a video frame.
        frames = first + (len(x) + SPF - 1) // SPF + (27 if number == 30 else 15)
        if number == 1:
            frames = max(6 * FPS, frames)
        if number <= len(cuts):
            fixed = cuts[number - 1]
            if [entry[1] for entry in fixed] != [pair[0] for pair in pairs]:
                raise ValueError(f"opening.cuts does not match script in {number}")
            starts = [0] + [first + round(t * FPS) for t, *_ in fixed[1:]]
            nominal = None
        else:
            starts, nominal = _align(take, pairs)
        if starts[0] or len(starts) != len(pairs) or any(
                b <= a for a, b in zip(starts, starts[1:] + [frames])):
            raise ValueError(f"Invalid cue positions in {number}")
        # Sentences that run on without a pause are also cut at their aligned start.
        x, evened = level(take, RATE, [(starts[i] - first) / FPS for i in range(1, len(pairs))
                                       if pairs[i - 1][0].rstrip()[-1:] in '.?!'])
        source_median = _median(x, RATE)
        gain = float(np.clip(-22 - source_median, -12, 12))
        tail = _measure(x[-720:], 240, 240)
        rows.append(dict(scene=number, start=start, frames=frames,
                         cues=[[f, *pair] for f, pair in zip(starts, pairs)]))
        # Only soften the point of contact. Leave the ending syllable intact.
        x *= 10 ** (gain / 20)
        x[:48] *= np.linspace(0, 1, 48)
        x[-48:] *= np.linspace(1, 0, 48)
        end = (start + first) * SPF + len(x)
        chunks.append(np.pad(x, (first * SPF, (start + frames) * SPF - end)))
        reports.append(dict(
            scene=number, file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            startSample24k=(start + first) * SPF, endSample24kExclusive=end,
            sourceSamples=len(x), activeMedianDb=round(source_median, 2), gainDb=round(gain, 2),
            sourceActiveMedianDb=round(_median(take, RATE), 2), phraseLevelling=evened,
            adjustedMedianDb=round(_median(x, RATE), 2),
            lastThree10msDb=[round(float(v), 2) for v in tail],
            cueMode="opening.cuts" if nominal is None else "speech-weighted valley estimate",
            nominalFrames=None if nominal is None else [round(v) for v in nominal]))
        start += frames
    combined = np.concatenate(chunks)
    if len(combined) != start * SPF:
        raise ValueError("PCM frame drift")
    return rows, reports, combined


def _stamp(frame):
    millis = (frame * 1000 + FPS // 2) // FPS
    minutes, ms = divmod(millis, 60000)
    return f"{minutes // 60:02d}:{minutes % 60:02d}:{ms // 1000:02d},{ms % 1000:03d}"


def _srt(rows, language):
    blocks = []
    for row in rows:
        cues = row["cues"]
        for i, cue in enumerate(cues):
            end = cues[i + 1][0] if i + 1 < len(cues) else row["frames"]
            a, b = (_stamp(row["start"] + f) for f in (cue[0], end))
            blocks.append(f"{len(blocks)+1}\n{a} --> {b}\n{cue[language]}")
    return "\n\n".join(blocks) + "\n"


def _ff(*args):
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-threads", "2", *args]
    result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr[-1800:])
    return result.stderr


def _meter(path):
    log = _ff("-i", path, "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-")
    summary = log.rsplit("Summary:", 1)[-1]
    level = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    if not level or not peak:
        raise RuntimeError(f"EBU R128 meter failure: {summary[-400:]}")
    return dict(lufs=float(level[1]), truePeakDbtp=float(peak[1]))


def _master(path, target, samples):
    # Measure first, then apply constant global gain. Limit only fast peaks
    # at 4x, compensate lookahead, then verify the actual stereo PCM output.
    raw = _meter(path)
    gain = -16 - raw["lufs"] - 3.01  # duplicate the mono narration to L/R
    limit_db = -1.9
    for _ in range(4):
        audio = (f"aresample=192000,volume={gain:.4f}dB,"
                 f"alimiter=limit={10**(limit_db/20):.7f}:attack=5:release=75:level=0:latency=1,"
                 f"aresample={MASTER},apad=whole_len={samples},atrim=end_sample={samples},"
                 "pan=stereo|c0=c0|c1=c0")
        _ff("-y", "-i", path, "-af", audio, "-c:a", "pcm_s24le", target)
        out = _meter(target)
        if abs(out["lufs"] + 16) <= .11 and out["truePeakDbtp"] <= -1.5:
            break
        gain += -16 - out["lufs"]
        if out["truePeakDbtp"] > -1.5:
            limit_db -= .4
    else:
        raise RuntimeError(f"Master out of tolerance: {out}")
    info = sf.info(target)
    if (info.frames, info.samplerate, info.channels) != (samples, MASTER, 2):
        raise RuntimeError("Master size, rate or channel mismatch")
    return dict(mono24k=raw, stereo48k=out, gainDb=round(gain, 3),
                oversampledLimitDb=limit_db, samplesPerChannel=samples)


def _best_of_three():
    log = BASE / "work" / "qwen6.1.log"
    if not log.is_file():
        return {}
    pattern = r"(?m)^Rendered (\d+-[\da-f]+) \([\d.]+s, (best of 3[^:\n]*)\):"
    return dict(re.findall(pattern, log.read_text(encoding="utf-8", errors="replace")))


def _review(path, reports, flagged):
    flags = []
    with sf.SoundFile(path) as stream:
        previous = None
        for entry in reports:
            i = entry["scene"]
            start, end = entry["startSample24k"] / RATE, entry["endSample24kExclusive"] / RATE
            stream.seek(entry["startSample24k"] * (MASTER // RATE))
            x = stream.read(entry["sourceSamples"] * (MASTER // RATE), dtype="float32")[:, 0]
            median = _median(x, MASTER)
            entry["mixActiveMedianDb"] = round(median, 2)
            note = flagged.get(Path(entry["file"]).stem)
            hot_end = max(entry["lastThree10msDb"][-2:]) > -43
            if i in WATCH_TAILS or note or hot_end:
                flags.append(dict(scene=i, kind="check-last-syllable", fromSec=round(end-1.2, 3),
                                  toSec=round(end+.2, 3), priorWatch=i in WATCH_TAILS,
                                  generationLog=note, hotEnd=hot_end))
            if previous is not None and abs(median-previous) >= 3:
                flags.append(dict(scene=i, kind="join", fromSec=round(start-1, 3),
                                  toSec=round(start+1, 3), deltaDb=round(median-previous, 2)))
            previous = median
            levels = _measure(x, MASTER*4//10, MASTER//10)
            reference = np.median(levels[levels > max(-50, median - 22)])
            low = levels < reference - 6
            edges = np.flatnonzero(np.diff(np.r_[False, low, False])).reshape(-1, 2)
            for lo, hi in edges:
                if hi - lo >= 5:
                    flags.append(dict(scene=i, kind="low-level-or-pause",
                                      fromSec=round(start+lo/10, 3),
                                      toSec=round(start+hi/10+.3, 3),
                                      deltaDb=round(float(np.median(levels[lo:hi])-reference), 2)))
    return flags


def build(limit=30) -> list[dict]:
    if not isinstance(limit, int) or not 1 <= limit <= 30:
        raise ValueError("limit must be in 1..30")
    folder = DEST if limit == 30 else DEST / "test"
    folder.mkdir(parents=True, exist_ok=True)
    script = json.loads((HERE / "episodes" / "6.1-cues.json").read_text(encoding="utf-8"))
    items = plan("6.1")[:limit]
    if len(items) != limit:
        raise ValueError("Incomplete script")
    rows, reports, raw = _assemble(items, script)
    with TemporaryDirectory(dir=folder, prefix="building-") as tmp:
        temp = Path(tmp)
        mono, mix = temp / "narration24.wav", temp / "mix.wav"
        sf.write(mono, raw, RATE, subtype="FLOAT")
        audio = _master(mono, mix, len(raw)*2)
        flagged = _best_of_three()
        flags = _review(mix, reports, flagged)
        audit = dict(episode="6.1", sceneCount=limit, frames=len(raw)//SPF,
                     cueCount=sum(len(row["cues"]) for row in rows),
                     fps=FPS, sourceRate=RATE, mixRate=MASTER,
                     measurements=audio, sceneLevels=reports, reviewRanges=flags,
                     priorTailCheckScenes=list(WATCH_TAILS), bestOfThreeLog=flagged,
                     checks="50ms active medians, 400ms RMS every 100ms, 3dB joins, 6dB dips",
                     status="technical checks only, estimated cue alignment, ASR and listening pending")
        for name, data in (("timeline", rows), ("audio-qa", audit)):
            (temp / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)
                                               + "\n", encoding="utf-8")
        for lang, field in (("ko", 1), ("en", 2)):
            (temp / f"{lang}.srt").write_text(_srt(rows, field), encoding="utf-8")
        for name in ("narration24.wav", "mix.wav", "ko.srt", "en.srt", "audio-qa.json", "timeline.json"):
            (temp / name).replace(folder / name)
    return rows


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    data = build(count)
    print(f"{len(data)} scenes, {sum(x['frames'] for x in data)} frames")
