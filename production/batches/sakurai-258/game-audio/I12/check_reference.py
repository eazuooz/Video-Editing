"""I12. Identical gameplay passes, reversed excerpts and matched RMS."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from reference import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['demo']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    takes={}
    shots=0
    class Screen:
        def pic(self,*args):self.index=args[4]
        def line(self,*args):pass
        def text(self,*args):pass
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames and key=='demo' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        for f in range(n):
            screen=Screen()
            plates.movie(screen,int(sid),f,0,lambda name,t:(name,round(t*60)))
            expected=('kart',2760+f%240) if sid=='05' else ('fish',240+f%420)
            assert screen.index==expected
            shots+=1
        parts=np.split(wave,3 if sid=='05' else 2)
        level=[np.sqrt(np.mean(a*a)) for a in parts]
        assert max(level)/min(level)<1.001
        count+=n
    a,b=np.split(takes['01'],2)
    c,d=np.split(takes['12'],2)
    assert np.array_equal(a,d) and np.array_equal(b,c)
    assert plates.SEQUENCE[1]==plates.SEQUENCE[12][::-1]
    assert not np.array_equal(a,b)
    print('I12',count,'sound frames,',shots,'picture indices, seven level-matched excerpts and same return OK')


if __name__=='__main__':
    check()
