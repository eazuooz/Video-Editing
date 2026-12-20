"""Check the capture and the virtual response. Run with sakurai-258 on PYTHONPATH."""
from importlib import util

import av
import numpy as np

from check_scenes import check
from inventory import load
from lesson_video import ROOT, open_media


def crossings(video):
    hits = []
    with av.open(str(video)) as source:
        for index, img in enumerate(source.decode(video=0)):
            assert img.width == 1920 and img.height == 1080 and round(img.time * 60) == index
            if index < 84:
                # Dark pixels beyond the line in the upper-body crop of the left fighter.
                area = np.asarray(img.to_image().convert("L"))[204:535, 655:844]
                if np.any(area < 138):
                    hits.append(index)
    assert index == 179
    return [i for i in hits if i - 1 not in hits]


def check_pair():
    script, _ = check("A04", files=True, subtitles=True)
    info = load(script.parent / "source-review.json")["media"]["combo"]
    video = ROOT / info["file"]
    spec = util.spec_from_file_location("we04", script.parent / "plates.py")
    plates = util.module_from_spec(spec)
    spec.loader.exec_module(plates)
    ticks = crossings(video)
    assert ticks == [plates.FIRST, plates.SECOND] == [32, 58], ticks
    with open_media({"combo": video}) as grab:
        for tick in [32, 58, 62, 65, 68, 70, 75]:
            frames = []
            for early in (False, True):
                frame = plates.Frame("", "")
                plates.fighter(frame, grab, 133, 282, tick, delayed=True, early=early)
                frames.append(np.asarray(frame.im.crop((133, 282, 863, 730))))
            left, right = frames
            assert np.array_equal(left[:, :475], right[:, :475]), tick
            assert np.array_equal(left, right) == (tick < 58), tick
            if tick == 65:
                # The delayed left target is still blue while the early right target moved away.
                assert tuple(left[120, 503]) == (52, 88, 122)
                assert tuple(right[120, 595]) == (194, 69, 49)
    print("Unreal punches at", ticks, "Target responses at 58 and 70. Pose pixels match.")


if __name__ == "__main__":
    check_pair()
