"""Revisit every flagged cart in both video tracks. Keep the RGB measurements."""
from verify086 import *
from PIL import ImageDraw


def warmth(tile):
    # Gold against a blue-green field. Weight by red minus blue, not luminance.
    weight=np.maximum(0,tile[:,:,0]-tile[:,:,2]).astype(float)
    mass=weight.sum()
    assert mass>0
    y,x=np.indices(weight.shape)
    return mass,np.array([(a*weight).sum()/mass for a in (x,y)])


def inspect(name):
    video=dest/(name+'.mp4')
    audit=qa/(name+'-audit.json')
    doc=read(audit)
    assert doc['file']==sha(video) and not doc['lowContrastCompared']
    assert doc['verifier']==sha(P/'verify086.py')
    samples=[];worst={};measurements=[]
    with av.open(str(video)) as stream:
        src=stream.streams.video[0]
        src.thread_count=2
        assert src.time_base*60000==1
        flags=doc['rawFlags']
        assert {r[0]for r in flags}=={32,33,34,35}
        stream.seek(flags[0][1]*1000,stream=src)
        cursor=stream.decode(src)
        for cid,i,tick,xy,raw,luma,colour in flags:
            frame=next(f for f in cursor if f.pts>=i*1000)
            assert frame.pts==i*1000
            c=cues[cid-1]
            assert c['start']<=i<c['start']+c['count']
            assert c['shot'] in ('D15','D16')
            ref=np.asarray(grid(c,i-c['start'],engine),dtype=np.int16)
            rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
            native=chroma_reference(ref)
            direct,yerr,cerr=patch_errors(rgb,ref,native,[xy])[0]
            assert abs(direct-raw)<1e-6 and direct>=17 and yerr<=luma<10 and cerr<=colour<13
            x,y=xy
            rect=np.s_[y-22:y+23,x-22:x+23]
            crops=[p[rect] for p in (ref,native,rgb)]
            total,pos=warmth(crops[0])
            actual,centre=warmth(crops[-1])
            shift=float(np.linalg.norm(pos-centre))
            ratio=actual/total
            samples.append(i)
            measurements.append([i,cid,tick,x,y,round(direct,4),round(yerr,4),round(cerr,4),round(shift,4),round(ratio,4)])
            if (x,y) not in worst or raw>worst[x,y][0]:
                worst[x,y]=raw,i,[Image.fromarray(crop.astype(np.uint8))for crop in crops]
    assert samples==sorted(set(samples)) and len(worst)==20
    sheet=Image.new('RGB',(4*268,5*120),(19,32,48))
    pen=ImageDraw.Draw(sheet)
    ordered=sorted(worst.items(),key=lambda p:(p[0][1],p[0][0]))
    for j,((x,y),(_,i,images)) in enumerate(ordered):
        a,b=268*(j%4),120*(j//4)
        for col,tile in enumerate(images):
            sheet.paste(tile.resize((82,82),Image.Resampling.NEAREST),(a+86*col,b))
        pen.text((a,b+86),f'{i}   ({x}, {y})     raw / 420 / {name}')
    f=qa/(name+'-flags.png')
    if f.exists():
        with Image.open(f) as prev:assert prev.tobytes()==sheet.tobytes()
    else:sheet.save(f)
    shifts=[r[-2] for r in measurements]
    ratios=[r[-1] for r in measurements]
    print(name,len(samples),max(shifts),min(ratios),max(ratios))
    return dict(samples=samples,sha256=sha(f),metrics=sha(audit),video=doc['file'],
                maxShift=max(shifts),minRatio=min(ratios),maxRatio=max(ratios),readings=measurements,
                worstAtEachPosition=[v[1]for _,v in ordered])


if __name__=='__main__':
    with reserve('flagged-086'):
        validate_encoded()
        cuts={name:inspect(name) for name in ('captioned','clean')}
        store(qa/'flags.json',dict(impl=sha(Path(__file__)),cuts=cuts))
        print(sha(qa/'flags.json'))
