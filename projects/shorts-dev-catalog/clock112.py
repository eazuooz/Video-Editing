"""112 edit clock. Keep original samples, measured word edges, and the native camera journal."""
import json
from pathlib import Path
import sys

from cue100 import pause
from flight106 import word_edges
import flight112 as f
from flight112 import require,close
from series import P,Q,W,read,sha,store

STEP=400
# Each tuple places a specific camera state at a complete spoken word.
# No text-length estimate or partial word edges are used.
ANCHORS={
    15:(30,'캐','start'),18:(30,'캐','start'),23:(30,'칸에','stop'),
    24:(30,'바꿔볼게요','start'),26:(30,'조각이','start'),
    37:(30,'캐면','stop'),45:(10,'두','start'),46:(44,'순간','start'),
    47:(16,'5칸을','start'),48:(16,'빼면','start'),51:(20,'입히면','stop'),
    52:(46,'그대로죠','start'),55:(30,'셋만','start')}
# No retiming. The 30000/1001 Hz input is sampled on a 60 Hz output clock.
# Choose only a subset of the inspected mine floor. The first hole is at source index 128.
INSERTS={'G1':(55,104,4),'G2':(47,125,5),'G3':(0,77,5)}


def motion(i,count,edges,words):
    if i!=55 and i not in close.score.MOVING:
        return [30]*count,{}
    a=edges['start']
    b=max(edges['release']-1,a+60)
    points=[(a,0),(b,60)]
    changes={}
    if i in ANCHORS:
        tick,name,side=ANCHORS[i]
        matches=[w for w in words if w[1].strip('.,?!…')==name]
        require(len(matches)==1,(i,'Ambiguous word',name))
        word,_,start,end=matches[0]
        frame=start if side=='start' else end
        points.insert(1,(frame,tick))
        changes=dict(word=word,text=name,side=side,tick=tick,frame=frame)
    require(b<count,(i,'Insufficient pictures in the recorded take'))
    clock=[0]*count
    for (start,left),(stop,right) in zip(points,points[1:]):
        require(stop-start>=right-left>0,(i,'Insufficient room for all camera states',points))
        for pos in range(start,stop+1):
            clock[pos]=left+(pos-start)*(right-left)//(stop-start)
    clock[b:]=[60]*(count-b)
    require(sorted(set(clock))==list(range(61)) and clock==sorted(clock),'Skipped camera sample')
    if changes:
        require(clock.index(changes['tick'])==changes['frame'],'Timing drift')
    return clock,changes


def sequence(name,log):
    window,lo,hi=f.WINDOWS[name]
    start,length,_=INSERTS[name]
    require(lo<=start<start+length<=hi,'Game interval exceeds viewed range')
    pts=log['shots'][window]['pts'][start:start+length]
    require(len(pts)==length and all(b-a==1001 for a,b in zip(pts,pts[1:])),'Changed source PTS')
    count=(length*1001+250)//500
    # Map each output frame to its closest source frame start.
    result=[pts[min(length-1,(j*500+500)//1001)] for j in range(count)]
    require(list(dict.fromkeys(result))==pts and all(result.count(v)==2 for v in pts),
            'Unplanned CFR repeat, skip or replay')
    return result


def join(cues):
    c1,c2,c3=[cues[i-1] for i in (28,29,30)]
    pts=c1['sourcePts']+c2['sourcePts']+c3['sourcePts']
    hole=pts.index(19511492)
    before=c1['count']+c2['edges']['release']
    after=c1['count']+c2['count']+c3['edges']['start']
    require(pts[hole-1]==19510491 and max(pts)<19582563 and before<=hole<after,
            ('Check first hole against the intact question',before,hole,after))
    ridge=cues[1]['sourcePts'][cues[1]['edges']['start']]
    require(6255249+91*1001<=ridge<=6255249+113*1001,'Mountain outside the spoken question')
    return dict(holeFrame=c1['start']+hole,holePts=pts[hole],lastIntactPts=pts[hole-1],
                speechGap=[c1['start']+before,c1['start']+after],mountainPts=ridge)


def packets():
    plan,voice,audit,words,_,_=f.recording()
    log=f.game(plan)
    _,source,data,rows=f.capture_inputs()
    lookup={close.key(row):j for j,row in enumerate(rows)}
    counts={}
    offsets=dict.fromkeys(f.GAMES,0)
    footage={name:sequence(name,log) for name in f.GAMES}
    titles=[r['shot'] for r in plan['lines']]
    checks=audit['items']
    for i,take in enumerate(voice['items'],1):
        n=(take['samples']+STEP-1)//STEP
        after=checks[i] if i<len(checks) else None
        counts[i]=n+pause(checks[i-1],after,n,after is None or titles[i]!=titles[i-1])
    lead={}
    for name,ids in f.GAMES.items():
        lead[ids[0]]=INSERTS[name][2]
        counts[ids[0]]+=lead[ids[0]]
        excess=len(footage[name])-sum(counts[i] for i in ids)
        require(0<=excess<=8,(name,'Check native length',excess))
        counts[ids[-1]]+=excess
    cues=[]
    total=0
    for i,(take,r) in enumerate(zip(voice['items'],words,strict=True),1):
        shot=take['shot']
        n=counts[i]
        start=lead.get(i,0)
        edges,pieces=word_edges(r,take['samples'],start)
        require(start<=edges['start']<=edges['end']<edges['release']<=n,'Word outside scene')
        silence=n*STEP-take['samples']
        require(silence>=start*STEP,'Shortened WAV')
        cue=dict(id=i,start=total,count=n,lead=start,edges=edges,silence=silence,
                 **{k:take[k] for k in ('shot','file','sha256','samples')})
        if shot in f.GAMES:
            j=offsets[shot]
            require(i in f.GAMES[shot] and j+n<=len(footage[shot]),'Wrong clip')
            cue.update(sourceOffset=j,sourcePts=footage[shot][j:j+n],sourceAudio=False,scale='1/30000',
                       window=f.WINDOWS[shot][0])
            offsets[shot]+=n
        else:
            ticks,changes=motion(i,n,edges,pieces)
            cue.update(clockFrames=ticks,changes=changes,views=[[shot,j,lookup[i,t]] for j,t in enumerate(ticks)])
        cues.append(cue)
        total+=n
    require({k:len(v) for k,v in footage.items()}==offsets and
            {a[2] for c in cues for a in c.get('views',[])}==set(range(len(rows))),'Incomplete timeline')
    unique=len({p for seq in footage.values() for p in seq})
    games=sum(offsets.values())
    require(games==2*unique==612,'Wrong game speed or repeated excerpt')
    return dict(n=112,plan=f.PLAN,voice=f.VOICE,audit=f.AUDIT,frames=total,nativeImages=len(rows),
                gameFrames=games,uniqueGameFrames=unique,engineFrames=total-games,fullFrameLog=f.REPORT_SHA,
                scoreSha=f.digest(data),score='score-'+f.digest(data)[:20]+'.jsonl',cameraSource=f.digest(source),
                cues=cues,shortages=[],gameJoin=join(cues),finalClearFrames=counts[55]-cues[-1]['edges']['release'],
                implementation=sha(Path(__file__)),flight=sha(P/'flight112.py'))


def path(job):
    key=f.digest(json.dumps(job,sort_keys=True,allow_nan=False).encode())[:12]
    return f.ROOT/('timing-'+f.VOICE[:20]+'-'+key+'.json')


def make():
    job=packets()
    target=path(job)
    data=f.capture_inputs()[2]
    require(f.digest(data)==job['scoreSha'],'Changed score')
    close.take.pilot.write_once(W/job['score'],data)
    if not target.exists():
        store(target,job)
    require(read(target)==job,'Changed timeline')
    return target


if __name__=='__main__':
    if sys.argv[1:]==['--time',f.PLAN]:
        saved=make()
        print(saved,sha(saved))
    elif len(sys.argv)==1:
        job=packets()
        print(job['frames'],job['gameJoin'])
    else:
        raise SystemExit('No arguments to inspect. Use --time and the exact revised script hash to save.')
