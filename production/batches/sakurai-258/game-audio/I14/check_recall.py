"""I14. The hidden cue and its reveal must stay identical at the sample level."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _excerpt, SPF
import plates
from recall import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['quiz']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    takes={}
    shots=0
    class Screen:
        def pic(self,*args):self.index=args[4]
        def line(self,*args):pass
        def __init__(self):self.d=self;self.shown=False
        def rounded_rectangle(self,*a,**kw):self.shown=True
        def text(self,*args):pass
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames and key=='quiz' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_excerpt(plates,sid,track,i,j,n,solo=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        def frame(name,t):return name,round(60*t)
        if sid in ('06','08','11'):
            for f in range(n):
                screen=Screen()
                if sid=='08':
                    plates.quiz(screen,f,0,frame,True)
                    expect=('quake',36+f) if f<150 else ('impact',240+f-150) if f<270 else ('lofi',2340+f-270)
                else:
                    plates.room(screen,int(sid),f,0,frame)
                    expect=('lofi',(720 if sid=='06' else 2340)+f%240)
                assert screen.index==expect
                x=f%240 if sid=='11' else f-270
                if sid in ('08','11'):
                    assert screen.shown==(60<=x<105 or 150<=x<195)
                shots+=1
        count+=n
    assert np.array_equal(takes['01'],takes['08'])
    assert not np.any(takes['11'][:240*SPF])
    audio=takes['11'][240*SPF:]
    same=takes['08'][270*SPF:]
    assert np.mean(audio*same)/np.sqrt(np.mean(audio**2)*np.mean(same**2))>.9999
    print('I14',count,'sound frames,',shots,'picture indices; repeated cues, silence and save indicators OK')


if __name__=='__main__':
    check()
