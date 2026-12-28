"""Regression checks for the five listening windows and the shared A/B footage."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, windows, music_pauses
from lesson_video import bind
from inspect_design import ROOT
import plates


def check():
    folder = Path(__file__).parent
    board = load(folder / 'edit-blueprint.json')
    first = board['listenFirstFrames']
    track = ROOT / load(folder / 'source-review.json')['media']['coffee']['file']
    f = 120
    scenes, captions = [], []
    for n, cut in enumerate(board['scenes']):
        sid = cut['id']
        end = f + board['minActionFrames'][sid] + n * 23
        scenes.append(dict(id=sid, startFrame=f, endFrameExclusive=end,
                           actionEndFrameExclusive=end-8, listenFirstFrames=first.get(sid, 0)))
        captions.append(dict(scene=sid, startFrame=f+first.get(sid,0)))
        f = end
    clock = dict(scenes=scenes, bodyFrames=f-120, cues=captions)
    bind(plates, clock)
    cuts = list(windows(plates, clock))
    pauses = music_pauses(plates, clock, cuts)
    assert [b-a for _,_,a,b,_,_ in cuts] == [240,240,240,240,144,180]
    items = {}
    for sid,key,a,b,x,y in cuts:
        assert key=='coffee' and any(u*60<=a+.01 and v*60>=b-.01 for u,v in pauses)
        samples = _native(track, x, y, b-a, solo=True)
        assert len(samples)==800*(b-a) and 0.01<np.sqrt(np.mean((samples/32768.)**2))<.35
        items.setdefault(sid,[]).append((a,b,samples))
    assert set(items)==set(first)
    for s in scenes:
        sid=s['id']
        if sid not in first:
            continue
        spans = items[sid]
        assert spans[0][0]==s['startFrame'] and spans[-1][1]+18==s['startFrame']+first[sid]
        assert all(u[1]==v[0] for u,v in zip(spans,spans[1:]))
    assert np.array_equal(items['02'][0][2],items['11'][0][2])
    assert np.array_equal(items['03'][0][2],items['10'][0][2])
    assert not np.array_equal(items['02'][0][2],items['03'][0][2])

    class Probe:
        def __init__(self, *args):
            self.im = None
        def pic(self,*args):
            self.im = args[4]
        def text(self,*args):
            pass

    original = plates.Frame
    try:
        plates.Frame = Probe
        for a,b,name,offset in [('02','03','rally',2394),('10','11','lofi',720)]:
            for sid in [a,b]:
                for i in range(240):
                    key,t = plates.render(sid,i/(60*plates.REFERENCE_SECONDS[sid]),lambda k,u:(k,u))
                    assert key==name and round(t*60)==offset+i,(sid,i,key,t)
    finally:
        plates.Frame = original
    print('I01 verified 6 music cuts, 5 clean narration entries and 960 video source indices')


if __name__=='__main__':
    check()
