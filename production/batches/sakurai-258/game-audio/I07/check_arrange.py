"""Verify the intro, loop and picture timing independently of the arrangement source."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from arrange import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['arena']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    class Screen:
        def pic(self,*args):self.index=args[4]
        def text(self,*args):pass
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames*2 and key=='arena' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        a,b=np.split(wave,2)
        if sid=='01':
            assert not np.any(b[:60*SPF]) and np.any(a[:60*SPF])
            assert np.array_equal(a[60*SPF:-480],b[60*SPF:-480])
        elif sid=='09':
            assert np.array_equal(a[480:285*SPF],b[480:285*SPF])
            assert np.array_equal(a[480:60*SPF],a[285*SPF+480:345*SPF])
            assert np.array_equal(b[60*SPF:120*SPF],b[285*SPF:345*SPF])
        else:
            assert not np.array_equal(a,b)
        if sid in ('01','04'):
            for idx in range(n):
                screen=Screen()
                plates.match(screen,int(sid),idx,0,lambda name,t:(name,round(60*t)))
                src,zero=('smash',2731) if sid=='01' else ('fight',210)
                assert screen.index==(src,zero+idx%frames)
        count+=n
    print('I07 checked',count,'sound frames, 1110 picture indices, two returns')


if __name__=='__main__':
    check()
