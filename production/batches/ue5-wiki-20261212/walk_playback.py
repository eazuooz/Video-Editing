"""Read changing controls in both final MP4 files, independently of the overlay text."""
from fractions import Fraction
import sys
import av
import numpy as np
from course_scope import WORK,read,save,sha,rootcheck,now,dest
from course_render import source
from walk_control import boundary

OUT=WORK/'continuous'
# Selected full-rate frames show these HUD values in the two UE runs.
SCORE={1:([1,2,3,4],[0,1,2,3,4],'win'),
       2:([0,1,2],[0],'loss'),18:([0,1,2],[0],None),35:([0,1,2],[0],None),
       37:([1,2],[0],'loss'),44:([0,1,2],[0,1],None),
       45:([3,4],[2,3],None),46:([1,2,3,4],[1,2,3,4],'win')}
FLAG={1:[False,True,False],25:[False,True],26:[True,False],
      37:[False],38:[False,True],39:[False,True,False]}


def luma(frame):
    assert frame.format.name=='yuv420p'
    plane=frame.planes[0]
    return np.frombuffer(plane,dtype=np.uint8,count=plane.line_size*plane.height).reshape(
        plane.height,plane.line_size)[:,:plane.width]


def glyph(y,is_item):
    center=1822 if is_item else 208
    return y[54:86,center-12:center+12]>155


def references():
    # Each template comes from an observed native frame. No digit is
    # inferred from the amount of time elapsed during the narration.
    counters=[{},{}]
    end={}
    for asset,times,items,word,ref in (
        (38,{22:0,81:1,150:2},{22:0},'loss',180),
        (48,{182:3,246:4},{87:1,182:2,225:3,311:4},'win',311)):
        path,total,_=source('7.4',dict(asset=asset))
        with av.open(str(path)) as movie:
            movie.streams.video[0].thread_count=2
            for i,f in enumerate(movie.decode(video=0)):
                y=luma(f)
                if i in times:counters[0][times[i]]=glyph(y,False)
                if i in items:counters[1][items[i]]=glyph(y,True)
                if i==ref:end[word]=y[497:583,750:1170].astype(np.int16)
            assert i+1==total
    return [np.stack([s[v] for v in range(5)]) for s in counters],end


def value(y,index,ref):
    error=np.count_nonzero(ref!=glyph(y,index),axis=(1,2))
    low,second=sorted(error)[:2]
    assert low<35 and second-low>35,error
    return int(error.argmin())


def score(y,refs):
    templates,end=refs
    digits=[value(y,i,s) for i,s in enumerate(templates)]
    center=y[497:583,750:1170].astype(np.int16)
    matches=[text for text,pic in end.items() if np.mean(np.abs(pic-center))<12]
    assert len(matches)<2
    return [*digits,matches[0] if matches else None]


def preview(frame,n):
    # The selected instance checkbox is distinct from the class default.
    # The small blue check is visible in the actual editor pane. Compare
    # its blue chroma with neutral pixels, independent of our diagram.
    assert frame.format.name=='yuv420p'
    p=frame.planes[1]
    chroma=np.frombuffer(p,dtype=np.uint8,count=p.line_size*p.height).reshape(p.height,p.line_size)
    x,y=(1720,355) if n in (25,26) else (1176,713)
    blue=int(chroma[y//2-3:y//2+4,x//2-3:x//2+4].max())
    return [blue>150]


def check_file(key,filename,rows,proof,refs):
    expected=SCORE if key=='7.4' else FLAG
    path=dest(key)/filename
    digest=sha(path)
    assert digest==proof['files'][filename]['sha256']
    events={}
    with av.open(str(path)) as movie:
        stream=movie.streams.video[0];stream.thread_count=2
        assert stream.average_rate==60 and (stream.width,stream.height)==(1920,1080)
        for n,want in expected.items():
            boundary()
            row=rows[n-1];start=row['start'];count=row['frames']
            assert n==row['scene']
            movie.seek(int(Fraction(start,60)/stream.time_base),stream=stream)
            changes=[];seen=0
            for frame in movie.decode(video=0):
                tick=frame.pts*frame.time_base*60
                if tick<start:continue
                assert tick==start+seen
                state=score(luma(frame),refs) if refs else preview(frame,n)
                if not changes or changes[-1][1:]!=state:changes.append([seen,*state])
                seen+=1
                if seen==count:break
            assert seen==count
            if refs:
                for col in [1,2]:
                    vals=[v[col] for i,v in enumerate(changes) if not i or v[col]!=changes[i-1][col]]
                    assert vals==want[col-1],(n,col,vals,changes)
                assert changes[-1][3]==want[-1] and not any(v[3] for v in changes[:-1]),(n,changes)
                if n==1:
                    hits=[v[0] for i,v in enumerate(changes) if i and v[2]>changes[i-1][2]]
                    assert all(abs(a-b)<=2 for a,b in zip(hits,[21,53,76,286],strict=True)),hits
            else:
                assert [v[1] for v in changes]==want,(n,changes)
            events[n]=dict(start=start,frames=seen,changes=changes)
    return dict(sha256=digest,scenes=events)


def inspect(key):
    rootcheck();boundary()
    assert key in ('7.4','5.4')
    path=dest(key)
    proof=read(path/'verification.json')
    rows=read(path/'timeline.json')
    refs=references() if key=='7.4' else None
    both={}
    for kind in ['captioned','clean']:
        result=check_file(key,key+'.'+kind+'.mp4',rows,proof,refs)
        print(key,kind,sum(s['frames'] for s in result['scenes'].values()),flush=True)
        both[kind]=result
    assert both['captioned']['scenes']==both['clean']['scenes']
    save(OUT/(key+'-observed.json'),dict(checked=now(),key=key,
         fields=['relativeFrame','TIME','ITEM','result'] if refs else ['relativeFrame','selectedInstanceFlag'],
         variants=both))


if __name__=='__main__':
    inspect(sys.argv[1])
