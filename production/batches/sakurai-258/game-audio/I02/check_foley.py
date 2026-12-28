"""Regression checks for foley timing, contact and the nine footfalls."""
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
    track = ROOT / load(folder / 'source-review.json')['media']['foley']['file']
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
    assert [b-a for _,_,a,b,_,_ in cuts] == [150,150,180,204,150,150,180,204,240,240,180]
    items = {}
    for sid,key,a,b,x,y in cuts:
        assert key=='foley' and any(u*60<=a+.01 and v*60>=b-.01 for u,v in pauses)
        samples = _native(track, x, y, b-a, solo=True, preserve_dynamics=sid in plates.PRESERVE_DYNAMICS)
        assert len(samples)==800*(b-a) and 0.001<np.sqrt(np.mean((samples/32768.)**2))<.35
        items.setdefault(sid,[]).append((a,b,samples))
    assert set(items)==set(first)
    for s in scenes:
        sid=s['id']
        if sid not in first:
            continue
        spans = items[sid]
        assert spans[0][0]==s['startFrame'] and spans[-1][1]+18==s['startFrame']+first[sid]
        assert all(u[1]==v[0] for u,v in zip(spans,spans[1:]))
    def strength(sid,frame,count):
        a=items[sid][0][2][800*frame:800*(frame+count)]/32768.
        return np.mean(a*a)**.5
    first = strength('01',57,4)/strength('01',28,4)
    second = strength('02',57,4)/strength('02',28,4)
    assert second>first*2,(first,second)
    assert strength('06',159,4)>strength('06',57,4)*2
    for sid in ['13','14']:
        db = np.array([20*np.log10(strength(sid,f,17)) for f in plates.bank.LOOPS])
        if sid=='13':
            assert np.ptp(db)<.1
        else:
            assert np.ptp(db)>6
        expected = plates.STEP_DB[sid]
        np.testing.assert_allclose(db,expected,atol=.11)
        print(sid,db.round(1).tolist())
    import soundfile as sf
    pcm,sr=sf.read(track)
    assert sr==48000 and len(pcm)==800*sum(n for _,n in plates.bank.CUTS)
    np.testing.assert_allclose(pcm,plates.bank.build(),rtol=0,atol=2**-22)
    print('I02 checked 11 plays, impact separation and matched foley')

if __name__=='__main__':
    check()
