"""Check the four pairs after decoding through the real solo path."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native
import plates
from soundscape import CUTS, build, excerpt


def check():
    folder=Path(__file__).parent
    media=load(folder/'source-review.json')['media']
    board=load(folder/'edit-blueprint.json')
    track=Path(media['room']['file'])
    assert tuple(CUTS)==plates.SOLO_AUDIO_SCENES==plates.PRESERVE_DYNAMICS
    ref=build()
    for sid,(x,y) in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        count=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert (i,j)==(x,y) and key=='room' and count==480
        assert board['listenFirstFrames'][sid]-count==18
        wave=_native(track,x,y,count,solo=True,preserve_dynamics=True).astype(float)
        assert wave.shape==(384000,2)
        target=ref[i*48000:j*48000]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        if sid=='04':
            stems=np.stack([excerpt(k,t)[5000:-9000].ravel()
                            for k,t in [('hearth',2),('tune',16)]],axis=1)
            def solve(take):
                u,v=stems.T
                w=take[5000:-9000].ravel()
                a,b,c=np.mean(u*u),np.mean(u*v),np.mean(v*v)
                d,e=np.mean(w*u),np.mean(w*v)
                return np.array((c*d-b*e,a*e-b*d))/(a*c-b*b)
            a,b=map(solve,np.split(wave,2))
            delta=20*np.log10(b/a)
            assert np.allclose(delta,[0,-12],atol=.01),delta
            print('Fireplace and music, dB',delta)
        class Screen:
            def pic(self,*args):self.index=args[4]
            def text(self,*args):pass
            def line(self,*args):pass
        for frame in range(count):
            screen=Screen()
            plates.compare(screen,int(sid),frame,0,lambda k,t:(k,round(t*60)))
            src,sec=('ridge',796) if sid=='06' else ('lofi',76 if sid=='11' and frame<240 else 13)
            assert screen.index==(src,sec*60+frame%240)
    print('I04 checked 1920 picture indices and 4 paired comparisons')


if __name__=='__main__':
    check()
