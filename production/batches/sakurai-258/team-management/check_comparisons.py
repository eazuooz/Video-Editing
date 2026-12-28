"""Match the on-screen numbers to the Unity captures used by E02–E08."""
import json
from pathlib import Path

HERE = Path(__file__).parent


def capture(episode, key):
    source = json.loads((HERE / episode / "source-review.json").read_text("utf-8-sig"))
    media = source["media"][key]
    assert media["fps"] in ("60/1", 60)
    log = Path(media["file"]).with_name("render-telemetry.jsonl")
    rows = []
    with log.open(encoding="utf-8-sig") as lines:
        for index, line in enumerate(lines):
            sample = json.loads(line)
            assert sample["frame"] == index
            rows.append(sample["state"])
    return rows


def verify():
    stop = capture("E02", "stop")
    assert stop[102]["states"] == ["hitstop", "hitstop"]
    assert [round(n, 2) for n in stop[102]["parameters"]] == [.12, .32]
    resumed = [next(i for i in range(102,124) if stop[i]["states"][j]=="follow-through")
               for j in (0, 1)]
    assert resumed == [109, 121]
    hits = capture("E02", "box")
    assert hits[102]["contacts"] == hits[105]["contacts"] == [1, 1]
    assert hits[106]["contacts"] == [1, 2]
    print("E02 follow-through", resumed, "contacts", hits[106]["contacts"])

    barrel = capture("E03", "barrel")
    first = [next(i for i, r in enumerate(barrel) if 0 <= r["parameters"][j] <= 1)
             for j in (0, 1)]
    assert first == [237, 157]
    print("E03 barrel center enters view", first, "lead", (first[0]-first[1])/60)

    door = capture("E04", "door")
    opened = next(i for i, r in enumerate(door) if r["values"][1] == 1)
    allowed = next(i for i, r in enumerate(door) if r["outcome"] == "movement accepted")
    z = [next(o for o in r["objects"] if o["id"]=="player")["position"]["z"] for r in door]
    step = next(i for i in range(opened, len(z)) if z[i] != z[opened])
    assert (opened, allowed, step) == (720, 840, 841)
    print("E04 open, input, movement", opened, allowed, step)

    for key in ("travel", "step", "camera"):
        samples = capture("E05", key)
        arrivals = []
        for side in ("leftX", "rightX"):
            speed = 1.05 if key == "travel" and side == "rightX" else .60
            for i in range(120, 540):
                expected = min(4, (i-120)*speed/60)
                assert abs(samples[i][side] + 2 - expected) < .0001, (key, i, side)
            arrivals.append(next(i for i in range(120,540) if samples[i][side] >= 1.99999))
        assert arrivals == ([520,349] if key == "travel" else [520,520])
        print("E05", key, arrivals)

    edge = capture("E06", "hold")
    drop = next(i for i in range(120,348) if not edge[i]["rightGrounded"])
    land = next(i for i in range(drop,348) if edge[i]["rightGrounded"])
    assert all(edge[i]["leftGrounded"] for i in range(120,348))
    assert (drop, land) == (253, 315)
    slide = capture("E06", "slide")
    # World positions come from single-precision transforms in separate lanes.
    for axis in ("X", "Y"):
        assert max(abs(r["left"+axis] - r["right"+axis]) for r in slide) < 1e-6
    assert round(slide[507]["rightZ"]-slide[507]["leftZ"],2) == 3.45
    print("E06 drop and landing", drop, land)

    tests = 89*89 * 2*2 * 3 * 2
    assert tests == 190104 and divmod(tests*30, 3600) == (1584,720)
    print("E07 hypothetical cases and 30s budget", tests, tests*30)

    stick = capture("E08", "stick")
    full = [next(i for i, r in enumerate(stick) if r[k] == 1)
            for k in ("leftInput", "rightInput")]
    dash = next(i for i, r in enumerate(stick) if "대시" in r["rightState"])
    assert full == [265,160] and (full[0]-full[1])/60 == 1.75 and dash == 157
    print("E08 full stick, right dash", full, dash)


if __name__ == "__main__":
    verify()
