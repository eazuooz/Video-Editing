"""Build the concertina timeline around complete words, switches and the maximum reach."""
import json
from pathlib import Path
import sys
from cue100 import pause
from flight106 import word_edges
import flight111 as f
from flight111 import require,score
from series import P,W,read,sha,store

STEP=400
# The measurements use the original 29.97 frames; the right hand is
# visible in the first and third cuts. G2 only explains the bellows.
INSERTS={'G1':(39,26,5),'G2':(91,37,6),'G3':(57,40,6)}
SWITCH={6:'줄이면',13:'바꾸면',29:'바꿔볼게요'}


def motion(i,count,edges,words):
    view,phase,indices=score.schedule()[i]
    last=len(indices)-1
    start=edges['start']
    stop=max(start+last,edges['release']-1)
    require(0<=start<=stop<count,(i,'Too few frames to show the full range'))
    if i in SWITCH:
        selected=[w for w in words if w[1].strip('.,?!…')==SWITCH[i]]
        require(last==1 and len(selected)==1,(i,'Check switch against audible word',words))
        word,text,frame,end=selected[0]
        require(start<frame<end<=edges['release'] and frame<count-1,'Switch at word onset')
        return [0]*frame+[1]*(count-frame),dict(word=word,text=SWITCH[i],side='start',tick=1,frame=frame)
    if not last:
        return [0]*count,{}
    changes={}
    # The motion turns at the spoken verb. Only the native samples between
    # these instants are stepped; audio and subtitle edges are immutable.
    landmarks={2:('줄어도',30),27:('팔꿈치만',0),37:('원이',60),
               40:('안으로',0),41:('펴도',30)}
    points=[(start,0),(stop,last)]
    if i in landmarks:
        name,tick=landmarks[i]
        matches=[w for w in words if w[1].strip('.,?!…')==name]
        require(len(matches)==1 and last==60,(i,'Check demonstration cue',words))
        word,_,frame,_=matches[0]
        changes=dict(word=word,text=name,side='start',tick=tick,frame=frame)
        if tick==0:
            points=[(frame,0),(max(stop,frame+last),last)]
        elif tick==last:
            points=[(start,0),(frame,tick)]
        else:
            points=[(start,0),(frame,tick),(max(stop,frame+last-tick),last)]
    ticks=[0]*count
    for (a,u),(b,v) in zip(points,points[1:]):
        require(0<=a<b<count and b-a>=v-u>0,(i,'Skipped pose',points))
        for j in range(a,b+1):
            ticks[j]=u+(j-a)*(v-u)//(b-a)
    ticks[b:]=[last]*(count-b)
    require(ticks==sorted(ticks) and set(ticks)==set(range(last+1)),'Skipped pose')
    return ticks,changes


def sequence(name,log):
    window,lo,hi=f.WINDOWS[name]
    start,length,_=INSERTS[name]
    require(lo<=start<start+length<=hi,'Game interval exceeds reviewed range')
    pts=log['shots'][window]['pts'][start:start+length]
    require(len(pts)==length and all(b-a==1001 for a,b in zip(pts,pts[1:])),'Changed source PTS')
    count=(length*1001+250)//500
    result=[pts[min(length-1,(j*500+500)//1001)] for j in range(count)]
    require(result==[v for p in pts for v in (p,p)],'Unplanned repeat, skip or replay')
    return result


def inspect(cues,rows):
    def poses(i):
        return [rows[index] for _,_,index in cues[i-1]['views']]
    a,b=poses(6),poses(29)
    require(abs(a[-1]['wristGap']-16)<1.e-5 and b[-1]['wristGap']<1.e-5
            and a[-1]['target']==b[-1]['target'],'Wrong instrument switch')
    rest=poses(38)
    require(all(r['group']=='slide' and r['index']==60 and r['width']==66
                and 5.68<r['wristGap']<5.70 for r in rest),'Gap closes too soon')
    require(rest[0]['target']==poses(39)[0]['target'] and poses(40)[-1]['wristGap']<1.e-5
            and all(v['wristGap']<1.e-5 for i in [41,43,44] for v in poses(i)),
            'Repaired rail no longer tracks')
    return dict(gapCm=rest[0]['wristGap'],span=[cues[37]['start'],cues[38]['start']],
                cutFrames={str(i):cues[i-1]['start']+cues[i-1]['changes']['frame'] for i in SWITCH})


def packets():
    plan,voice,audit,words,_,_=f.recording()
    log=f.game(plan)
    rows,data,_=f.capture_inputs(plan)
    lookup={}
    for j,row in enumerate(rows):
        lookup.setdefault(row['id'],[]).append(j)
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
            cue.update(clockFrames=ticks,changes=changes,views=[[shot,j,lookup[i][t]] for j,t in enumerate(ticks)])
        cues.append(cue)
        total+=n
    require({k:len(v) for k,v in footage.items()}==offsets and
            {a[2] for c in cues for a in c.get('views',[])}==set(range(len(rows))),'Incomplete timeline')
    unique=len({p for seq in footage.values() for p in seq})
    games=sum(offsets.values())
    require(games==2*unique==206,'Wrong game speed or repeated excerpt')
    return dict(n=111,plan=f.PLAN,voice=f.VOICE,audit=f.AUDIT,frames=total,nativeImages=len(rows),
                gameFrames=games,uniqueGameFrames=unique,engineFrames=total-games,fullFrameLog=f.REPORT_SHA,
                scoreSha=f.digest(data),score='score-'+f.digest(data)[:20]+'.jsonl',cameraSource=f.CAMERA,
                cues=cues,shortages=[],wrist=inspect(cues,rows),finalClearFrames=counts[44]-cues[-1]['edges']['release'],
                implementation=sha(Path(__file__)),flight=sha(P/'flight111.py'))


def path(job):
    key=f.digest(json.dumps(job,sort_keys=True,allow_nan=False).encode())[:12]
    return f.ROOT/('timing-'+f.VOICE[:20]+'-'+key+'.json')


def make():
    job=packets()
    target=path(job)
    data=f.capture_inputs(read(P/'plans/111.json'))[1]
    require(f.digest(data)==job['scoreSha'],'Changed score')
    score.pilot.write_once(W/job['score'],data)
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
        print(job['frames'],job['wrist'])
    else:
        raise SystemExit('No arguments to inspect. Use --time and the exact revised script hash to save.')
