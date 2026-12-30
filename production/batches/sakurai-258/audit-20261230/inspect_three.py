"""Three separate checks on a review cut. Flags are candidates for inspection, not verdicts."""
from collect import base, batch, state, load, save, proxy
from pathlib import Path
import subprocess as sp
import traceback, sys, time, re, hashlib
import numpy as np
import av

rate=6
def stamp(t):
    h,m,sec,ms=map(int,re.split('[:,.]',t))
    return 3600*h+60*m+sec+ms/1000

def srt(row,key):
    if not row.get(key) or not Path(row[key]).is_file():return [],None
    p=Path(row[key])
    content=p.read_bytes()
    blocks=re.split(r'\n\s*\n',content.decode('utf-8-sig').strip().replace('\r',''))
    table=[]
    for part in blocks:
        n,interval,*lines=part.splitlines()
        a,b=interval.split(' --> ')
        table.append((stamp(a),stamp(b.split()[0]),'\n'.join(lines),int(n)))
    return table,hashlib.sha256(content).hexdigest()

def runs(mask,minimum,hz=rate):
    changes=np.diff(np.r_[0,mask.astype(np.int8),0])
    return [[round(i/hz,3),round(j/hz,3)] for i,j in zip(np.flatnonzero(changes>0).tolist(),np.flatnonzero(changes<0).tolist()) if j-i>=minimum]

def picture(file,raw):
    # Every packet, including B-frames, is compared in presentation order.
    with av.open(str(file)) as media:
        v=media.streams.video[0];a=media.streams.audio[0]
        fps=float(v.average_rate)
        pts=[p.pts for p in media.demux(v) if p.pts is not None and p.size]
        times=np.sort(pts)*float(v.time_base)
        out=dict(width=v.width,height=v.height,fps=round(fps,4),packets=len(times),frames=v.frames,
                 rate=a.rate,channels=a.channels,duration=round(float(v.duration*v.time_base),4),
                 audioSeconds=round(float(a.duration*a.time_base),4),
                 timingErrors=int((np.abs(np.diff(times)*fps-1)>.03).sum()),start=round(float(times[0]),4))
    # Limited-range Y plane. Ignore the letterbox and caption bar for action tests.
    y=raw[:,:216]
    block=y[:,22:173:2,20:-20:2]
    thumb=block[:,::2,::2]
    shifts=np.r_[0,np.abs(np.diff(thumb.astype('int16'),axis=0)).mean((1,2))]
    span=np.arange(len(y))/rate
    live=(span>=2.3)&(span<out['duration']-10.2)
    flat=(block.max((1,2)).astype(int)-block.min((1,2))<13)
    dark=(block<31).mean((1,2))>.995
    out.update(samples=len(y),dark=runs(dark&live,3),blank=runs(flat&live,3),
               still=runs((shifts<.16)&live,rate*5),
               allBlack=runs((y[:,::5,::5]<30).mean((1,2))>.998,3),
               maxStep=round(float(shifts.max()),3))
    return out,shifts

def audio(file,ko):
    # Retain channel-level peak and loudness before downmixing for the cue checks.
    cmd=['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-threads','1','-filter_threads','1','-i',str(file),'-map','0:a:0','-vn','-af','ebur128=peak=sample','-ar','12000','-ac','1','-f','f32le','-']
    ret=sp.run(cmd,capture_output=True,check=True,creationflags=sp.BELOW_NORMAL_PRIORITY_CLASS)
    summary=ret.stderr.decode('utf8',errors='replace').split('Summary:')[-1]
    def num(key):return float(re.search(key+r':\s+([-.\d]+)',summary)[1])
    wave=np.frombuffer(ret.stdout,'<f4')
    assert len(wave)>12000 and np.isfinite(wave).all()
    power=np.square(wave[:len(wave)//600*600].reshape(-1,600)).mean(1)
    levels=10*np.log10(power+1e-12)
    cue_db=[];speaking=np.zeros_like(levels,dtype=bool)
    for start,end,text,n in ko:
        l,r=round(start*20),round(end*20)
        vals=power[l:r]
        if len(vals)==0:continue
        speaking[l:r]=True
        cue_db.append([round(float(10*np.log10(vals.mean()+1e-12)),2),start,n])
    under=np.zeros_like(speaking)
    under[40:-200]=True
    gaps=(~speaking)&under
    def quantiles(values):
        return np.percentile(values,[5,50,95]).round(2).tolist() if len(values) else []
    part=sorted(cue_db)
    median=float(np.median([v[0] for v in part])) if part else 0
    return dict(lufs=num('I'),peak=num('Peak'),lra=num('LRA'),samples=len(wave),cueQuantiles=quantiles([x[0] for x in part]),
                low=[x for x in part if x[0]<min(-25,median-7)],hot=[x for x in part if x[0]>max(-11,median+6)],
                silent=runs((levels<-59)&under,22,20),quietOnCue=runs((levels<-46)&speaking,14,20),
                activeMedian=quantiles(levels[speaking]),betweenMedian=quantiles(levels[gaps]))

def subtitles(row,ko,en,hashes,seconds):
    issues=[];hurry=[];widths=[]
    for lang,track in [('ko',ko),('en',en)]:
        if not track:continue
        actual=hashes[lang]
        expected=row.get('hashes',{}).get(Path(row[lang]).name)
        if expected and expected!=actual:issues.append([0,lang,'digest'])
        prev=0
        for i,(a,b,txt,n) in enumerate(track,1):
            if n!=i or a+0.001<prev or a>=b or b>seconds+.060 or not txt.strip() or '\ufffd' in txt:
                issues.append([a,lang,'order/interval/text',n])
            prev=b
            count=len(re.sub(r'\s','',txt))
            cps=count/max(b-a,.01)
            longest=max([len(l) for l in txt.splitlines()] or [0])
            if (cps>(11 if lang=='ko' else 23) and count>=6) or b-a<.6:
                hurry.append([a,lang,n,round(cps,1),round(b-a,2)])
            if longest>(27 if lang=='ko' else 52) or txt.count('\n')>=2:
                widths.append([a,lang,n,longest])
    if ko and en:
        if len(ko)!=len(en):issues.append([0,'ko/en','different length'])
        for left,right in zip(ko,en):
            if left[:2]!=right[:2]:issues.append([left[0],'ko/en','offset',left[3]])
    return dict(ko=len(ko),en=len(en),hashes=hashes,issues=issues,hurry=hurry,widths=widths)

def story(row,raw,shifts,ko,en):
    c=row['code'];differences=[];coverage=[]
    if 'draft' in row:
        draft=Path(row['draft'])
        clock=load(batch/state["delivered"][c]['folder']/'clock/clock.json')
        script=load(draft/'narration.json')
        sc=clock['scenes'];cue=clock['cues']
        anchors=[(p['startFrame']/60,p['endFrameExclusive']/60,n['title']) for p,n in zip(sc,script['scenes'],strict=True)]
        for part,n in zip(sc,script['scenes'],strict=True):
            assert part['id']==n['id']
            val=part.get('alignment',{}).get('matchingCharacterCoverage')
            if val is not None:coverage.append([round(val,3),part['id']])
        for ref,k,e in zip(cue,ko,en,strict=True):
            if (ref['startFrame'],ref['endFrameExclusive'])!=(round(k[0]*60),round(k[1]*60)) or any(''.join(t[2].split())!=''.join(ref[lang].split()) for t,lang in ((k,'ko'),(e,'en'))):
                differences.append([k[0],k[3]])
    elif 'chapters' in row:
        chapters=row['chapters']
        anchors=[(x['at'],chapters[i+1]['at'] if i+1<len(chapters) else len(raw)/rate-10,x["title"]) for i,x in enumerate(chapters)]
    else:
        anchors=[(a,b,t) for a,b,t,n in ko] or [(x,min(x+12,len(raw)/rate),'') for x in range(0,int(len(raw)/rate),12)]
    # Compare every scene with what is visible midway and across its boundaries.
    scenes=[];unmoved=[];cue_bar=[]
    for i,(a,b,label) in enumerate(anchors):
        x=max(0,round(a*rate));y=max(x+1,round(b*rate))
        diff=shifts[x+1:y]
        if not len(diff):continue
        q=round(float(np.percentile(diff,90)),3)
        scenes.append([round(a,2),round(b,2),q])
        if q<.25 and b-a>5:unmoved.append([round(a,2),i+1,label])
    if ko:
        cr=raw[:,:216]
        for a,b,txt,n in ko:
            idx=min(len(cr)-1,int((a+b)*rate/2))
            roi=cr[idx,180:210,48:336]
            area=(roi>213)
            cue_bar.append(round(float(area.mean()),4))
    return dict(scenes=scenes,lowMotion=unmoved,mismatch=differences,minAlignment=min(coverage) if coverage else None,
                bar=cue_bar,chapters=len(anchors))

def inspect(row):
    code=row['code']
    dest=base/'analysis'/(code+'.json')
    log=load(base/'decoded'/(code+'.json'))
    source=base/'copied'/(code+'.mp4')
    ko,kh=srt(row,'ko');en,eh=srt(row,'en')
    if dest.exists():
        old=load(dest)
        if old.get('sha')==log["sha"] and old['captions']['hashes']==dict(ko=kh,en=eh):return
    pixels=np.memmap(proxy/(code+'.nv12'),mode='r',dtype=np.uint8,shape=(log['samples'],324,384))
    v,shifts=picture(source,pixels)
    a=audio(source,ko)
    s=subtitles(row,ko,en,dict(ko=kh,en=eh),v["duration"])
    t=story(row,pixels,shifts,ko,en)
    result=dict(code=code,sha=log['sha'],picture=v,audio=a,captions=s,story=t)
    save(dest,result)
    print(code,v['packets'],v['samples'],a['lufs'],s['ko'],t['chapters'],flush=True)

def scan(file):
    rows=load(base/file)
    failed=[]
    remaining={r['code']:r for r in rows if r.get('file')}
    start=time.monotonic()
    while remaining:
        for code,row in list(remaining.items()):
            if (base/'errors'/(code+'.txt')).exists():failed.append(code);remaining.pop(code);continue
            if not (base/'decoded'/(code+'.json')).is_file():continue
            try:inspect(row)
            except Exception:
                failed.append(code)
                err=traceback.format_exc()
                (base/'errors'/(code+'-inspect.txt')).write_text(err,encoding='utf8')
                print(code,err,flush=True)
            remaining.pop(code)
        if remaining:
            if time.monotonic()-start>5400:raise TimeoutError(list(remaining))
            time.sleep(3)
    if failed:raise RuntimeError(failed)

if __name__=='__main__':
    scan(sys.argv[1] if len(sys.argv)>1 else 'core.json')
