"""I09. Decode real solo windows, compare peak times and verify the contact hold."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from hammer import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['hammer']['file'])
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
        assert n==frames and key=='hammer' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        if sid in ('01','04','07','11'):
            for idx in range(n):
                screen=Screen()
                plates.forge(screen,int(sid),idx,0,lambda name,t:(name,round(60*t)))
                local=idx%(n//2)
                extra=min(max(0,local-48),10) if sid=='11' else 0
                assert screen.index==('quake',36+local-extra)
                shots+=1
        pair=plates.pcm(sid)
        assert np.max(np.abs(pair.reshape(-1)-target[:,0]))<2e-7
        assert np.mean(pair.reshape(-1)*wave[:,0])/np.sqrt(np.mean(pair**2)*np.mean(wave[:,0]**2))>.9999
        count+=n
    first,last=map(lambda x:x.reshape(2,-1,2)[:,:,0],(takes['08'],takes['13']))
    assert np.array_equal(first,last[::-1])
    a,b=takes['04'].reshape(2,-1,2)[:,48*SPF:,0]
    assert [round(np.argmax(abs(q))/48000,2) for q in (a,b)]==[.09,.01]
    assert not a[0] and not b[0]
    a,b=takes['07'].reshape(2,-1,2)[:,48*SPF:,0]
    assert np.array_equal(a[:1900],b[:1900])
    assert np.mean(a[10*SPF:]**2)>36*np.mean(b[10*SPF:]**2)
    a,b=takes['11'].reshape(2,-1,2)[:,48*SPF:,0]
    assert np.mean(a[10*SPF:14*SPF]**2)>12*np.mean(b[10*SPF:14*SPF]**2)
    print('I09',count,'sound frames,',shots,'picture indices, peaks, tails, hold, reverse test OK')


if __name__=='__main__':
    check()
