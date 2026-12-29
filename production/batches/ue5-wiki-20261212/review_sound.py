"""Check the actual final audio of every cue, not the project sound meter alone."""
from review_frames import *
import math
import soundfile as sf
import course_check

RATE=12000
STEP=RATE//60
def pcm(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-vn','-ac','1','-ar',str(RATE),'-f','f32le','-'],creationflags=CREATE),np.float32)
def aac(path):
    digest=hashlib.sha256()
    with av.open(str(path)) as m:
        a=m.streams.audio[0]
        assert a.codec_context.name=='aac' and a.rate==48000 and a.channels==2
        for p in m.demux(a):
            digest.update(bytes(p))
    return digest.hexdigest()
def db(v):return round(20*math.log10(max(float(v),1e-8)),2)
def power(x):return db(np.mean(x*x)**.5)
def agree(x,y):
    return round(float((x*y).sum(dtype=np.float64)/(max((x*x).sum(dtype=np.float64)*(y*y).sum(dtype=np.float64),1.e-15)**.5)),6)
def audit(k):
    p,tl,rows=plan_for(k)
    path=OUT/k/(k+'.captioned.mp4')
    clean=OUT/k/(k+'.clean.mp4')
    src=dest(k)/path.name
    asr=read(dest(k)/'asr.json')
    sig=[sha(path),sha(clean),sha(src),sha(dest(k)/'asr.json'),sha(dest(k)/'timeline.json'),sha(Path(__file__))]
    assert sig[:2]==[p['files'][v.name]['sha256'] for v in (path,clean)]
    assert sig[2]==asr['sourceSha256']==p['lessonSource'][path.name]
    target=A/'sound'/(k+'.json')
    if target.exists() and read(target)['signature']==sig:return k,'cached'
    enc=aac(path)
    assert enc==aac(clean)
    x=pcm(path);y=pcm(src)
    last=p['frames']-600
    assert len(x)>=p['frames']*STEP and len(y)>=(last-120)*STEP
    diff=[]
    for i,(s,a,b,ko,en) in enumerate(rows,1):
        xx=x[a*STEP:b*STEP]; yy=y[(a-120)*STEP:(b-120)*STEP]
        diff.append([i,s,a,agree(xx,yy),power(xx),db(np.max(abs(xx)))])
    matches=[];snips=[]
    for t,w in zip(tl,asr['items'],strict=True):
        assert w['scene']==t['scene']
        a=(t['start']+120)*STEP;b=a+t['frames']*STEP
        block=x[a:b]
        nz=np.flatnonzero(abs(block)>.018)
        assert len(nz)>0,(k,t['scene'])
        first,end=round(nz[0]/RATE,3),round((len(block)-1-nz[-1])/RATE,3)
        matches.append(dict(scene=t['scene'],match=round(course_check.rate(k,w),3),first=first,end=end,rms=power(block)))
    pick=min(matches,key=lambda m:m['match'])['scene']
    for n in dict.fromkeys([pick,len(tl)]):
        t=tl[n-1]
        a=(120+t['start'])*STEP
        snips.extend([x[a:a+min(t['frames'],720)*STEP],np.zeros(RATE//3,np.float32)])
    target.parent.mkdir(exist_ok=True,parents=True)
    sf.write(target.with_suffix('.wav'),np.concatenate(snips),RATE)
    intro=db(abs(x[:int(1.95*RATE)]).max());tail=db(abs(x[last*STEP+RATE//20:]).max())
    report=dict(key=k,checked=now(),signature=sig,identicalAudioPayload=enc,model=asr['model'],matchedSource=asr['sourceSha256'],
                samples=len(x),sampleRate=RATE,introPeak=intro,endingPeak=tail,perCue=diff,perScene=matches,excerptScenes=[pick,len(tl)],
                minMatch=min(x[3] for x in diff),quietest=min(x[4] for x in diff),maxPause=max(x['first']+y['end'] for x,y in zip(matches[1:],matches)))
    save(target,report)
    return k,report['minMatch'],report['quietest'],report['maxPause'],pick,intro,tail
if __name__=='__main__':
    with hold('ue-review-sound-3'):
        for k in sys.argv[1:] or sorted(ALL):
            print(now(),audit(k),flush=True)
