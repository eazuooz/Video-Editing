"""Bind the reviewed single-view CS2 footage to the original two-clock experiment."""
import hashlib
import json
from pathlib import Path
import sys

import decisions
import pilot130 as pilot
import voice130 as voice
import continue_corners130 as recovery
import corners130 as field
from corners130 import require
from series import D,P,Q,R,W,read,sha,disk

REVISION=P/'drafts/130-lesson-v2.json'
LESSON='0b851bc8ec4782a364e86685122724c7654168bffda2faef331df5864ed9a4b4'
SELECTION=P/'trials/130-visual-review.json'
PREVIOUS=P/'drafts/130-preflight.json'
FRAMES=recovery.DEST/'frames.json'
PROOF=voice.RAW

def data(document):
    return (json.dumps(document,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()

def signature(document):
    return hashlib.sha256(data(document)).hexdigest()

def experiment():
    disk()
    field.inputs()
    voice.scope()
    require(sha(REVISION)==LESSON,'New lesson needs review')
    revision=read(REVISION)
    require(revision['draftSha']==field.PIN and sha(PROOF)==revision['pilotSha']==read(field.STORY)['pilot'],
            'Draft or camera changed')
    proof=read(PROOF)
    key,cfg,_,_=pilot.prepare()
    root=W/('tap130-'+key)
    require(proof['inputs']==cfg and Path(proof['capture'])==root and
            root.resolve(strict=True)==D.resolve()/'work'/root.name and not proof['flags'] and
            sha(root/'trace.jsonl')==proof['trace'] and sha(root/'geometry.txt')==proof['geometry'] and
            len(proof['frames'])==len(proof['checks'])==180 and len(proof['sheets'])==17 and
            all(sha(root/k)==v for k,v in proof['frames'].items()) and
            all(sha(field.ROOT/k)==v for k,v in proof['sheets'].items()),'Different pilot')
    for row,pose in zip(proof['checks'],pilot.score.poses(),strict=True):
        require(row['pose']==pose and row['state']==pilot.score.expected(pose) and
                all(row['captions'][lang]==list(pilot.guide.titles(pose,lang)) for lang in ('ko','en')),
                ('Timeline or labels changed',row['frame']))
    checks=proof['comparisons']
    require(checks['lowerLampPixels']==[9408,4704,0,0] and
            checks['movement']['D3'][0]['stepsM'].count(0)==8 and
            all(.098<x<.103 for x in checks['movement']['D4'][1]['stepsM']) and
            checks['turnEdgePx']==[351,364,374,426],'Recheck comparison')
    plan=read(pilot.plan)
    require(sha(pilot.plan)==read(field.STORY)['plan'] and
            [(x['id'],x['shot']) for x in plan['lines']]==[(x['id'],x['shot']) for x in revision['lines']],
            'Changed cut order')
    plan['lines']=revision['lines']
    voice.paragraphs(plan['lines'])
    return plan,proof

def interval(source,a,b):
    require(type(a)==type(b)==int and 0<=a<b<=len(source['pts']) and b-a>=24,'Cut outside source')
    pts=source['pts'][a:b]
    require(pts==list(range(pts[0],pts[-1]+256,256)) and
            len(set(source['fullFrameHashes'][a:b]))==len(pts),'Changed frame cadence or duplicates')
    return dict(window=source['shot'],first=a,stop=b,viewport=source['viewport'],pts=pts,
                timeBase=[1,15360],frames=len(pts),start=pts[0]/15360,end=(pts[-1]+256)/15360)

def material(notes,lines):
    evidence,items=field.inputs()
    log=read(FRAMES)
    require(sha(FRAMES)==notes['frames'] and log['driver']==sha(field.DRIVER)==recovery.FIRST
            and log['continuation']==sha(P/'continue_corners130.py') and
            log['source']==evidence['sha256']==sha(field.SOURCE/evidence['name']) and
            log['method']==field.METHOD and not log['sourceAudio'] and evidence['muted'] and
            log['localReviewOnly'] and not log['publicUseConfirmed'],'Changed game source')
    field.field.verify(recovery.DEST,dict(clock=log['clock']),field.windows(items,log['clock']))
    result={}
    end=0
    for name in ('G1','G2','G3'):
        slot=notes['slots'][name]
        row=log['shots'][slot['window']]
        cut=interval(row,*slot['span'])
        require(slot['cues']==[x['id'] for x in lines if x['shot']==name] and end<=cut['start'] and
                slot['note'].strip() and slot['span'][0]<=slot['anchor']<slot['span'][1],'Wrong order or cue')
        end=cut['end']
        result[name]=dict(clip=field.CLIP,sha256=evidence['sha256'],start=cut['start'],end=end,
                          frames=cut['frames'],cuts=[cut],observation=slot['note'],confirmed=True,
                          localScopeChecked=True,sourceAudio=False,publicApproval=False)
    return result,log

def documents(pin):
    plan,proof=experiment()
    require(sha(SELECTION)==pin,'Review changed')
    notes=read(SELECTION)
    revision=read(REVISION)
    require(notes['n']==130 and notes['script']==LESSON and notes['pilot']==sha(PROOF) and
            notes['localReviewOnly'] and not notes['humanApproved'] and not notes['publicUseConfirmed']
            and notes['observations'] and not notes['holds'],'Check visual holds')
    source=read(P/'trials/130-reference-study.json')
    require(source['fullAudioReviewedByAssistant'] and
            source['reference']['sources']['audio']==sha(Q/'reference/chunks/B84-scene.wav'),'Reference changed')
    shots,log=material(notes,plan['lines'])
    tests={}
    target=dict(path=PROOF.name,sha256=sha(PROOF))
    for demo in plan['experiments']:
        k=demo['shot']
        note=notes['experiments'][k]
        require(note and any(r['pose']['view']==int(k[1:]) for r in proof['checks']),'Missing pilot view')
        demo.update(pilot=note,engineVersion=proof['inputs']['engine']['version'],
                    recording='Pilot130.cs',settings='Unity · 180개 시험 자세, 60칸 시계 · 위아래 눈금 비교')
        tests[k]=dict(engine='Unity',observation=note,matchesExplanation=True,capture=target,diagnostics=target)
    del plan['gameCandidates']
    plan.update(status='locked',scriptLocked=True,approvedForNarration=True,selected=True,
                visualStudy=pin,story=LESSON,priorPlanSha=pilot.PLAN,trialComplete=True,
                referenceStudy=pilot.STUDY,credit=source['credit'],gameShots=shots,sourceSlots=notes['slots'],
                notes=notes['observations'],constraints=[revision['scope'],*notes['constraints']],
                fullFrameLog=sha(FRAMES),sourceAudio=False,humanApproved=False,localReviewOnly=True,
                publicUseConfirmed=False,uploaded=False)
    require(all(t['inputsFound'] and t['engine']=='Unity' for t in
                decisions.check(130,plan,decisions.inventory())),'Missing engine or assets')
    bridge=dict(planSha=signature(plan),originalPilotPlan=pilot.PLAN,experiments=tests)
    samples={f"{r['frame']:05}.png":'D%d · %d번'%(r['pose']['view'],r['pose']['clock'])
             for r in proof['checks'] if r['frame'] in (11,35,50,59,77,98,110,116,134,161,171,179)}
    extra=[dict(path=recovery.DEST.name+'/'+s['detail'],title=k,sha256=s['detailSha'])
           for k,c in notes['slots'].items() for s in [log['shots'][c['window']]]]
    trial=dict(n=130,plan=pilot.PLAN,lockedPlan=bridge['planSha'],pilotSha=signature(bridge),review=pin,
               proof=PROOF.name,sha256=sha(PROOF),samples=samples,extra=extra,
               observation='화면 속 불빛이 25번일 때 입력을 보냈다. 33번에 아래 불빛이 가려졌고 34번에 입력이 도착했다. 모형은 25번의 위치를 다시 확인한다.',
               remaining='시험 장면을 바탕으로 실제 목소리와 화면을 맞춘다.',localOnly=True,
               humanApproved=False,fullFilm=False)
    return {PREVIOUS:read(pilot.plan),voice.PILOT:bridge,voice.TRIAL:trial,voice.PLAN:plan}

def save(pin,expected):
    import narrate,dashboard
    field.eligible()
    docs=documents(pin)
    require(signature(docs[voice.PLAN])==expected and not any(voice.HOME.glob('*')),'Changed plan or audio')
    outputs={p:data(obj) for p,obj in docs.items()}
    outputs[PREVIOUS]=pilot.plan.read_bytes()
    for p in outputs:
        parent=R if p.is_relative_to(R) else D
        require(not p.exists() and p.resolve()==parent.resolve()/p.relative_to(parent),'Existing file or link')
    field.eligible()
    for path,raw in outputs.items():
        with path.open('xb') as fd:
            fd.write(raw)
        require(path.read_bytes()==raw,'Changed write')
    plan,key=narrate.locked(130)
    require(key==expected and dashboard.samples(dict(draft=plan,sha256=key)),'Inspect lock')
    print('Locked',key)

if __name__=='__main__':
    if not sys.argv[1:]:
        plan,proof=experiment()
        print('Pilot',len(proof['checks']),'cues',len(plan['lines']))
    elif len(sys.argv)==2:
        print('Proposed',signature(documents(sys.argv[1])[voice.PLAN]))
    elif len(sys.argv)==4 and sys.argv[1]=='--lock':
        save(*sys.argv[2:])
    else:raise SystemExit('Inspect pilot, inspect selection SHA or --lock selection SHA and plan SHA')
