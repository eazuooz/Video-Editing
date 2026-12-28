"""Match the on-screen numbers to the Unity captures used by E03–E05."""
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


if __name__ == "__main__":
    verify()
