"""Replace the sound of a finished take after evening out its captions (voice_ride.py). The picture stream is copied.

usage: relevel.py CODE...        codes from state.json: delivered ones, or the active take before it is registered

Everything is built and audited in <take>/even first. Then the folders are exchanged and the previous clock, sound,
files and audit stay in <take>/superseded/before-even-voice.
"""
import datetime
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import numpy as np
import soundfile as sf

from inspect_design import audio_hash, sha
from inspect_take import inspect
from inventory import load, save
from lesson_sound import make_mix
from lesson_video import bind, model, validate
from voice_ride import loudness, ride

PHONE = Path("D:/YamyamProduction/sakurai-258/quality-20261220/phone")
QUIET = subprocess.BELOW_NORMAL_PRIORITY_CLASS


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y", "-threads", "2", *map(str, args)], check=True,
                   creationflags=QUIET)


def picture_hash(movie):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-map", "0:v:0", "-c", "copy",
                                    "-f", "hash", "-"], creationflags=QUIET).decode().strip()


def heard(mix, clock):
    """Level of every caption's words in a finished mix, from the middle caption."""
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", str(mix), "-vn", "-ac", "1", "-ar", "12000",
                                   "-f", "f32le", "-"], creationflags=QUIET)
    x = np.frombuffer(raw, dtype="float32")
    v = np.array([np.median(loudness(x[c["startFrame"]*200:c["endFrameExclusive"]*200], 12000)) for c in clock["cues"]])
    v = v-np.median(v)
    return dict(minDb=round(float(v.min()), 1), maxDb=round(float(v.max()), 1), below4=int((v < -4).sum()))


def exchange(a, b):
    """Rename with patience: the review page may be reading a file at this moment."""
    for attempt in range(30):
        try:
            b.parent.mkdir(parents=True, exist_ok=True)
            return a.rename(b)
        except PermissionError:
            if attempt == 29:
                raise
            time.sleep(2)


def relevel(code):
    state = load(HERE/"state.json")
    row = state["delivered"].get(code)
    if not row:
        assert state["activeVoice"]["code"] == code
    work = (HERE/(row or state["activeVoice"])["folder"]).resolve()
    clock = load(work/"clock/clock.json")
    channel = clock.get("channelVoice")
    if channel and "integratedGainDb" in load(work/"audio/mix.json")["levels"]:
        return print(code, "already mixed with fixed gain", flush=True)
    if clock.get("voiceRide"):
        return print(code, "already even", flush=True)
    ep = clock["episode"]
    old = load(work/f"output/{ep}/receipt.json")
    assert old["clock"] == sha(work/"clock/clock.json")
    script, module, paths = model(code, work)
    assert old["plates"] == sha(Path(module.__file__)), "The pictures changed after this render"
    bind(module, clock)
    even = work/"even"
    if even.exists():
        raise FileExistsError(even)
    (even/"clock").mkdir(parents=True)
    pcm, rate = sf.read(work/"clock/narration.wav", dtype="int16")
    assert sha(work/"clock/narration.wav") == clock["narrationSha256"]
    if channel:
        shutil.copy2(work/"clock/narration.wav", even/"clock/narration.wav")
    else:
        out, rows = ride(pcm, rate, clock)
        sf.write(even/"clock/narration.wav", out, rate, subtype="PCM_16")
        save(even/"clock/narration-ride.json", rows)
        off, res = ([r[k] for r in rows] for k in ("offsetDb", "resultDb"))
        clock.update(narrationSha256=sha(even/"clock/narration.wav"), narrationBeforeRide=clock["narrationSha256"],
                     voiceRide=dict(rows="narration-ride.json", beforeDb=[min(off), max(off)], afterDb=[min(res), max(res)]))
    for f in (work/"clock").glob("*.srt"):
        shutil.copy2(f, even/"clock"/f.name)
    save(even/"clock/clock.json", clock)
    mix = make_mix(even/"audio", module, clock, paths, even/"clock/narration.wav")
    target = even/"output"/ep
    target.mkdir(parents=True)
    for name in ("clean", "captioned"):
        source, movie = work/f"output/{ep}/{ep}.{name}.mp4", target/f"{ep}.{name}.mp4"
        assert sha(source) == old["hashes"][source.name]
        ff("-i", source, "-i", mix, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-video_track_timescale", "60000",
           "-movflags", "+faststart", movie)
        assert picture_hash(source) == picture_hash(movie), "The picture stream changed"
    assert validate(target/f"{ep}.clean.mp4", old["frames"]) == validate(target/f"{ep}.captioned.mp4", old["frames"])
    for lang in ("ko", "en"):
        shutil.copyfile(work/f"output/{ep}/{ep}.{lang}.srt", target/f"{ep}.{lang}.srt")
    save(target/"receipt.json", dict(old, clock=sha(even/"clock/clock.json"), pictureCopiedFrom=old["hashes"],
                                     soundReplaced=datetime.date.today().isoformat(),
                                     hashes={p.name: sha(p) for p in sorted(target.glob(ep+".*"))}))
    inspect(even)
    report = dict(voice=clock.get("voiceRide") or load(even/"audio/mix.json")["levels"], mixBefore=heard(work/"audio/mix.m4a", clock), mixAfter=heard(mix, clock))
    for f in ("narration-balanced.json", "mix.json"):              # name the places where the files end up
        if channel and f == "narration-balanced.json":
            continue
        text = (even/"audio"/f).read_text(encoding="utf-8")
        (even/"audio"/f).write_text(text.replace("\\\\even\\\\", "\\\\"), encoding="utf-8", newline="\n")
    save(even/"audio/even-voice.json", report)
    keep = work/"superseded/before-even-voice"
    for part in ("clock", "audio", "output"):
        exchange(work/part, keep/part)
        exchange(even/part, work/part)
    for f in sorted((even/"qa").iterdir()):
        if (work/"qa"/f.name).exists():
            exchange(work/"qa"/f.name, keep/"qa"/f.name)
        exchange(f, work/"qa"/f.name)
    (even/"qa").rmdir()
    even.rmdir()
    receipt = sha(work/f"output/{ep}/receipt.json")
    if row:
        draft = HERE/state["draftRoot"][code[0]]/code
        delivery = load(draft/"delivery.json")
        delivery.update(receipt=receipt, files=load(work/f"output/{ep}/receipt.json")["hashes"],
                        audit=load(work/"qa/delivery-audit.json"))
        save(draft/"delivery.json", delivery)
        state = load(HERE/"state.json")
        state["delivered"][code]["receipt"] = receipt
        save(HERE/"state.json", state)
        phone = PHONE/f"{ep}.phone.mp4"
        if phone.is_file():
            fresh = phone.with_suffix(".new.mp4")
            ff("-i", phone, "-i", work/f"output/{ep}/{ep}.captioned.mp4", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
               "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", fresh)
            fresh.replace(phone)
    print(code, json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        relevel(name)
