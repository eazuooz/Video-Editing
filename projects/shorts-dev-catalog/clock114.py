"""Map untouched 114 recording samples to full words, real source PTS and the upright tank."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cue100 import pause
from flight106 import word_edges
import catalog_raw as raw
import lock114 as source
import narrate
import pilot114
import score114 as score
from series import P, Q, W, read, sha


ROOT=Q/'114'
REPORT=P/'trials/114-raw-listening-v2.json'
GATE='0e6923e11dfe49859753071cda5f3cf2575953a54a847d027c99fdba0a7fc565'
PLAN='358b78b1be02823d05d838d15860c0f98c6b97d70b311e1e6c95472ca9b52fae'
VOICE='efe73e7d8f56f81754ccc946af05075b9df1df624800622dd6c375d9f018dd16'
CUTS={'G1':(24,100,4),'G2':(9,93,5)}
# The time of contact is pinned to a spoken word, never an interpolated character.
LAND={5:('불이',60),9:('4칸',60),17:('위로',30),24:('한',60),25:('3',60),
      28:('아래예요',60),31:('만나요',60),33:('불이',60),36:('수면에서',60),
      37:('빛나요',60),43:('켜진',60),45:('켜져요',60),46:('지났을',30),47:('닿았을',60)}
STEP=400
require=source.require


def recordings():
    gate=source.pinned(REPORT,GATE)
    plan,h=narrate.locked(114)
    require(__debug__ and h==PLAN==gate['plan'] and gate['acceptedRaw'] and gate['listened']
            and not gate['holds'] and gate['voice']==VOICE==sha(narrate.proofpath(114,h)),'Review revised audio')
    v=narrate.verify(114,h)
    audit,words,parts,flags=raw.blind(114,gate,plan,v)
    raw.verify_copy(114,gate,v,parts)
    require(gate['flags']==flags and gate['reviewed']==list(range(1,48)),'Missing listening checks')
    obs=source.pinned(source.REVIEW,source.REVIEW_SHA)
    require(plan['gameShots']==source.footage(obs)[0] and plan['visualStudy']==source.REVIEW_SHA,'Game selection')
    return plan,v,audit,words


def motion(i,n,edge,words):
    a,b=score.TIMES[i]
    if a==b and i!=30:
        return [30]*n,{}
    x=edge['start']
    y=min(n-1,max(x+60,edge['end']))
    points=[(x,0),(y,60)]
    change={}
    if i in LAND:
        match,tick=LAND[i]
        hits=[r for r in words if r[1].strip('.,?!…')==match]
        if i==24:
            # The first 한 names the one cell. The second names the whole time step.
            require(len(hits)==2 and hits[0][2]==32 and hits[1][2]==70,'Air cell and step')
            hits=hits[1:]
        require(len(hits)==1,(i,'Need a full word',words))
        index,_,frame,end=hits[0]
        require(x<frame<end<=edge['release'],'Word order')
        change=dict(word=index,text=match,frame=frame,tick=tick,side='start')
        points=[(x,0),(frame,tick)]
        if tick<60:
            points.append((max(frame+60-tick,y),60))
    ticks=[0]*n
    for (u,left),(v,right) in zip(points,points[1:]):
        require(0<=u<v<n and v-u>=right-left>0,(i,'Check motion window',points))
        for j in range(u,v+1):
            ticks[j]=left+(j-u)*(right-left)//(v-u)
    ticks[v:]=[60]*(n-v)
    require(ticks==sorted(ticks) and set(ticks)==set(range(61)),'Missing native pose')
    return ticks,change


def field(plan,name):
    cut,=plan['gameShots'][name]['cuts']
    a,b,lead=CUTS[name]
    lo=cut['first']
    require(0<=lo<=a<b<=cut['stop'] and cut['timeBase']==[1,90000],'Outside signed trim')
    pts=cut['pts'][a-lo:b-lo]
    require(len(pts)==b-a and all(y-x==3003 for x,y in zip(pts,pts[1:])),'Source PTS')
    require((len(pts)*6006+1500)//3000==2*len(pts),'Check speed')
    ring={row['index']:row['pts'] for row in cut['ring']}
    require(all(a<=j<b and pts[j-a]==t for j,t in ring.items()),'Lost tracking or wrong clock')
    return [p for p in pts for _ in (0,1)]


def build(plan,v,audit,words):
    items=audit['items']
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
        edges,parts=word_edges(raw_words,take['samples'],lead)
        require(lead<=edges['start']<=edges['end']<edges['release']<=n and (n-lead)*STEP>=take['samples'],'Clipped take')
        cue=dict(id=i,start=total,count=n,lead=lead,edges=edges,silence=n*STEP-take['samples'],
                 **{k:take[k]for k in ('shot','file','sha256','samples')})
        if shot in CUTS:
            j=offsets[shot]
            pts=source_pts[shot][j:j+n]
            require(len(pts)==n,'Short game section')
            cue.update(sourceOffset=j,sourcePts=pts,window=shot,scale='1/90000',sourceAudio=False)
            offsets[shot]+=n
        else:
            require(shot=='D'+str(score.VIEWS[i]),'Tank shot')
            ticks,change=motion(i,n,edges,parts)
            indexes={}
            for t in sorted(set(ticks)):
                indexes[t]=len(rows)
                rows.append(score.pose(i,t))
            cue.update(clockFrames=ticks,changes=change,views=[[shot,j,indexes[t]]for j,t in enumerate(ticks)])
        total+=n
        cues.append(cue)
    require(offsets=={'G1':152,'G2':168} and len(cues)==47,'Game timing')
    require(len({t for pts in source_pts.values() for t in pts})==160,'Overlap')
    require({x[2]for c in cues for x in c.get('views',())}==set(range(len(rows))),'Missing pose')
    for i,shown,centre,lit in [(5,1,2,1),(6,1,2,1),(25,.75,.75,0),(27,1.75,1.75,0),(28,2.75,2.75,0),
                                (31,2,2,1),(34,1,1,0),(43,1,2,1),(45,2,2,1),(47,2,2,1)]:
        q=score.state(rows[cues[i-1]['views'][-1][2]])
        require((q['picture'],q['centre'],q['score'])==(shown,centre,lit),(i,'State',q))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    job=dict(n=114,plan=PLAN,voice=VOICE,audit=sha(ROOT/('blind-'+VOICE[:20])/'audit.json'),
             gate=GATE,cues=cues,frames=total,gameFrames=320,engineFrames=total-320,nativeImages=len(rows),
             scoreSha=sha256(data).hexdigest(),uniqueGameFrames=160,fullFrameLog=plan['fullFrameLog'],
             implementation=sha(Path(__file__)),sourceAudio=False,samples=v['samples'],
             finalClearFrames=n-edges['release'],shortages=[])
    return job,rows,data


def path(job):
    return ROOT/('timing-'+VOICE[:20]+'-'+source.digest(job)[:12]+'.json')


if __name__=='__main__':
    job,rows,data=build(*recordings())
    if sys.argv[1:]==['--time',PLAN]:
        pilot114.record(path(job),job)
        print(path(job),sha(path(job)))
    elif sys.argv[1:]:
        raise SystemExit('Inspect first, then --time PLAN')
    print(job['frames'],len(rows),job['scoreSha'],job['finalClearFrames'])
