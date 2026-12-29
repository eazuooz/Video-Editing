"""Decode final UE lesson pairs. Index by digest so a corrected cut cannot inherit a pass."""
from course_scope import *
from concurrent.futures import ProcessPoolExecutor, as_completed
from PIL import Image,ImageDraw
import av, numpy as np, itertools
A=REVIEW/'three-pass-20261229'
OUT=BASE/'delivery'
def plan_for(k):
    p=OUT/k
    proof=read(p/'delivery.json')
    start=proof['parts']['brandingFrames']
    tl=read(dest(k)/'timeline.json')
    rows=[]
    for s in tl:
        for j,(offset,ko,en) in enumerate(s['cues']):
            end=s['cues'][j+1][0] if j+1<len(s['cues']) else s['frames']
            rows.append((s['scene'],start+s['start']+offset,start+s['start']+end,ko,en))
    return proof,tl,rows
def luma(f):
    p=f.planes[0]
    return np.frombuffer(p,np.uint8,count=p.line_size*f.height).reshape(f.height,p.line_size)[:,:f.width]
def runs(frames):
    return [[r[0],r[-1]+1] for r in [list(x[1] for x in g) for _,g in itertools.groupby(enumerate(frames),key=lambda v:v[1]-v[0])]]
def check(k):
    import course_render as r
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
    p=OUT/k
    proof,tl,rows=plan_for(k)
    paths=[p/f'{k}.{s}.mp4' for s in ('captioned','clean')]
    files={x.name:sha(x) for x in paths}
    assert all(proof['files'][f]['sha256']==v for f,v in files.items()),k
    target=A/'frames'/f'{k}.json'
    sig=[sha(dest(k)/'timeline.json'),sha(Path(__file__))]
    if target.exists() and read(target)['files']==files and read(target)['logic']==sig and (target.with_suffix('.jpg')).exists():return k,'cached'
    capPoints={(a+b)//2:(i,s,ko) for i,(s,a,b,ko,en) in enumerate(rows,1)}
    moments={120+x['start']+x['frames']//2:x['scene'] for x in tl}
    sheet=Image.new('RGB',(5*288,((len(tl)+4)//5)*180),'#10141c')
    pen=ImageDraw.Draw(sheet)
    canvas=Image.new('RGB',(1920,1080),'black')
    last=None
    black=[[],[]]; errors=[];blips=[];plate=[];static=[];jumps=[];count=0
    with av.open(str(paths[0])) as c,av.open(str(paths[1])) as b:
        streams=[c.streams.video[0],b.streams.video[0]]
        for v in streams:
            assert (v.width,v.height,v.frames,v.average_rate)==(1920,1080,proof['frames'],60)
            v.thread_type='FRAME';v.thread_count=3
        steps=[int(1/v.time_base/60) for v in streams]
        for n,(cf,bf) in enumerate(itertools.zip_longest(c.decode(streams[0]),b.decode(streams[1]))):
            assert cf and bf and cf.pts==steps[0]*n and bf.pts==steps[1]*n,(k,n)
            cy,by=luma(cf),luma(bf)
            u=cy[10:910:20,7::24].astype(np.int16);v=by[10:910:20,7::24].astype(np.int16)
            if u.max()<34:black[0].append(n)
            if v.max()<34:black[1].append(n)
            d=abs(u-v).mean()
            if d>5:errors.append((n,round(float(d),2)))
            if last is not None:
                ch=abs(last-v)
                if ch.max()<=2:static.append(n)
                if ch.mean()>60:jumps.append((n,round(float(ch.mean()),1)))
                if n>1 and ch.mean()>28 and abs(v-prev).mean()<3:blips.append(n-1)
            prev,last=last,v
            if n in capPoints:
                i,s,ko=capPoints[n]
                template=r.captions(canvas,ko)
                w=round(r.font(48).getlength(ko))
                x=960-w//2
                rect=(x-5,935,x+w+5,1006)
                expected=np.asarray(template.crop(rect).convert('L'),dtype=np.int16)
                a1,a2,a3,a4=rect
                def diff(y):
                    obs=y[a2:a4,a1:a3].astype(np.int16)
                    return round(float(abs(obs-(16+expected.astype(np.float32)*.859)).mean()),3)
                plate.append([i,s,n,diff(cy),diff(by)])
            if n in moments:
                s=moments[n]
                x,y=(s-1)%5*288,(s-1)//5*180
                sheet.paste(cf.reformat(width=288,height=162,format='rgb24').to_image(),(x,y))
                pen.text((x+5,y+162),f'{k}  /  {s:02}       {n//3600:02}:{(n//60)%60:02}',fill='#daf6ec')
            count+=1
    assert count==proof['frames'] and len(plate)==len(rows)
    still=[[x,y] for x,y in runs(static) if y-x>=120 and x>=120 and y<proof['frames']-600]
    sheet.save(target.with_suffix('.jpg'),quality=91,subsampling=0)
    save(target,dict(key=k,files=files,logic=sig,checked=now(),framesPerStream=count,pts='60/1',black=list(map(runs,black)),comparisonErrors=errors,oneFrame=blips,largeJumps=jumps,stills=still,cueMatch=plate))
    return k,count,len(plate),max(x[3] for x in plate),min(x[4] for x in plate),list(map(len,black)),len(errors),len(blips),len(still)
if __name__=='__main__':
    with hold('ue-review-decode-3'):
        (A/'frames').mkdir(exist_ok=True,parents=True)
        keys=sys.argv[1:] or sorted(ALL)
        with ProcessPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(check,k) for k in keys]
            for j in as_completed(jobs):print(now(),j.result(),flush=True)
