"""Real cut times for 113. One captured pose per distinct model instant in each spoken cue."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cue100 import pause
from flight106 import word_edges
import catalog_raw as raw
import lock113 as source
import narrate
import pond113
import ripple113 as score
from series import P,Q,read,sha,store


ROOT=Q/'113'
REPORT=P/'trials/113-raw-listening-v2.json'
GATE='136cf5ccad2596a6983d0f8276ca5a856917777602acc1f23db46778b40d99d0'
PLAN='2bcce7333a6d7bb1a3ed9d55d2b423bbb72aa69a20892c1488cab35fd4ed101a'
VOICE='df7856bfd02b93f267f0dd7f454108a0f8757ec2772582e46ab53f2603dd7e37'
# 60 fps. Half-open source slots and the lead in each uninterrupted insert.
CUTS={'G1':(52,235,4),'G2':(205,334,4),'G3':(102,359,4)}
# Each pair is a natural spoken onset and a physical model frame.
LAND={4:('뛰면',-18),6:('뛰어볼까요',0),14:('푹',0),20:('높이도',3),
      22:('더',4),23:('퍼져요',18),24:('번지고',48),25:('내디디면',24),
      26:('새',48),31:('뛰면',0),32:('약',45),33:('뛰면요',0),34:('멈춰볼게요',45),
      37:('늦출게요',9),38:('똑같은데',45),45:('올라오죠',54),
      46:('가파른',0),48:('꺼도',27),51:('뛰어도',0),52:('솟지만',45),54:('거예요',45)}
STEP=400


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def recordings():
    gate=source.pinned(REPORT,GATE)
    plan,h=narrate.locked(113)
    require(__debug__ and h==PLAN==gate['plan'] and gate['acceptedRaw'] and gate['listened']
            and not gate['holds'] and gate['voice']==VOICE==sha(narrate.proofpath(113,h)),'Review revised audio')
    v=narrate.verify(113,h)
    audit,words,parts,flags=raw.blind(113,gate,plan,v)
    raw.verify_copy(113,gate,v,parts)
    require(gate['flags']==flags and gate['reviewed']==list(range(1,55)),'Missing listening checks')
    obs=source.pinned(source.REVIEW,source.PIN)
    log=source.pinned(source.FIELD/'frames.json',obs['frames'])
    require(plan['visualStudy']==source.PIN and plan['fullFrameLog']==obs['frames'] and
            not log['sourceAudio'] and not obs['sourceAudio'] and log['source']==obs['source']
            and log['clock']['timeBase']==[1,15360],'Review original game capture')
    for k,slot in obs['slots'].items():
        s=plan['gameShots'][k]
        require(s['clip']==obs['clip'] and s['sha256']==obs['source'] and not s['sourceAudio']
                and s['cuts']==[source.cut(log['shots'][slot['window']],*slot['span'])],'Different footage')
    return plan,v,audit,words


def motion(i,n,edge,words):
    a,b=score.CLOCK[i]
    if a==b:
        return [a]*n,{}
    x=edge['start']
    y=min(n-1,max(x+b-a,edge['release']-1))
    points=[(x,a),(y,b)]
    change={}
    if i in LAND:
        match,event=LAND[i]
        hits=[w for w in words if w[1].strip('.,?!…')==match]
        require(len(hits)==1,(i,'Need a full word',words))
        index,_,frame,end=hits[0]
        require(x<frame<end<=edge['release'] and a<=event<=b,'Word or event order')
        change=dict(word=index,text=match,frame=frame,modelFrame=event,side='start')
        points=[(x,a),(frame,event)]
        if event<b:
            points.append((max(frame+b-event,y),b))
    frames=[a]*n
    for (u,left),(v,right) in zip(points,points[1:]):
        require(0<=u<v<n and v-u>=right-left>=0,(i,'Check motion window',points))
        for j in range(u,v+1):
            frames[j]=left+(j-u)*(right-left)//(v-u)
    frames[v:]=[b]*(n-v)
    require(frames==sorted(frames) and set(frames)==set(range(a,b+1)),'Missing native instant')
    return frames,change


def field(plan,name):
    cut,=plan['gameShots'][name]['cuts']
    a,b,_=CUTS[name]
    lo=cut['first']
    require(0<=lo<=a<b<=cut['stop'] and cut['timeBase']==[1,15360],'Outside signed trim')
    pts=cut['pts'][a-lo:b-lo]
    require(len(pts)==b-a and all(y-x==256 for x,y in zip(pts,pts[1:])),'Source PTS')
    return pts


def poses():
    # Preserve each exact pilot tick, including held shots. Missing instants
    # use the earliest 60 Hz score entry for that physical state.
    cache={(r['id'],r['frame']):r for r in pond113.pilot()}
    require(len(cache)==179,'Different pilot')
    for i,(a,b) in score.CLOCK.items():
        for f in range(a,b+1):
            if (i,f) not in cache:
                r=score.pose(i,((f-a)*score.FPS+b-a-1)//(b-a))
                require(r['frame']==f,'Unrepresented model frame')
                cache[i,f]=r
    return cache


def build(plan,v,audit,words):
    items=audit['items']
    table=poses()
    rows=[]
    cues=[]
    total=0
    source_pts={name:field(plan,name) for name in CUTS}
    offsets=dict.fromkeys(CUTS,0)
    for i,(line,take,check,raw_words) in enumerate(zip(plan['lines'],v['items'],items,words,strict=True),1):
        shot=line['shot']
        require(shot==take['shot'] and i==line['id']==take['id']==check['id'],'Wrong cue')
        follow=items[i] if i<len(items) else None
        n=(take['samples']+STEP-1)//STEP
        n+=pause(check,follow,n,not follow or plan['lines'][i]['shot']!=shot)
        lead=CUTS[shot][2] if shot in CUTS and not offsets[shot] else 0
        n+=lead
        # Hold the shot (never its frames) through the first return of the
        # visible surface at +230. Leave the rest of the voice untouched.
        if i==3:
            n+=22
        edges,parts=word_edges(raw_words,take['samples'],lead)
        require(lead<=edges['start']<=edges['end']<edges['release']<=n and (n-lead)*STEP>=take['samples'],'Clipped take')
        cue=dict(id=i,start=total,count=n,lead=lead,edges=edges,silence=n*STEP-take['samples'],
                 **{k:take[k]for k in ('shot','file','sha256','samples')})
        if shot in CUTS:
            j=offsets[shot]
            pts=source_pts[shot][j:j+n]
            require(len(pts)==n,'Short game section')
            cue.update(sourceOffset=j,sourcePts=pts,window=plan['gameShots'][shot]['cuts'][0]['window'],scale='1/15360',sourceAudio=False)
            offsets[shot]+=n
        else:
            require(shot=='D'+str(score.VIEWS[i]),'Basin shot')
            ticks,change=motion(i,n,edges,parts)
            indexes={}
            for t in sorted(set(ticks)):
                indexes[t]=len(rows)
                rows.append(table[i,t])
            cue.update(clockFrames=ticks,changes=change,views=[[shot,j,indexes[t]]for j,t in enumerate(ticks)])
        total+=n
        cues.append(cue)
    require(offsets=={'G1':183,'G2':129,'G3':257} and len(cues)==54,'Game timing')
    require(len({t for pts in source_pts.values() for t in pts})==569,'Overlap')
    require(cues[2]['sourcePts'][cues[2]['edges']['start']]==4904704,'Splash moved')
    require({x[2]for c in cues for x in c.get('views',())}==set(range(len(rows))),'Missing pose')
    require(len(rows)==len(table) and cues[47]['changes']['modelFrame']==score.SPRAY_OFF,'Spray switch')
    for i,f,mm in [(32,45,1.94),(36,45,3.87),(39,45,-.02),(45,54,1.41)]:
        r=rows[cues[i-1]['views'][-1][2]]
        require(r['frame']==f and round(r['panels'][0]['centreMm'],2)==mm,'Wrong height comparison')
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    job=dict(n=113,plan=PLAN,voice=VOICE,audit=sha(ROOT/('blind-'+VOICE[:20])/'audit.json'),
             gate=GATE,cues=cues,frames=total,gameFrames=569,engineFrames=total-569,nativeImages=len(rows),
             scoreSha=sha256(data).hexdigest(),uniqueGameFrames=569,fullFrameLog=plan['fullFrameLog'],
             implementation=sha(Path(__file__)),sourceAudio=False,samples=v['samples'],
             finalClearFrames=n-edges['release'],shortages=[])
    return job,rows,data


def path(job):
    return ROOT/('timing-'+VOICE[:20]+'-'+source.digest(job)[:12]+'.json')


if __name__=='__main__':
    job,rows,data=build(*recordings())
    if sys.argv[1:]==['--time',PLAN]:
        target=path(job)
        if not target.exists():
            store(target,job)
        require(read(target)==job,'Different timing')
        print(target,sha(target))
    elif sys.argv[1:]:
        raise SystemExit('Inspect first, then --time PLAN')
    print(job['frames'],len(rows),job['scoreSha'],job['finalClearFrames'])
