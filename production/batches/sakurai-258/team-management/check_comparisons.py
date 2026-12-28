"""Match the on-screen numbers to the Unity captures used by E02–E14."""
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

    jump = capture("E10", "jump")
    landing = next(i for i,r in enumerate(jump) if r["states"]==["landed","landed"])
    assert landing == 161
    dx = [round(jump[landing]["positions"][j]["x"]-jump[0]["positions"][j]["x"], 2)
          for j in range(2)]
    assert dx == [2.16, -.39]
    assert all(round(max(r["positions"][j]["y"] for r in jump),2) == 2.10 for j in range(2))
    assert jump[120]["positions"][1]["x"] == max(r["positions"][1]["x"] for r in jump[:landing])
    print("E10 jump landing", landing, dx)

    save = capture("E11","save")
    assert all(r["values"][:3] == [0, int(i>=840), 0] for i,r in enumerate(save))
    print("E11 reroll at 840, committed reward preserved")

    duel = capture("E12","duel")
    conditions = [[2.4,4.8,1.8,4], [2.4,2.4,1.8,4], [2.4,2.4,1.8,1.8]]
    for n,settings in enumerate(conditions):
        part = duel[480*n:480*(n+1)]
        assert all([round(x,1) for x in row["values"][:4]] == settings for row in part)
        arrives = [next(i for i,row in enumerate(part) if row["outcome"].split(" / ")[j]=="True")
                   for j in (0,1)]
        assert arrives == [348, 263 if n<2 else 348]
        assert round((arrives[0]-arrives[1])/60,2) == (1.42 if n<2 else 0)
        print("E12 trial", n+1, "contact frames", arrives)

    race = capture("E13","rule")
    assert all(abs(row["values"][1]-row["values"][2]) < .0001 for row in race[600:960])
    assert [round(race[i]["values"][1],2) for i in (660,900)] == [3.30,2.40]
    print("E13 matching gaps", 3.30, 2.40)

    boost = capture("E14","boost")
    x = [round(o["position"]["x"],3) for o in boost[900]["objects"][:2]]
    assert x == [-3.35,5.145]
    assert round((x[1]-3)/(x[0]+5),2) == 1.30
    print("E14 knockback positions", x)


if __name__ == "__main__":
    verify()
