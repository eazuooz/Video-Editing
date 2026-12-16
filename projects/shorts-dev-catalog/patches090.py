"""Revisit every flagged field marker in both video tracks. Keep the RGB measurements."""
from verify090 import *
from PIL import ImageDraw


def detail(a, b):
    x, y = (tile.astype(float) @ np.array([.2126, .7152, .0722]) for tile in (a,b))
    x -= x.mean()
    y -= y.mean()
    return float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()))


def inspect(name):
    video=dest/(name+'.mp4')
    audit=qa/(name+'-audit.json')
    doc=read(audit)
    assert doc['file']==sha(video) and not doc['lowContrastCompared']
    assert doc['verifier']==sha(P/'verify090.py')
    samples=[];worst={};measurements=[]
    with av.open(str(video)) as stream:
        src=stream.streams.video[0]
        src.thread_count=2
        assert src.time_base*60000==1
        flags=doc['rawFlags']
        assert {r[0]for r in flags}=={2,4}
        stream.seek(flags[0][1]*1000,stream=src)
        cursor=stream.decode(src)
        for cid,i,tick,xy,raw,luma,colour in flags:
            frame=next(f for f in cursor if f.pts>=i*1000)
            assert frame.pts==i*1000
            c=cues[cid-1]
            assert c['start']<=i<c['start']+c['count']
            assert c['shot'] in ('D1','D2')
            ref=np.asarray(grid(c,i-c['start'],engine),dtype=np.int16)
            rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
            native=chroma_reference(ref)
            direct,yerr,cerr=patch_errors(rgb,ref,native,[xy])[0]
            assert abs(direct-raw)<1e-6 and direct>=17 and yerr<=luma<10 and cerr<=colour<13
            x,y=xy
            rect=np.s_[y-22:y+23,x-22:x+23]
            crops=[p[rect] for p in (ref,native,rgb)]
            assert (x,y)==(529,338)
            similarity=detail(crops[0],crops[2])
            offsets=[(detail(crops[0],rgb[y-22+dy:y+23+dy,x-22+dx:x+23+dx]),dx,dy)
                     for dy in range(-3,4) for dx in range(-3,4)]
            best=max(offsets)
            assert best[1:]==(0,0) and similarity>.94
            samples.append(i)
            measurements.append([i,cid,tick,x,y,round(direct,4),round(yerr,4),round(cerr,4),round(similarity,6),*best[1:]])
            if i not in worst:
                worst[i]=raw,i,[Image.fromarray(crop.astype(np.uint8))for crop in crops]
    assert samples==sorted(set(samples)) and len(worst)==len(samples)
    sheet=Image.new('RGB',(3*268,((len(samples)+2)//3)*120),(19,32,48))
    pen=ImageDraw.Draw(sheet)
    ordered=sorted(worst.items())
    for j,(_,(_,i,images)) in enumerate(ordered):
        a,b=268*(j%3),120*(j//3)
        for col,tile in enumerate(images):
            sheet.paste(tile.resize((82,82),Image.Resampling.NEAREST),(a+86*col,b))
        pen.text((a,b+86),f'{i}   ({x}, {y})     raw / 420 / {name}')
    f=qa/(name+'-flags.png')
    if f.exists():
        with Image.open(f) as prev:assert prev.tobytes()==sheet.tobytes()
    else:sheet.save(f)
    minimum=min(r[8] for r in measurements)
    print(name,len(samples),minimum)
    return dict(samples=samples,sha256=sha(f),metrics=sha(audit),video=doc['file'],
                minimumCorrelation=minimum,readings=measurements)


if __name__=='__main__':
    with reserve('flagged-090'):
        validate_encoded()
        cuts={name:inspect(name) for name in ('captioned','clean')}
        store(qa/'flags.json',dict(impl=sha(Path(__file__)),cuts=cuts))
        print(sha(qa/'flags.json'))
