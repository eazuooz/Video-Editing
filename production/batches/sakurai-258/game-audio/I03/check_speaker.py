"""Check the recorded blast, source indices and event loudness after conversion."""
import sys
from pathlib import Path
import csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native
import plates
from speaker import CUTS


def check():
    folder=Path(__file__).parent
    media=load(folder/'source-review.json')['media']
    board=load(folder/'edit-blueprint.json')
    shots=Path(media['blast']['file']).with_name('shots.csv')
    with shots.open(encoding='utf-8-sig') as f:
        hit=next(x for x in csv.DictReader(f) if x['age']=='0')
        assert hit['frame']=='38' and hit['shot']=='0'
    track=Path(media['speaker']['file'])
    assert CUTS==plates.SOLO_AUDIO_SCENES==plates.PRESERVE_DYNAMICS
    for sid in CUTS:
        [(key,start,end,x,y)]=plates.audio_windows(sid)
        count=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert key=='speaker' and count==300 and board['listenFirstFrames'][sid]-count==18
        wave=_native(track,x,y,count,solo=True,preserve_dynamics=True)
        assert wave.shape==(240000,2)
        a,b=np.split(wave,2)
        def level(data):
            return np.sqrt(np.mean(np.square(data[800*38:800*52].astype(float))))
        db=20*np.log10(level(b)/level(a))
        if sid=='01':assert -14.1<db<-13.9
        if sid=='04':assert 5.2<db<5.6
        if sid=='06':assert 0<db<1
        if sid=='09':assert -10<db<-8
        if sid=='12':assert not np.array_equal(a,b)
        print(sid,round(db,2),'dB')
        if sid=='12':
            continue
        class Screen:
            def pic(self,*args):
                self.index=args[4]
            def text(self,*args):pass
        for frame in range(count):
            screen=Screen()
            plates.burst(screen,int(sid),frame,0,lambda k,t:(k,round(t*60)))
            assert screen.index==('blast',frame%150)
    print('I03 checked 1200 picture indices and 5 paired comparisons')


if __name__=='__main__':
    check()
