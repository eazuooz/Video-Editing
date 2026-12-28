"""Check visual and audio contact on the clock used by the episode."""
import csv
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from inventory import load
from lesson_sound import _native
import plates
from materials import TAKES, SPF, build


def check():
    folder=Path(__file__).parent
    media=load(folder/'source-review.json')['media']
    board=load(folder/'edit-blueprint.json')
    with Path(media['marks']['file']).with_name('shots.csv').open(encoding='utf-8-sig') as f:
        mark=next(x for x in csv.DictReader(f) if x['k']=='7' and x['f']=='57')
        assert mark['gap']=='0.0000' and mark['active']=='1'
    # Verify the measured flash in the clip itself, not a gameplay hitbox.
    from lesson_video import open_media
    with open_media({'sf2':media['sf2']['file']}) as grab:
        def intensity(i):
            im=grab('sf2',i/60).resize((1104,621))
            crop=np.array(im.crop((314,517,336,539))).astype(float)
            return np.minimum(crop[:,:,0],crop[:,:,1]).mean()
        assert intensity(1031)>intensity(1030)+36
    assert plates.RUNS['03'][1]==(1031-990,)
    ref=build()
    track=Path(media['materials']['file'])
    total=contacts=0
    for sid,n,stamps,kinds in TAKES:
        [(key,start,end,i,j)]=plates.audio_windows(sid)
        count=round((end-start)*plates.REFERENCE_SECONDS[sid]*60)
        assert count==2*n and key=='materials' and round(i*60)==total
        assert board['listenFirstFrames'][sid]-count==18
        wave=_native(track,i,j,count,solo=True,preserve_dynamics=True)[:,0].astype(float)
        target=ref[total*SPF:(total+count)*SPF]
        assert len(wave)==count*SPF
        assert np.mean(wave*target)/np.sqrt(np.mean(wave**2)*np.mean(target**2))>.9999
        class Screen:
            def pic(self,*args):self.index=args[4]
            def text(self,*args):pass
        for fr in range(count):
            t=fr%n
            if int(sid) in plates.SOURCES:
                screen=Screen()
                plates.impact(screen,int(sid),fr,0,lambda k,time:(k,round(time*60)))
                base={'01':('marks',1680),'03':('sf2',990),'06':('marks',1680),'11':('wall',0)}[sid]
                assert screen.index==(base[0],base[1]+t)
            else:
                for stamp in stamps:
                    assert (plates.drop_state(t,stamp)==0)==(t>=stamp)
            if t in stamps:
                assert not np.any(wave[(fr-1)*SPF:fr*SPF])
                assert max(abs(wave[fr*SPF:(fr+1)*SPF]))>700
                contacts+=1
        if sid=='12':
            a,b=np.split(wave,2)
            for idx,stamp in enumerate(stamps):
                region=slice(stamp*SPF,(stamp+25)*SPF)
                assert (np.array_equal(a[region],b[region]))==(idx!=1)
        total+=count
    print('I05 frames and contacts',total,contacts)


if __name__=='__main__':
    check()
