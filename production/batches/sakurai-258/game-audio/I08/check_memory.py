"""I08. Check identical returns, filter balance, audible onset and valve synchronization."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from memory import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['memory']['file'])
    board=load(folder/'edit-blueprint.json')
    ref=build()
    count=0
    takes={}
    class Screen:
        def pic(self,*args):self.index=args[4]
        def text(self,*args):pass
        def dot(self,x,y,color,radius,ring):
            if x==1717:self.on=not ring
            elif x>400:self.x=x
    for sid,frames in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        n=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert n==frames and key=='memory' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        if sid in ('04','06'):
            a,b=np.split(wave,2)
            assert .99<np.mean(a*a)/np.mean(b*b)<1.01
            frequency=np.fft.rfftfreq(len(a),1/48000)
            def ratio(signal):
                energy=np.abs(np.fft.rfft(signal[:,0]))**2
                return energy[frequency<350].sum()/energy.sum()
            assert ratio(a)>ratio(b)+.3
        if sid in ('10','12'):
            found=np.max(np.abs(wave.reshape(n,-1)),axis=1)>.02*np.max(np.abs(wave))
            rising=np.flatnonzero(found & ~np.roll(found,1))
            assert len(rising)==16
            for idx in range(n):
                screen=Screen()
                plates.tank(screen,int(sid),idx,0,lambda name,t:(name,round(60*t)))
                assert screen.index==('tank',1680+idx%240)
                assert screen.x==729+154*((idx//30)%4)
                backbeat=(idx>=240)==(sid=='10')
                assert screen.on==((idx%30-15*backbeat) in range(5))
                assert (idx in rising)==(idx%30==15*backbeat)
        count+=n
    assert np.array_equal(takes['01'],takes['21'])
    a,b=np.split(takes['10'],2)
    c,d=np.split(takes['12'],2)
    assert np.array_equal(a,d)
    assert np.array_equal(b,c)
    print('I08 checked',count,'audio frames, 960 tank frames, 32 valve taps and exact 5s return')


if __name__=='__main__':
    check()
