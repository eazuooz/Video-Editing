"""Bind 111's observed motion, alternate game source and revised two-camera rig."""
from hashlib import sha256
from pathlib import Path
import json

import decisions
import pilot111_v2
from series import A, D, P, Q, R, W, read, sha

ROOT=Q/'111'
DEST=A/'111'
START=ROOT/'voice-start-1.json'
PLAN=P/'plans/111.json'
TRIAL=P/'trials/111.json'
BRIDGE=ROOT/'pilot.json'
REVIEW=P/'trials/111-observation-v2.json'
PIN='0e1943ab093a5b08e15179b4976c85a130abbca771a4c08cb493dbc474f8ec7e'
DRAFT=P/'drafts/111-pilot.json'
ARCHIVE=P/'drafts/111-preflight.json'
PROOF=ROOT/'concertina111-v2-08c4df85bdbcae95-check.json'
TITLE='시 오브 시브즈에서 악기가 줄어도 손이 허공에 뜨지 않는 이유 #게임개발 #게임애니메이션 #유니티 #인디게임 #시오브시브즈'
WINDOWS={'G1':(1,'open',23,71),'G2':(33,'open',77,134),'G3':(42,'fold',46,103)}
NOTES=[
    '주름 폭을 50에서 34cm로 줄이자 화면 오른쪽 손목은 목표에서 16cm 떨어진다. 반대쪽은 붙어 있다.',
    '손 모양을 손잡이에 대면 손목이 와야 하는 파란 원은 손잡이 중심보다 뒤에 보인다.',
    '같은 어깨에서 손목 목표까지 거리가 약 34.67cm에서 39.13cm로 늘어난다.',
    '주름을 펴면 팔꿈치 안쪽 각이 약 86.53도에서 117.29도로 열리고 접으면 작아진다.',
    '같은 손목과 같은 86.53도에서도 팔꿈치의 방향은 달라진다. 주황 세모가 굽힐 쪽이다.',
    '같은 폭을 쓴 여섯 쌍에서 보정을 켠 쪽은 손목이 목표를 따라간다. 고정 자세의 틈과 비교한다.',
    '레일 끝에서 어깨에서 목표까지 62.69cm다. 57cm 팔은 5.69cm 모자란다. 38번은 레일 끝만 쓴다.',
    '악기 폭은 그대로 두고 손잡이를 당기면 손목과 목표가 다시 겹친다. 주름이 접혀도 일치한다.']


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
    proof=pinned(PROOF,doc['pilot'])
    cfg=proof['inputs']
    folder=Path(proof['capture'])
    assert cfg['plan']==sha(DRAFT) and cfg['study']==sha(P/'trials/111-lead.json')
    assert folder.resolve()==folder==W/PROOF.name.removesuffix('-check.json')
    assert not proof['flags'] and len(proof['frames'])==cfg['count']==doc['pilotFrames']==140
    assert proof['sheets']==doc['sourceSheets'] and proof['pairedFrames']==doc['pairedFrames']
    assert sha(folder/'trace.jsonl')==proof['trace'] and sha(folder/'geometry.txt')==proof['geometry']
    assert sha(folder.with_suffix('.txt'))==cfg['settings']
    assert sha(P/'pilot111_v2.py')==cfg['driver'] and sha(P/'grip111.py')==cfg['model']
    assert all(sha(P/(k+'.txt'))==h for k,h in cfg['unity'].items())
    for directory,files in ((R,cfg['assets']),(folder,proof['frames']),(ROOT,proof['sheets'])):
        assert all(sha(directory/k)==h for k,h in files.items())
    rows=proof['checks']
    for i,(a,b) in enumerate(zip(pilot111_v2.pilot(),rows,strict=True)):
        assert i==b['frame'] and all(a[k]==b[k] for k in ('view','id','index','group'))
        for pane in ('wide','detail'):
            for k in ('angle','distance','leftGap','rightGap','wristGap','width','rail'):
                assert abs(a[k]-b[pane][k])<(.04 if k=='angle' else .006),(i,k)
    end=rows[91]
    assert (end['view'],end['group'],end['index'])==(7,'slide',60)
    assert 5.68<end['detail']['wristGap']<5.70
    return proof


def cuts(plan,source,log):
    assert source['windows']==plan['sourceSlots'] and set(source['windows'])==set(WINDOWS)
    assert log['clock']['timeBase']==[1,30000] and not log['sourceAudio']
    used=set()
    result={}
    for key,(cue,window,first,stop) in WINDOWS.items():
        row=source['windows'][key]
        assert row['cue']==cue and row['shot']==window and row['sourceIndex']==[first,stop]
        assert plan['lines'][cue-1]['shot']==key and plan['lines'][cue-1]['id']==cue
        shot=log['shots'][window]
        subset=shot['pts'][first:stop]
        assert not shot['adjacentEqualCrops'] and len(subset)==stop-first and not used.intersection(subset)
        assert subset==list(range(row['firstPts'],row['lastPts']+1,1001))
        assert row['available60']==len(subset)*2
        used.update(subset)
        cut=dict(window=window,pts=subset,viewport=shot['viewport'],startPts=subset[0],
                 stopPts=subset[-1]+1001,timeBase=[1,30000],first=first,stop=stop)
        result[key]=dict(clip=source['clip'],sha256=source['source'],start=cut['startPts']/30000,
            end=cut['stopPts']/30000,frames=len(subset),cuts=[cut],observation=row['observation'],
            limits='주름만 관찰하고 위쪽 이름표를 가린다.' if key=='G2' else '화면 오른쪽 손만 지목한다.',
            localScopeChecked=True,confirmed=True,sourceAudio=False,publicApproval=False)
    return result


def documents(review_sha):
    if not __debug__ or review_sha!=PIN:
        raise ValueError('Check reviewed concertina study')
    doc=pinned(REVIEW,PIN)
    assert doc['gameObserved'] and doc['pilotVisualReview'] and doc['localReviewOnly']
    assert not any(doc[k] for k in ('sourceAudio','humanApproved','publicUseConfirmed','uploaded','finalCapture'))
    plan=pinned(P/'drafts/111-story-v4.json',doc['story'])
    assert len(plan['lines'])==44 and len(plan['refmap']['B60'])==9
    lead=pinned(P/plan['candidateFile'],plan['study'])
    assert lead['code']=='B60' and lead['fullAudioReviewedByAssistant']
    assert all(sha(Path(k))==v for k,v in lead['hashes'].items())
    source=pinned(P/'trials/111-game-cues-v1.json',doc['gameCues'])
    logpath=D/source['file']
    log=pinned(logpath,source['frames'])
    assert sha(logpath)==doc['fullFrameLog'] and sha(P/'trials/111-silent-survey-v1.json')==source['survey']
    assert sha(ROOT/'survey-_DrEjvHZS7k-135a81cb40f2.json')==log['survey']
    assert all(sha(logpath.parent/k)==h for k,h in source['review'].items())
    assert log['clip']==plan['clip']==doc['clip']==source['clip']=='_DrEjvHZS7k'
    video=D/'game'/doc['clip']
    evidence=pinned(video/'evidence.json',source['evidence'])
    assert evidence['muted'] and evidence['localReviewOnly'] and not evidence['publicUseConfirmed']
    assert log['evidence']==source['evidence'] and all(evidence[k]==v for k,v in doc['credit'].items())
    assert sha(video/evidence['name'])==evidence['sha256']==doc['source']==log['source']==source['source']
    stream=evidence['probe']['streams'][0]
    assert stream['width']==1920 and stream['height']==1080
    proof=camera(doc)
    cfg=proof['inputs']
    target=dict(path=PROOF.name,sha256=doc['pilot'])
    experiments={}
    for demo in plan['experiments']:
        key=demo['shot']
        note=NOTES[int(key[1:])-1]
        demo.update(pilot=note,result=note,engineVersion=cfg['engine']['version'],
                    recording=cfg['entry'],settings='두 시점 140자세, 6쌍 비교. 양손과 손목을 따로 본다.')
        experiments[key]=dict(engine='Unity',observation=note,matchesExplanation=True,
                              capture=target,diagnostics=target)
    del plan['gameCandidates']
    plan.update(title=TITLE,status='locked',scriptLocked=True,selected=True,approvedForNarration=True,
                visualStudy=PIN,priorPlanSha=sha(DRAFT),trialComplete=True,credit=doc['credit'],
                candidateFile='trials/111-game-cues-v1.json',study=doc['gameCues'],referenceStudy=cfg['study'],
                gameShots=cuts(plan,source,log),fullFrameLog=doc['fullFrameLog'],
                constraints=doc['constraints'],sourceAudio=False,
                endpoint=dict(cue=38,view=7,group='slide',index=60,frame=91))
    env=decisions.inventory()
    assert cfg['engine']==env['Unity'] and all(d['inputsFound'] and d['engine']=='Unity'
            for d in decisions.check(111,plan,env))
    bridge=dict(planSha=digest(plan),originalPilotPlan=sha(DRAFT),experiments=experiments)
    samples={f"{v['frame']:05}.png":f"D{v['view']} · {v['group']} {v['index']}" for v in proof['checks']
             if v['frame'] in (1,10,16,63,72,78,91,139)}
    extra=[dict(path=logpath.parent.name+'/'+k,sha256=h,title=k) for k,h in source['review'].items()
           if k.startswith(('open-','fold-'))]
    trial=dict(n=111,plan=sha(DRAFT),lockedPlan=bridge['planSha'],pilotSha=digest(bridge),review=PIN,
               proof=PROOF.name,sha256=doc['pilot'],samples=samples,extra=extra,
               observation='같은 주름 폭에서 고정 자세와 두 마디 보정을 비교했다. 손목이 목표를 따라가다가 팔 길이를 넘으면 틈이 남는다.',
               remaining='편집용 촬영과 음성 검수 전이다.',localOnly=True,humanApproved=False,fullFilm=False)
    return {BRIDGE:bridge,TRIAL:trial,PLAN:plan}


def lock(review_sha,expected_plan):
    import dashboard
    import narrate
    assert read(START)['plan']==expected_plan and read(START)['n']==111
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
    plan,key=narrate.locked(111)
    assert key==expected_plan and dashboard.samples(dict(draft=plan,sha256=key))
    return key
