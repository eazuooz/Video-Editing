"""I10. Every comparison uses the same frame of contact and an isolated sound."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native, SPF
import plates
from crystal import CUTS,build


def check():
    folder=Path(__file__).parent
    assert plates.CUTS==CUTS
    track=Path(load(folder/'source-review.json')['media']['crystal']['file'])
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
        assert n==frames and key=='crystal' and round(i*60)==count
        assert board['listenFirstFrames'][sid]-n==18
        wave=_native(track,i,j,n,solo=True,preserve_dynamics=True).astype(float)
        target=ref[count*SPF:(count+n)*SPF]
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        takes[sid]=wave
        pair=wave.reshape(2,-1,2)
        a,b=pair[:,:,0]
        assert np.array_equal(a,b)==(sid=='12')
        if sid=='04':assert np.sum(b[50*SPF:]**2)<.01*np.sum(a[50*SPF:]**2)
        if sid=='07':assert np.argmax(abs(a))-np.argmax(abs(b))>SPF*3
        for x in (a,b):
            assert np.argmax(abs(x)>0)//SPF==38
        for f in range(n):
            screen=Screen()
            plates.magic(screen,int(sid),f,0,lambda name,t:(name,round(t*60)))
            first=240 if sid=='12' and f>=120 else 1440
            assert screen.index==('impact',first+f%120)
            shots+=1
        count+=n
    assert np.array_equal(takes['01'][120*SPF:],takes['04'][:120*SPF])
    assert np.array_equal(takes['04'][120*SPF:],takes['07'][120*SPF:])
    assert np.array_equal(takes['10'][120*SPF:],takes['12'][120*SPF:])
    print('I10',count,'sound frames,',shots,'picture indices, day and night, 10 hits OK')


if __name__=='__main__':
    check()
