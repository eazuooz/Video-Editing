"""Read-only #117 exposure117-v3 inventory; never opens media or starts Unity.

p = plan()
Use capture_bytes(p) as the *new* v3 JSONL score. For each actual word-aligned
presentation tick use resolve(p, cue, tick, spoken). Fetch and verify the indicated
PNG(s) separately, then explain117.panel(rgb, result['row'], spoken, cue=cue,
wrong=prior_rgb). The requested guide clock survives native image reuse.

Tick 60 is an available endpoint, not an extra display frame on every second.
During a continuous sweep show 0..59, then the next cue's 0. Do not stretch
or loop a clock to fit unmeasured speech. D2 uses stepped stills, not 24 Hz video.
"""
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import checks117
import explain117 as guide
import score117 as score

P = Path(__file__).resolve().parent
V = Path("D:/YamyamProduction/shorts-dev-catalog/v1")
Q = V / "review/117"
PILOT = V / "work/exposure117-v3-f01d932f99eff297"
REVIEW = P / "trials/117-shutter-cards-review-v1.json"
REVIEW_SHA = "45115914a5edd106c26c7a23a1a6a5c64804ffc0725cba09bfc058bb4de3b86f"
DRAFT = P / "drafts/117-lesson-v2.json"
REPORT = Q / (PILOT.name + "-check.json")
POSES = tuple(score.pilot())


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def pinned(path, digest):
    require(path.suffix in (".py", ".json", ".jsonl", ".cs", ".txt", ".meta"),
            "Only text evidence may be read")
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f"Changed evidence {path}")
    return data


def records(path, digest):
    return [json.loads(line) for line in pinned(path, digest).splitlines()]


def native_key(row):
    """Exact inputs to Integrate/Composite. Keep unwrapped lane times and lane order."""
    main = 0
    if row["view"] == 16:
        main = {66: 0, 67: 1, 68: 2, 69: 2}[row["id"]]
    lanes = tuple((l["fps"], l["shutter"], l["frame"], l["turns"]) for l in row["lanes"])
    return row["road"], row["following"], row["uniform"], main, lanes


def _source(cue, tick, spoken):
    require(type(spoken) is bool, "Resolve the whole-word onset before selecting instruments")
    requested = score.pose(cue, tick)
    src = guide.source_cue(cue, spoken)
    if src != cue or cue == 64:
        return score.pose(src, 30)
    return requested


def resolve(p, cue, tick, spoken):
    """Use the binding for the guide's requested time, not its canonical capture row."""
    row = _source(cue, tick, spoken)
    primary = p["bindings"][cue][tick]
    if cue == 64 and not spoken:
        primary = ("pilot", 116)
    prior = ("pilot", 72) if cue == 46 or (cue == 45 and spoken) else None
    kind, j = primary
    require(kind in ("pilot", "missing") and type(j) is int and j >= 0, "Bad source reference")
    actual = POSES[j] if kind == "pilot" else score.pose(*p["toFilm"][j])
    require(native_key(actual) == native_key(row), ("Wrong native state", cue, tick))
    return dict(primary=primary, prior=prior, row=row)


def capture_bytes(p):
    """Same JSONL serialization and zero-based serials as pilot117. No files written."""
    return "".join(json.dumps(score.pose(i, t), separators=(",", ":"), allow_nan=False) + "\n"
                   for i, t in p["toFilm"]).encode("utf-8")


def _axis(driver, readings):
    # Read just the literal calibration table. Do not import any capture drivers.
    probes = next(ast.literal_eval(node.value) for node in ast.parse(driver).body
                  if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PROBES"
                                                         for t in node.targets))
    require(len(readings) == 20, "Missing orientation samples")
    for s, (h, x, y, color, alpha) in zip(readings, probes, strict=True):
        require((s["h"], s["x"], s["y"]) == (h, x, y) and abs(s["linear"]["a"] - alpha) <= .001,
                "Sensor orientation or coverage")
        for k, field, shift in zip("rgb", ("red", "green", "blue"), (16, 8, 0)):
            channel = (color >> shift) & 255
            v = channel / 255
            linear = v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
            require(abs(s[field] - channel) <= 6 and abs(s["linear"][k] - linear) <= .012,
                    ("Sensor color", x, y, k))


def _verify_trace(report, saved, trace):
    require(len(POSES) == len(saved) == len(report["checks"]) == len(report["frames"]) == 134
            and not report["flags"] and len(trace) == 244, "Incomplete pilot")
    offset = 0
    by_frame = []
    for j, (row, stored, observed) in enumerate(zip(POSES, saved, report["checks"], strict=True)):
        require(row == stored, ("Pilot score mismatch", j))
        logs = trace[offset:offset + len(row["lanes"])]
        offset += len(logs)
        by_frame.append(logs)
        metrics, flags = checks117.assess(row, j, logs)
        require(not flags and all(observed[k] == value for k, value in metrics.items()) and
                max(observed["displayMaxDelta"]) <= .015 and min(observed["contrast"]) >= 6,
                ("Invalid pilot trace", j, flags))
    require(offset == len(trace), "Unused lane telemetry")
    wrong, right = by_frame[72][0], by_frame[78][0]
    require(all(wrong[k] == right[k] for k in ("wheel", "star", "post", "postTravel", "carTravel", "seconds"))
            and [wrong["filterTravel"], right["filterTravel"]] == [-16, 0], "Unmatched D9/D10 stills")
    for j, sweep in ((116, [6., 3.]), (121, [3., 3.])):
        checks117.compare("D15 sweep", [z["sweep"] for z in by_frame[j]], sweep)
        checks117.compare("D15 centers", [z["center"] for z in by_frame[j]], [24., 24.])


def _inputs():
    review = json.loads(pinned(REVIEW, REVIEW_SHA))
    require(review["base"] == PILOT.name, "Changed pilot folder")
    form = json.loads(pinned(DRAFT, review["draft"]))
    report = json.loads(pinned(REPORT, review["baseSha"]))
    folder, proof_sha = review["versions"][-1]
    cards = json.loads(pinned(Q / folder / "proof.json", proof_sha))
    require(cards["draft"] == review["draft"] and cards["trial"] == review["baseSha"] and
            cards["priorFrames"] == 134 and cards["traceRows"] == 244 and
            form["n"] == cards["n"] == 117 and form["code"] == "B70", "Wrong lesson or cards")
    pinned(P / "shutter_cards117.py", cards["generator"])
    pinned(P / "explain117.py", cards["labels"])
    for source, h in form["inputsSha256"].items():
        if Path(source).suffix in (".py", ".json", ".jsonl", ".cs", ".txt", ".meta"):
            pinned(P.parents[1] / source, h)
    require([(e["shot"], e["engine"], e["cues"]) for e in form["experiments"]] ==
            [(f"D{v}", "Unity", list(range(lo, hi+1))) for v, (lo, hi) in enumerate(score.CUES, 1)],
            "Demo order changed")
    require(len(form["lines"]) == len(form["wordCandidates"]) == 71, "Cue inventory changed")
    for i, (line, phrase) in enumerate(zip(form["lines"], form["wordCandidates"], strict=True), 1):
        require(line["id"] == phrase["id"] == i and line["shot"] == phrase["shot"] and
                line["ko"].count(phrase["phrase"]) == 1 and
                (line["shot"] == f"D{score.VIEWS[i]}" if i in score.VIEWS else line["shot"].startswith("G")),
                ("Cue or candidate phrase differs", i))
    cfg = report["inputs"]
    require(Path(report["capture"]) == PILOT == Path(form["pilot117_v3"]["root"]) and
            Path(form["pilot117_v3"]["report"]) == REPORT and cfg["count"] == 134 and
            cfg["entry"] == "Yamyam117.Exposure117.RunV3" and
            json.loads(pinned(Q / (PILOT.name + "-attempt.json"), report["attempt"])) == cfg,
            "Unexpected pilot inputs")
    require((PILOT / "done.txt").read_text("utf-8") == cfg["engine"]["version"] + " 134",
            "No successful V3 marker")
    pinned(P / "shutter117.py", cfg["model"])
    for name, h in cfg["support"].items():
        pinned(P / name, h)
    for name, h in cfg["unity"].items():
        pinned(P / (name + ".txt"), h)
    pinned(PILOT.with_suffix(".txt"), cfg["settings"])
    pinned(PILOT / "toy.txt", report["geometry"])
    driver = pinned(P / "pilot117_v3.py", cfg["driver"])
    axis = records(PILOT / "axis.jsonl", report["axisHash"])
    require(report["axis"] == axis and report["verifier"] == cfg["driver"], "Wrong orientation record")
    _axis(driver, axis)
    _verify_trace(report, records(PILOT.with_suffix(".jsonl"), cfg["score"]),
                  records(PILOT / "trace.jsonl", report["trace"]))
    return form, report, cards, dict(review=REVIEW_SHA, draft=review["draft"], pilot=review["baseSha"],
                                     trace=report["trace"], cards=proof_sha)


def _verify_cards(p, form, report, cards):
    ids = {(z["id"], z["tick"]): j for j, z in enumerate(POSES)}
    frames = report["frames"]
    order = [(i, spoken) for i in score.VIEWS for spoken in (False, True)]
    for (i, spoken), sample in zip(order, cards["rows"], strict=True):
        result = resolve(p, i, 30, spoken)
        n = ids[guide.source_cue(i, spoken), 30]
        prev = result["prior"]
        require((sample["cue"], sample["spoken"], sample["phrase"], sample["frame"], sample["prior"])
                == (i, spoken, form["wordCandidates"][i-1]["phrase"], n, prev and prev[1])
                and result["row"] == POSES[n] and result["primary"][0] == "pilot"
                and frames[f"{result['primary'][1]:05}.png"] == frames[f"{n:05}.png"],
                ("Shutter card mismatch", i, spoken))


def plan():
    """bindings[cue][tick] holds the post-onset reference. Use resolve for playback."""
    form, report, cards, pins = _inputs()
    frames = report["frames"]
    first = {}
    for j, row in enumerate(POSES):
        k = native_key(row)
        prev = first.setdefault(k, j)
        require(frames[f"{j:05}.png"] == frames[f"{prev:05}.png"], ("Conflicting pilot alias", j, prev))
    # Keep the exact reviewed comparison witnesses even if an earlier cue has
    # the same native image. Other duplicates take the first available serial.
    for serial in (72, 78, 116, 121):
        first[native_key(POSES[serial])] = serial
    lookup = {k: ("pilot", j) for k, j in first.items()}
    missing, bindings, used = [], {}, set()
    for i in score.VIEWS:
        bindings[i] = []
        for tick in range(61):
            k = native_key(_source(i, tick, True))
            if k not in lookup:
                lookup[k] = ("missing", len(missing))
                missing.append((i, tick))
            if k in first:
                used.add(first[k])
            bindings[i].append(lookup[k])
    p = dict(n=117, fps=60, inputs=pins, bindings=bindings, toFilm=missing,
             pilotStates=len(first), pilotUsed=sorted(used), missingByCue=dict(Counter(i for i, _ in missing)),
             traceRows=sum(len(score.pose(*pair)["lanes"]) for pair in missing),
             pilotMediaRehashed=False, actualWordTiming=False, finalCapture=False, localReviewOnly=True)
    _verify_cards(p, form, report, cards)
    p["scoreSha256"] = sha256(capture_bytes(p)).hexdigest()
    return p


if __name__ == "__main__":
    result = plan()
    print(json.dumps(dict(requests=sum(map(len, result["bindings"].values())),
                          pilotUsed=len(result["pilotUsed"]), newPoses=len(result["toFilm"]),
                          traceRows=result["traceRows"], score=result["scoreSha256"])))
