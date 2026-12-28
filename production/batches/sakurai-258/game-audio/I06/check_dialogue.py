"""Match the six speech edits to the two source takes and both sword clips."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native
import plates
from dialogue import CUTS, SPF, build


def check():
    folder=Path(__file__).parent
    media=load(folder/'source-review.json')['media']
    board=load(folder/'edit-blueprint.json')
    ref=build()
    track=Path(media['booth']['file'])
    total=0
    heard={}
    for sid,(frames,events) in CUTS.items():
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        count=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert count==frames and key=='booth' and round(i*60)==total
        assert board['listenFirstFrames'][sid]-count==18
        wave=_native(track,i,j,count,solo=True,preserve_dynamics=True)[:,0].astype(float)
        target=ref[total*SPF:(total+count)*SPF]
        assert len(wave)==count*SPF
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        heard[sid]=wave
        for start,name in events:
            a,b=plates.interval(start,name)
            assert max(abs(wave[a*SPF:b*SPF]))>4000
        total+=count
    assert CUTS['08'][1][1]==CUTS['09'][1][1]
    assert plates.interval(*CUTS['08'][1][0])[1]>125>plates.interval(*CUTS['09'][1][0])[1]
    def compare(i,j):
        x,y=heard['18'][i*SPF:(i+35)*SPF],heard['18'][j*SPF:(j+35)*SPF]
        assert np.array_equal(x,y)
    compare(9,153)
    compare(82,266)
    class Screen:
        def pic(self,*args):self.index=args[4]
        def text(self,*args):pass
    for t in range(432):
        canvas=Screen()
        plates.movement(canvas,16,t,0,lambda k,x:(k,round(60*x)))
        assert canvas.index==('knight',720+max(0,t%216-50))
    first,second=CUTS['16'][1]
    assert first[0]>50+106 and plates.interval(*second)[1]-216<50
    print('I06 checked',total,'sound frames, two matched sword clips and two dialogue gaps')


if __name__=='__main__':
    check()
