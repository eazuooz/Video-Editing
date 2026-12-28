"""I13. Check the demo clock, sustained level and swap intervals after conversion."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native,_excerpt, SPF
import plates
from channels import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['probes']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    takes={}
    shots=0
    class Screen:
        def pic(self,*args):self.index=args[4]
        def line(self,*args):pass
        def dot(self,*args):pass
        def text(self,*args):pass
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames and key=='probes' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_excerpt(plates,sid,track,i,j,n,solo=True).astype(float)
        if sid in plates.LISTENING_TRIM_DB:
            before=_native(track,i,j,n,solo=True).astype(float)
            db=10*np.log10(np.mean(wave**2)/np.mean(before**2))
            assert abs(db-plates.LISTENING_TRIM_DB[sid])<.01
        else:
            assert np.array_equal(wave,_native(track,i,j,n,solo=True))
        target=ref[count*SPF:(count+n)*SPF]
        r=np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))
        print(sid,'r',round(r,5),'dBFS',round(10*np.log10(np.mean((wave/32768)**2)),1))
        assert r>.96
        takes[sid]=wave
        if sid in ('09','17'):
            for f in range(n):
                screen=Screen()
                plates.game(screen,int(sid),f,0,lambda name,t:(name,round(t*60)))
                assert screen.index==('nes',318+f%240)
                shots+=1
            a,b=np.split(wave,2)
            q=slice(145*SPF,153*SPF)
            soft,loud=(a,b) if sid=='09' else (b,a)
            assert np.mean(loud[q]**2)>30*np.mean(soft[q]**2)
        count+=n
    sig=takes['05'][:,0]
    for j,(a,ratio) in enumerate(zip(np.split(sig,3),(.125,.25,.5))):
        assert abs(np.mean(a[24000:72000]>0)-ratio)<.02
    for a,freq in zip(np.split(takes['03'][:,0],2),(173,346)):
        assert np.argmax(np.abs(np.fft.rfft(a)))/2==freq
    for a in np.split(takes['11'],2):
        assert np.max(np.abs(a[13000:68000]))>2000
    print('I13',count,'sound frames,',shots,'picture indices, duty, frequency, interruption, headroom OK')


if __name__=='__main__':
    check()
