"""Bilingual timing after the full read-back. --check never writes.
Examples: cue_clock.py --code A02 --check
          cue_clock.py --code A03 --work local/sakurai-we03/<digest>

SRT and frame bounds include the two-second brand. narration.wav does not:
mix_prepared_audio supplies that delay. The final membership page follows bodyFrames.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

BATCH = Path(__file__).resolve().parent
ROOT = BATCH.parents[2]
DS = BATCH.parent / "design-specifics-18-20261111/teaching-v2"
GRID = ROOT / "projects/animation-breaking-down-attack-animations/production/grid-v1"
sys.path[:0] = [str(BATCH), str(DS), str(GRID)]
from check_scenes import check, pending_retakes
from config import load, save, sha
from timing_integrity import validate_voice_timing
from voice_ride import ride, summary
import caption_pipeline as captions

PILOT = Path("D:/YamyamProduction/sakurai-258/we01-pilot/review/intro-v2")
FPS, BRAND = 60, 120

# WE02/07: 175..203 twice, hold 204 >= 60 output frames, 205..300 twice.
# plates.compare resumes at round(.30 * count); count=394 gives 118, 118-58=60.
# WE03 includes the entire 360..1049 run-up, entry hold, turn and total.
MIN_ACTION = {"WE01": {"14": 600}, "WE02": {"01": 600, "06": 600, "07": 394},
              "WE03": {"01": 510, "07": 690, "09": 570, "10": 810},
              "WE04": {"01": 600, "05": 600, "07": 360, "08": 828, "09": 240, "10": 360, "15": 480},
              "WE05": {"01": 660, "04": 546, "06": 468, "10": 840},
              "WE06": {"01": 445, "06": 600, "07": 738, "08": 804, "09": 900},
              "WE07": {"01": 720, "03": 360, "04": 585, "05": 300, "09": 666, "12": 840, "14": 600},
              "WE08": {"01": 810, "03": 540, "04": 480, "05": 600, "08": 1080, "09": 540, "11": 540, "12": 510},
              "WE09": {"01": 510, "05": 660, "07": 660, "08": 360}}


def minimum_frames(folder, script):
    """New boards own their hold times. Preserve the first nine approved edit clocks."""
    board = load(folder / "edit-blueprint.json")
    limits = dict(board.get("minActionFrames", MIN_ACTION.get(script["episode"], {})))
    known = {s["id"] for s in script["scenes"]}
    for sid, frames in limits.items():
        if sid not in known or type(frames) is not int or frames <= 0:
            raise ValueError(("Invalid minActionFrames", script["episode"], sid, frames))
    # Allow the viewer to read the wrap-up before the separate membership card.
    last = board["scenes"][-1]
    if last["route"] == "recap":
        sid = last["id"]
        limits[sid] = max(limits.get(sid, 0), round(FPS * board.get("output", {}).get("recapApproxSec", 10)))
    return limits


def work_folder(stem, selected):
    """Never pick a voice folder by modification time during parallel preparation."""
    base = (BATCH / "local" / stem).resolve()
    if selected is not None:
        if not selected.is_absolute():
            selected = (BATCH if selected.parts[0] == "local" else Path.cwd()) / selected
        selected = selected.resolve()
        if selected.parent != base or not (selected / "tts-manifest.json").is_file():
            raise ValueError(f"--work must be a take folder under {base}")
        return selected
    choices = list(base.glob("*/tts-manifest.json"))
    if len(choices) > 1:
        raise ValueError(f"Multiple {stem} takes. Specify --work under {base}.")
    return work_folder(stem, choices[0].parent) if choices else None


def review_time(episode, sid, length, extra):
    """Expose static tails for editing. Do not stretch narration or slow gameplay."""
    notes = []
    if extra:
        notes.append(f"음성 뒤 {extra}프레임도 시연을 이어서 재생. 장면 끝을 정지해 채우지 않는다.")
    if episode == "WE01" and sid == "06" and length < 1494:
        notes.append(f"저택 1배속 전체 구간보다 {1494-length}프레임 짧음. 실제 재생할 컷을 선택한다.")
    if episode == "WE02":
        if sid == "01" and length > 720:
            notes.append("실황 10초 뒤 공중 자세와 착지를 단계별로 나란히 제시한다.")
        if sid == "06":
            before = min(84, (length-600)//2)
            tail = length - before - 600
            if tail > 60:
                notes.append(f"정상 속도 세 번 이후 {tail}프레임이 남는다. 입력 차이를 확대해 짚는다.")
        if sid == "07":
            resume = min(length-192, max(60, round(length*.30)))
            pause, tail = resume-58, length-resume-192
            if pause > 120 or tail > 60:
                notes.append(f"204 정지 {pause}프레임, 착지 뒤 {tail}프레임. 정지 강조 뒤 첫 돌과 다음 구간을 연결하는 도식으로 넘긴다.")
    return notes


def intro(voice):
    """Use the exact reviewed breath edits. Reject a replacement first take."""
    source = voice / "chunks/01-scene.wav"
    if sha(source) != "558b20156873f1d3ea412cf92c85d93d157015fa65e850693b74436268aecd65":
        raise ValueError("01 changed: recheck the pilot's speech and cue positions")
    timing = load(PILOT / "timing.json")
    path = PILOT / "speech.wav"
    if sha(path) != "0ef9dea7272ab975a005f83e4cdf0e776c059220c51f530f573ea10c84975efd":
        raise ValueError("Pilot speech changed")
    samples, rate = sf.read(path, dtype="int16")
    assert timing["fps"] == FPS and timing["frames"] == 996
    assert samples.ndim == 1 and rate == 24000 and len(samples) * FPS == 996 * rate
    return samples, timing["intervals"]


def figures(unit):
    """Use the same numerals (or Latin product name, such as Wii U) on screen and in the caption, retaining the TTS spelling."""
    display = unit["ko"]
    for spoken, written in sorted(unit.get("figures", {}).items(), key=lambda pair: -len(pair[0])):
        assert spoken in display and any(ch.isdigit() or "A" <= ch <= "Z" for ch in written)
        display = display.replace(spoken, written)
    return display


def align(text, units, proof, duration):
    """Use the D read-back's measured word intervals, preserving authored cue breaks."""
    words = []
    for token in proof["words"]:
        a, b = token["timestamp"]
        if a is None or b is None or a < 0 or b < a:
            raise ValueError(f"Inspect word time: {token}")
        word = token["text"]
        # As in DS collection_clock, preserve the union at overlapping ASR joins.
        while words and (a < words[-1]["timestamp"][1] or a == b):
            prev = words.pop()
            word = prev["text"] + word
            a = min(a, prev["timestamp"][0])
            b = max(b, prev["timestamp"][1])
        words.append({"text": word, "timestamp": [a, b]})
    assert captions.normalized(text) == ''.join(captions.normalized(u["ko"]) for u in units)
    # Align product names read back in Korean to their spoken form, keeping official spelling on screen.
    shown = [unit["ko"] if unit.get("timeSpoken") else figures(unit) for unit in units]
    starts, ends, audit = captions.align_characters(" ".join(shown), words, duration, {}, .93)
    bounds, cursor = [], 0
    for unit, label in zip(units, shown, strict=True):
        nxt = cursor + len(captions.normalized(label))
        if nxt <= cursor or nxt > len(ends):
            raise ValueError(f"Unalignable cue: {unit['ko']}")
        bounds.append((starts[cursor], ends[nxt-1]))
        cursor = nxt
    assert cursor == len(starts)
    return bounds, audit


def stamp(rows, lang):
    def time(frame):
        return captions.srt_stamp(frame / FPS)
    return "\n\n".join(
        f"{c['cue']}\n{time(c['startFrame'])} --> {time(c['endFrameExclusive'])}\n{c[lang]}"
        for c in rows
    ) + "\n"


def soften_false_start(sound, rate, chunk_sha, edit):
    """Remove a reviewed false start without shifting the following caption."""
    a, b = edit['startSample'], edit['endSample']
    ramp = round(rate * .005)
    if chunk_sha != edit['chunkSha256'] or not (0 <= a < a + 2*ramp <= b <= len(sound)):
        raise ValueError("Speech repair belongs to a different take or has invalid bounds")
    fixed = sound.copy()
    fade = np.linspace(1, 0, ramp)
    fixed[a:a+ramp] = np.rint(sound[a:a+ramp] * fade)
    fixed[a+ramp:b-ramp] = 0
    fixed[b-ramp:b] = np.rint(sound[b-ramp:b] * fade[::-1])
    return fixed


def build(voice, stem, script, blocks, gap, script_dir, pilot=None, first=None):
    limits = minimum_frames(script_dir, script)
    plan = load(script_dir/'edit-blueprint.json')
    leads = plan.get('listenFirstFrames', {})
    repairs = plan.get('speechRepairs', {})
    episode = script['episode']
    timing = load(voice / (stem + ".timing.json"))
    wav = voice / (stem + ".wav")
    evidence = validate_voice_timing(timing, script, wav, voice / "chunks")
    report = load(voice / (stem + ".asr-review.json"))
    if not report["complete"] or report["sceneCount"] != len(blocks):
        raise ValueError("Await a complete ASR read-back")
    pcm, rate = sf.read(wav, dtype="int16")
    assert pcm.ndim == 1 and rate in (24000,48000)
    spf = rate // FPS
    gap_samples = round(gap * rate)
    original_end = position = 0
    scenes, rows, pieces, review = [], [], [], []
    for src, block, rec in zip(script["scenes"], blocks, report["scenes"], strict=True):
        sid, units = block["id"], block["cues"]
        scene = evidence["scenes"][sid]
        assert rec["scene"] == sid == src["id"]
        asr = voice / "asr" / (sid + ".json")
        proof = load(asr)
        if proof["audio_sha256"] != scene["chunkSha256"] or rec["audio_sha256"] != scene["chunkSha256"]:
            raise ValueError(f"{sid}: ASR belongs to a different take")
        if rec["expected"] != " ".join(src["lines"]) or rec["recognized"] != proof["text"]:
            raise ValueError(f"{sid}: script or ASR changed")
        begin, end = (round(scene[k] * rate) for k in ("start", "end"))
        assert begin == original_end + (gap_samples if scenes else 0)
        assert not np.any(pcm[original_end:begin]), "Expected silence between scenes"
        chunk, sr = sf.read(voice / "chunks" / f"{sid}-scene.wav", dtype="int16")
        # The channel renderer fades the 6 ms edges in the mix. Verify the interior against the ASR take.
        edge = round(rate * .006)
        assert sr == rate and len(chunk) == end-begin and np.array_equal(chunk[edge:-edge], pcm[begin+edge:end-edge]), sid
        try:
            bounds, audit = align(rec["expected"], units, proof, scene["duration"])
        except ValueError as error:
            raise ValueError(f"{sid}: {error}") from error
        if scenes:
            pieces.append(pcm[original_end:begin])
            position += gap_samples
        original_end = end
        start = BRAND + round(position / spf)
        lead = leads.get(sid, 0)
        if not isinstance(lead, int) or not 0 <= lead <= limits.get(sid, 0):
            raise ValueError(f"{sid}: listening window must fit the planned demonstration")
        if lead:
            pieces.append(np.zeros(lead * spf, dtype=pcm.dtype))
            position += lead * spf
        use_pilot = episode == "WE01" and sid == "01"
        if use_pilot:
            sound = pilot
            intervals = [(start + a, start + b) for a, b in first]
        else:
            sound = pcm[begin:end]
            if sid in repairs:
                edits = repairs[sid]
                for edit in edits if isinstance(edits, list) else [edits]:
                    sound = soften_false_start(sound, rate, scene["chunkSha256"], edit)
                audit["speechRepair"] = repairs[sid]
            intervals = [(BRAND + round((position + a*rate) / spf),
                          BRAND + round((position + b*rate) / spf)) for a, b in bounds]
        pieces.append(sound)
        position += len(sound)
        voice_end = BRAND + round(position / spf)
        minimum = limits.get(sid, 0)
        extra = max(0, minimum - (voice_end - start))
        if extra:
            # Extend the moving plate, not its last still. Do not change cue offsets.
            pieces.append(np.zeros(extra * spf, dtype=pcm.dtype))
            position += extra * spf
        stop = voice_end + extra
        notes = review_time(episode, sid, stop-start, extra)
        if notes:
            review.append(dict(id=sid, reasons=notes))
        if scenes:
            scenes[-1]["endFrameExclusive"] = start
        scenes.append(dict(id=sid, startFrame=start, listenFirstFrames=lead, voiceEndFrameExclusive=voice_end,
                           actionEndFrameExclusive=stop, extraActionFrames=extra,
                           chunkSha256=scene["chunkSha256"], asrSha256=sha(asr),
                           alignment=audit, source="pilot" if use_pilot else "asr"))
        for (a, b), unit in zip(intervals, units, strict=True):
            if not start <= a < b <= voice_end or rows and a < rows[-1]["endFrameExclusive"]:
                raise ValueError(f"{sid}: collapsed or overlapping caption {a}–{b}")
            # Keep the exact input for ASR alignment. An unspoken interjection
            # can be dropped from display only on the take checked by ear.
            display = figures(unit)
            if lead := unit.get("omitLead"):
                assert lead["chunkSha256"] == scene["chunkSha256"]
                assert display.startswith(lead["prefix"]) and lead["prefix"] in ("자, ", "자. ")
                display = display.removeprefix(lead["prefix"])
            rows.append(dict(cue=len(rows)+1, scene=sid, startFrame=a, endFrameExclusive=b,
                             ko=display, en=unit["en"]))

    edited = np.concatenate(pieces)
    assert len(edited) == position
    body = (len(edited) + spf - 1) // spf
    scenes[-1]["endFrameExclusive"] = BRAND + body
    clock = dict(episode=episode, fps=FPS, brandFrames=BRAND, bodyFrames=body,
                 bodyEndFrameExclusive=BRAND+body, sampleRate=rate, sceneGapSamples=gap_samples,
                 scenes=scenes, cues=rows, originalVoiceSha256=evidence["voiceSha256"],
                 subtitleSha256=sha(script_dir / "subtitle-pairs.json"), listening="pending",
                 timingReview=review)
    return clock, np.pad(edited, (0, body * spf - len(edited)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", default="A01", help="Playlist ID, e.g. A02")
    parser.add_argument("--work", type=Path, help="Explicit take folder containing tts-manifest.json")
    parser.add_argument("--check", action="store_true", help="Check inputs only; never write")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O to keep timing integrity checks")
    path, script = check(args.code, subtitles=True)
    folder = path.parent
    episode = script["episode"]
    blocks = load(folder / "subtitle-pairs.json")["scenes"]
    font = captions.measured_font(Path("C:/Windows/Fonts/NotoSansKR-VF.ttf"), 500)
    for block in blocks:
        for cue in block["cues"]:
            for lang in ("ko", "en"):
                captions.geometry(figures(cue) if lang=="ko" else cue[lang], font)
    stem = "sakurai-" + episode.lower()
    work = work_folder(stem, args.work)
    if work is None:
        if args.check:
            print("Text and geometry checked; no take yet. Minimum action frames:", minimum_frames(folder, script))
            return
        raise FileNotFoundError(f"Awaiting {stem} voice manifest")
    manifest = load(work / "tts-manifest.json")
    tts = manifest["tts"]
    voice = work / "voice"
    assert stem == manifest["slug"] == tts["filenameStem"]
    assert ROOT / manifest["paths"]["script"] == path
    # Since the 2026-12-21 move the voice is made in a real folder on D and mirrored into the take
    # (see prepare_voice.py). Accept that bench only while every scene file matches its copy here.
    made = (ROOT / tts["outputDir"]).resolve()
    bench = (ROOT / "shared/output/narration" / stem / work.name / "voice").resolve()
    assert made in (voice.resolve(), bench) and tts["edgeFadeSeconds"] == .006
    if made == bench:
        takes = sorted((bench / "chunks").glob("*-scene.wav"))
        assert takes and all(sha(f) == sha(voice / "chunks" / f.name) for f in takes)
    gap = tts["sceneGapSeconds"]
    assert gap == .72
    pilot = first = None
    if episode == "WE01":
        pilot, first = intro(voice)
        assert len(first) == len(blocks[0]["cues"])
    review = voice / (stem + ".asr-review.json")
    if not review.is_file() or not load(review)["complete"]:
        if args.check:
            print("Input checks passed. Awaiting complete ASR.", work)
            return
        raise FileNotFoundError("Run the full per-scene ASR review first")
    rejected = pending_retakes(work, script)
    if rejected:
        raise ValueError(f"Replace rejected audio before assembly: {rejected}")
    clock, samples = build(voice, stem, script, blocks, gap, folder, pilot, first)
    print(len(clock["cues"]), "timed cue pairs.", clock["bodyFrames"], "body frames.")
    for issue in clock["timingReview"]:
        print(issue["id"], *issue["reasons"])
    if not args.check:
        target = work / "clock"
        target.mkdir(exist_ok=True)
        path = target / "narration.wav"
        if tts.get("engine") == "voxcpm2":
            # Each VoxCPM2 paragraph has already passed the channel's leveler.
            if clock["sampleRate"] != 48000:
                raise ValueError("Unexpected channel sample rate")
            clock["channelVoice"] = tts["channelId"]
        else:
            samples, rides = ride(samples, clock["sampleRate"], clock)
            save(target / "narration-ride.json", rides)
            before, after = ([r[k] for r in rides] for k in ("offsetDb", "resultDb"))
            clock["voiceRide"] = dict(rows="narration-ride.json", beforeDb=[min(before), max(before)],
                                      afterDb=[min(after), max(after)])
            print(summary(rides))
        sf.write(path, samples, clock["sampleRate"], subtype="PCM_16")
        clock["narrationSha256"] = sha(path)
        for lang in ("ko", "en"):
            (target / f"{episode}.{lang}.srt").write_text(stamp(clock["cues"], lang), encoding="utf8")
        save(target / "clock.json", clock)
        print(target)


if __name__ == "__main__":
    main()
