"""I11. Confirm the silent pause, check the level comparison, verify all edit points."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from weather import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['room']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    takes={}
    shots=0
    class Screen:
        def pic(self,*args):self.index=args[4]
        def text(self,*args):pass
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames and key=='room' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        for f in range(n):
            screen=Screen()
            plates.room(screen,int(sid),f,0,lambda name,t:(name,round(t*60)))
            base={'01':[0,0],'03':[12,69,0],'05':[39,39],'07':[51,51],
                  '10':[69,69],'12':[39,39]}[sid][f//240]
            assert screen.index==('lofi',base*60+f%240)
            shots+=1
        count+=n
    a,b=np.split(takes['01'],2)
    assert np.max(np.abs((a-.32*b)[480:-480]))<2  # exclude shared 10 ms fades
    a,b=np.split(takes['07'],2)
    assert not a.any() and np.any(b)
    a,b=np.split(takes['12'],2)
    mask=np.max(np.abs(a.reshape(240,-1)),axis=1)>5
    assert list(np.flatnonzero(mask & ~np.roll(mask,1)))==[60,150]
    c,d=np.split(takes['05'],2)
    # Remove the same ambient bed from both versions of the save test.
    cue=(1.05*d-.2*c)/.85
    assert np.mean(a*cue)/np.sqrt(np.mean(a*a)*np.mean(cue*cue))>.9999
    assert np.sqrt(np.mean((c-cue)**2)/np.mean((d-cue)**2))>5.2
    print('I11',count,'sound frames,',shots,'picture indices, silence, two save ticks and ambiance balance OK')


if __name__=='__main__':
    check()
