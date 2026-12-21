"""Tie the 113 wave-tank trial and observed water windows to the bilingual lesson."""
from hashlib import sha256
from pathlib import Path
import json

import decisions
import pilot113_v2 as pilot
import tide113 as tide
from series import A, P, Q, R, W, read, sha


ROOT=Q/'113'
DEST=A/'113'
START=ROOT/'voice-start-1.json'
PLAN=P/'plans/113.json'
TRIAL=P/'trials/113.json'
BRIDGE=ROOT/'pilot.json'
REVIEW=P/'trials/113-water-observation-v2.json'
PIN='28bccb4b4d15b5e6e062bf12f0405641a0cb3a86f166835c6c14636de13871ea'
DRAFT=P/'drafts/113-pilot.json'
ARCHIVE=P/'drafts/113-preflight.json'
PROOF=ROOT/'basin113-v2-d7abb4f22109fe1c-check.json'
FIELD=ROOT/('tide-'+sha(P/'tide113.py')[:16])


def serialized(doc):
    return (json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')


def digest(doc):
    return sha256(serialized(doc)).hexdigest()


def pinned(path,key):
    data=path.read_bytes()
    if path.resolve()!=path or sha256(data).hexdigest()!=key:
        raise ValueError('Check '+path.name)
    return json.loads(data)


def camera(doc):
    study=pinned(P/'trials/113-basin-observation-v2.json',doc['basin'])
    b=pinned(PROOF,study['proof'])
    key,cfg,_,_=pilot.prepare()
    path=W/(pilot.PREFIX+key)
    assert Path(b['capture'])==path and cfg==b['inputs'] and study['visualReview'] and not b['flags']
    assert cfg['plan']==study['draft']==sha(DRAFT) and cfg['study']==study['study']==sha(P/'trials/113-lead.json')
    assert cfg['driver']==study['driver'] and study['story']==doc['story']
    assert all(sha(R/k)==v for k,v in cfg['assets'].items())
    assert all(sha(pilot.editor/k)==v for k,v in cfg['unity'].items())
    assert all(sha(path/k)==v for k,v in b['frames'].items()) and sha(path/'trace.jsonl')==b['trace']
    assert sha(path/'axis.csv')==b['axisHash'] and sha(path/'geometry.csv')==b['geometry']
    assert len(b['sheets'])==21 and all(sha(ROOT/name)==v for name,v in b['sheets'].items())
    assert len(b['checks'])==len(b['frames'])==cfg['count']==179
    for row,check in zip(pilot.ref.pilot(),b['checks'],strict=True):
        assert all(row[k]==check[k] for k in ('id','frame','tick','view'))
        assert len(row['panels'])==len(check['panels'])
    for i,t,h in [(91,45,1.94),(102,45,3.87),(118,45,-.02),(130,54,1.41)]:
        check=b['checks'][i]
        assert check['frame']==t and round(check['panels'][0]['heights'][0],2)==h
    return b,study


def cut(item,a,b):
    pts=item['pts']
    tide.require(0<=a<b<=len(pts) and b-a>=12,'Range')
    ticks=pts[a:b]
    tide.require(ticks==list(range(ticks[0],ticks[0]+(b-a)*256,256)),'Clock')
    tide.require(len(set(item['fullFrameHashes'][a:b]))==b-a,'Repeated source')
    return dict(window=item['shot'],first=a,stop=b,viewport=item['viewport'],pts=ticks,timeBase=[1,15360],
                frames=b-a,start=ticks[0]/15360,end=(ticks[-1]+256)/15360)


def footage(doc,lines):
    log=pinned(FIELD/'frames.json',doc['frames'])
    e,items=tide.inputs()
    assert log['driver']==sha(P/'tide113.py') and log['survey']==tide.PIN
    assert e['localReviewOnly'] and sha(tide.SOURCE/e['name'])==e['sha256']==doc['source']==log['source']
    assert e['id']==doc['clip']==tide.CLIP and all(e[k]==v for k,v in doc['credit'].items())
    assert log['clock']['timeBase']==[1,15360] and not log['sourceAudio'] and e['muted']
    cuts={k:tide.field.window(v,log['clock'],[]) for k,v in items.items()}
    tide.field.verify(FIELD,{'clock':log['clock']},cuts)
    shots={}
    previous=0
    for k in ('G1','G2','G3'):
        slot=doc['slots'][k]
        assert slot['cues']==[l['id'] for l in lines if l['shot']==k]
        c=cut(log['shots'][slot['window']],*slot['span'])
        assert previous<c['start']<c['end']
        previous=c['end']
        shots[k]=dict(clip=tide.CLIP,sha256=doc['source'],start=c['start'],end=c['end'],
                      frames=c['frames'],cuts=[c],observation=slot['note'],confirmed=True,
                      localScopeChecked=True,sourceAudio=False,publicApproval=False)
    return shots,log


def documents(review_sha):
    if not __debug__ or review_sha!=PIN:
        raise ValueError('Review 113 sources')
    doc=pinned(REVIEW,PIN)
    assert doc['gameObserved'] and doc['localReviewOnly']
    assert not any(doc[k] for k in ('sourceAudio','uploaded','publicUseConfirmed','humanApproved'))
    raw,study=camera(doc)
    cfg=raw['inputs']
    plan=pinned(DRAFT,study['draft'])
    script=pinned(P/'drafts/113-story-v1.json',doc['story'])
    lead=pinned(P/'trials/113-lead.json',study['study'])
    assert lead['code']=='B63' and lead['fullAudioReviewedByAssistant']
    assert all(sha(Path(k))==h for k,h in lead['hashes'].items())
    assert all(sha(P/k)==h for k,h in script['inputs'].items())
    assert len(script['referenceMap'])==len(plan['refmap']['B63'])==8
    for k in ('lines','title','titleEn','header','short','breaks','questions','experiments'):
        plan[k]=script[k]
    assert len(plan['lines'])==54
    for i,(ko,en) in doc['dialogue'].items():
        row=plan['lines'][int(i)-1]
        assert row['id']==int(i) and row['shot'] in ('G1','D1','G2','G3') and len(en)<=35
        row.update(ko=ko,en=en)
    plan['questions'].update(doc['questions'])
    shots,log=footage(doc,plan['lines'])
    target=dict(path=PROOF.name,sha256=study['proof'])
    experiments={}
    for demo in plan['experiments']:
        k=demo['shot']
        note=study['notes'][k]
        demo.update(pilot=note,result=note,engineVersion=cfg['engine']['version'],recording=cfg['entry'],
                    settings='정면과 위에서 본 수면, 60 Hz 계산, 179개 시험 자세. 눈금 수치는 mm.')
        experiments[k]=dict(engine='Unity',observation=note,matchesExplanation=True,capture=target,diagnostics=target)
    del plan['gameCandidates']
    plan.update(clip=tide.CLIP,status='locked',scriptLocked=True,selected=True,approvedForNarration=True,
                visualStudy=PIN,story=doc['story'],priorPlanSha=study['draft'],trialComplete=True,
                referenceStudy=study['study'],credit=doc['credit'],gameShots=shots,sourceSlots=doc['slots'],
                notes=doc['notes'],constraints=[study['guide']]+script['syncNotes'][1:]+doc['constraints'],
                fullFrameLog=doc['frames'],sourceAudio=False,humanApproved=False,localReviewOnly=True,
                publicUseConfirmed=False,uploaded=False)
    env=decisions.inventory()
    assert cfg['engine']==env['Unity'] and all(x['inputsFound'] and x['engine']=='Unity'
            for x in decisions.check(113,plan,env))
    bridge=dict(planSha=digest(plan),originalPilotPlan=study['draft'],experiments=experiments)
    samples={f"{r['serial']:05}.png":f"D{r['view']} · {r['frame']}/60" for r in raw['checks']
             if r['serial'] in (25,35,52,71,91,102,118,130,145,173,176)}
    extra=[dict(path=FIELD.name+'/'+s['detail'],title=k,sha256=s['detailSha'])
           for k,c in doc['slots'].items() for s in [log['shots'][c['window']]]]
    trial=dict(n=113,plan=study['draft'],lockedPlan=bridge['planSha'],pilotSha=digest(bridge),
               review=PIN,proof=PROOF.name,sha256=study['proof'],samples=samples,extra=extra,
               observation='같은 점에서 잰 높이가 혼자 1.94 mm, 동시에 둘이 3.87 mm였다. 한쪽을 0.15초 늦추면 그 순간에는 거의 0 mm였다.',
               remaining='녹음과 발화에 맞춘 촬영, 편집 및 검수가 남아 있다.',localOnly=True,humanApproved=False,fullFilm=False)
    return {BRIDGE:bridge,TRIAL:trial,PLAN:plan}


def lock(review_sha,expected_plan):
    import dashboard
    import narrate
    assert read(START)['plan']==expected_plan and read(START)['n']==113
    assert set(DEST.iterdir())=={DEST/'profile.json'} and set(ROOT.glob('voice*'))=={START}
    docs=documents(review_sha)
    assert digest(docs[PLAN])==expected_plan
    output={ARCHIVE:DRAFT.read_bytes(),**{p:serialized(v) for p,v in docs.items()}}
    assert sha256(output[ARCHIVE]).hexdigest()==docs[TRIAL]['plan']
    for p,raw in output.items():
        if p.resolve()!=p or p.exists():
            raise FileExistsError(p)
    for p,raw in output.items():
        with p.open('xb') as f:
            f.write(raw)
        assert p.read_bytes()==raw
    plan,key=narrate.locked(113)
    assert key==expected_plan and dashboard.samples(dict(draft=plan,sha256=key))
    return key
