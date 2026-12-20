"""Bind the silent float and upright tank observations to the 114 narration plan."""
from hashlib import sha256
from pathlib import Path
import json

import decisions
import float114 as tracker
import pilot114_v3 as tank
from series import A, D, P, Q, R, O, read, sha

ROOT=Q/'114'
DRAFT=P/'drafts/114-pilot.json'
STORY=P/'drafts/114-story-v1.json'
REVIEW=P/'trials/114-observation-v3.json'
REVIEW_SHA='7bb0a1df1cb26990b21c4fbff67bcfec05af97eff6cc45b5e1a3ef2e85aa1447'
PROOF=ROOT/'upright-55a50aeaa9869f61/capture.json'
DETAIL=ROOT/'tips-6e0f5e5f069df405/tips.json'
PRIOR=ROOT/'tank114-725054557941cc80-v2-check.json'
ARCHIVE=P/'drafts/114-preflight.json'
BRIDGE=ROOT/'pilot.json'
TRIAL=P/'trials/114.json'
PLAN=P/'plans/114.json'
focus=tracker.focus


def serialized(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()


def digest(obj):
    return sha256(serialized(obj)).hexdigest()


def pinned(path,key):
    if path.resolve()!=path or sha(path)!=key:
        raise ValueError('Changed 114 input '+path.name)
    return read(path)


def require(ok,label):
    if not ok:
        raise ValueError(label)


def camera(review):
    v=pinned(tracker.PILOT,review['visibility'])
    raw=pinned(PRIOR,review['native'])
    require(v['driver']==sha(P/'pilot114_v3.py') and v['view']==sha(P/'tankview114.py'),'Orientation')
    require(not v['flags'] and v['minLampDelta']==review['lamp']==129.12,'Recheck lamp contrast')
    require(all(raw[k]==v[k] for k in ('inputs','trace','frames')),'Different capture')
    require(all(sha(tracker.PILOT.parent/name)==h for name,h in v['sheets'].items()),'Pilot sheets')
    cfg,paths,trace,frames=tank.inputs()
    require((cfg,paths,frames)==(v['inputs'],v['paths'],v['frames']),'Changed pilot')
    require(len(trace)==284 and len(frames)==len(v['probes'])==142,'Incomplete pilot')
    require(Path(raw['capture'])==tank.pilot.CAPTURE and cfg['plan']==sha(DRAFT),'Native path')
    require(all(sha(R/name)==h for name,h in cfg['assets'].items()),'Shell assets')
    for i,(row,observed) in enumerate(zip(tank.score114.pilot(),v['probes'],strict=True)):
        require(i==observed['frame'] and all(row[k]==observed[k] for k in ('view','id','tick')),'Probe order')
    for i,picture,score in [(10,1,1),(59,.75,0),(71,2.75,0),(79,2,1),(87,2,1),
                            (95,1,0),(121,1,1),(131,2,1),(141,2,1)]:
        state=v['probes'][i]['state']
        require((state['picture'],state['score'])==(picture,score),'Depth / lamp mismatch')
    return dict(v,capture=raw['capture'],nativeRecord=review['native'],correctedCheck=review['visibility'],
                visualStudy=REVIEW_SHA,previewOnly=True)


def window(key,slot,tip,source,prior):
    a,b=slot['span']
    left,right=slot['ring']
    rows=tip['shots'][key]
    require(0<=a<=left<right<=b<=len(rows)==len(source['pts']),'Unobserved window')
    require(slot['cues']==source['cues'] and not source['adjacentEqualFrames'],'Cue or frame conflict')
    require([r['pts'] for r in rows]==source['pts'] and all(j==r['index'] for j,r in enumerate(rows)),'Clock')
    pts=source['pts'][a:b]
    require(pts==list(range(pts[0],pts[-1]+1,3003)),'Uneven clock')
    require(len(set(source['fullFrameHashes'][a:b]))==b-a,'Duplicate footage')
    start=pts[0]/90000
    end=(pts[-1]+3003)/90000
    require(all(r['end']<=start or end<=r['start'] for r in prior.values()),'Reuse of 099')
    points=[]
    for j in range(left,right):
        row=rows[j]
        xy=row['point']
        require(xy and not row['hold'] and not focus.clearance(tip['views'][key],xy),'Unsafe tip')
        points.append(dict(index=j,pts=row['pts'],xy=xy))
    return dict(window=key,first=a,stop=b,timeBase=[1,90000],pts=pts,detail=tip['views'][key],
                full=[0,0,1920,1080],ring=points,start=start,end=end,frames=len(pts))


def footage(review):
    tip=pinned(DETAIL,review['detail'])
    frames=pinned(focus.REPORT,review['log'])
    layout=pinned(tracker.FOCUS,review['focus'])
    framing=pinned(P/'trials/114-framing-review-v2.json',review['framing'])
    prior=pinned(P/'plans/099.json',framing['prior'])
    require(layout['timeBase']==frames['clock']['timeBase']==[1,90000] and tip['focus']==review['focus'],'Views')
    require(tip['driver']==sha(P/'float114.py') and tip['report']==sha(focus.REPORT),'Tracker')
    require(all(sha(DETAIL.parent/k)==h for k,h in tip['sheets'].items()),'Contact sheets')
    e=pinned(focus.SOURCE.parent/'evidence.json',review['evidence'])
    require(sha(focus.SOURCE)==tip['source']==e['sha256']==review['source']==focus.SOURCE_SHA,'Footage')
    require(e['id']==review['clip']==focus.CLIP and all(e[k]==v for k,v in review['credit'].items()),'Credits')
    require(not tip['sourceAudio'] and not layout['sourceAudio'],'Silent only')
    stream,=e['probe']['streams']
    require(stream['codec_type']=='video' and (stream['width'],stream['height'],stream['avg_frame_rate'])==(1920,1080,'30000/1001'),'Native clock')
    cuts={}
    for key,slot in review['slots'].items():
        cut=window(key,slot,tip,frames['shots'][key],prior['gameShots'])
        cuts[key]=dict(clip=focus.CLIP,sha256=review['source'],start=cut['start'],end=cut['end'],
                       frames=cut['frames'],cuts=[cut],observation=review['gameNotes'][key],
                       localScopeChecked=True,confirmed=True,sourceAudio=False,publicApproval=False)
    require(cuts['G1']['end']<cuts['G2']['start'],'Check source order')
    return cuts,layout


def documents():
    require(__debug__ and all(sha(p)==h for p,h in tracker.PINS.items()),'Check sources')
    review=pinned(REVIEW,REVIEW_SHA)
    require(review['visualReview'] and review['gameObserved'] and review['localReviewOnly'],'Missing review')
    require(not any(review[k] for k in ['sourceAudio','humanApproved','uploaded','publicUseConfirmed']),'Scope')
    plan=pinned(DRAFT,review['draft'])
    script=pinned(STORY,review['story'])
    lead=pinned(P/'trials/114-lead.json',review['reference'])
    require(lead['code']=='B65' and lead['fullAudioReviewedByAssistant'],'Reference audio')
    require(all(sha(Path(p))==h for p,h in lead['hashes'].items()),'Reference inputs')
    require(all(sha(P/k)==h for k,h in script['inputs'].items()),'Script inputs')
    require(len(script['referenceMap'])==8 and len(script['lines'])==47,'Story')
    pilot=camera(review)
    shots,layout=footage(review)
    for name,slot in review['slots'].items():
        require([l['id']for l in script['lines'] if l['shot']==name]==slot['cues'],'Source slot')
    target=dict(path=PROOF.relative_to(ROOT).as_posix(),sha256=digest(pilot))
    experiments={}
    cfg=pilot['inputs']
    for row in script['experiments']:
        name=row['shot']
        note=review['experiments'][name]
        row.update(pilot=note,result=note,engineVersion=cfg['engine']['version'],
                   recording='ShellTank114 · Unity · 수조와 확대 시점',settings='두 시점 142장. 각 시점 상하 방향 보정 후 표식 적용.')
        experiments[name]=dict(engine='Unity',observation=note,matchesExplanation=True,
                               capture=target,diagnostics=target)
    for k in ('lines','title','titleEn','header','short','breaks','questions','experiments'):
        plan[k]=script[k]
    # Fit the opening into the observed shot. Recheck against real speech before editing.
    plan['lines'][0]['ko']='찌가 보이죠?'
    plan['lines'][1]['ko']='물에 닿으면 어떻게 알죠?'
    plan['refmap']={'B65':[f"{a['seconds'][0]}~{a['seconds'][1]}초 · "+a['ours'] for a in script['referenceMap']]}
    plan['notes'][1]=review['constraints'][0]
    plan['notes'][3]='판은 구슬 중심을 검사한다. D1과 D10의 2.25걸음에서 불빛은 켜지고 그림은 한 칸 위다. D11은 같은 시각에 그린다.'
    del plan['gameCandidates']
    plan.update(status='locked',scriptLocked=True,selected=True,approvedForNarration=True,
                trialComplete=True,visualStudy=REVIEW_SHA,priorPlanSha=review['draft'],story=review['story'],
                referenceStudy=review['reference'],credit=review['credit'],sourceSlots=review['slots'],
                gameShots=shots,fullFrameLog=review['log'],constraints=review['constraints']+script['syncNotes'],
                sourceAudio=False,localReviewOnly=True,humanApproved=False,publicUseConfirmed=False,uploaded=False)
    env=decisions.inventory()
    require(cfg['engine']==env['Unity'] and all(row['inputsFound'] and row['engine']=='Unity'
            for row in decisions.check(114,plan,env)),'Recheck engine')
    bridge=dict(planSha=digest(plan),originalPilotPlan=review['draft'],experiments=experiments)
    # Only upright previews go on work.html. Raw readback stores each pane upside down.
    extra=[dict(path=PROOF.parent.name+'/guide-'+lang+'.png',title='수조 · '+lang.upper(),
                sha256=pilot['sheets']['guide-'+lang+'.png']) for lang in ('ko','en')]
    for key in ('G1','G2'):
        name=key+'-clean.png'
        extra.append(dict(path=tracker.FOCUS.parent.name+'/'+name,title='낚시 · '+key,
                          sha256=layout['shots'][key]['sheets'][name]))
    require(all(sha(ROOT/r['path'])==r['sha256'] for r in extra),'Preview links')
    trial=dict(n=114,plan=review['draft'],lockedPlan=bridge['planSha'],pilotSha=digest(bridge),
               proof=target['path'],sha256=target['sha256'],review=REVIEW_SHA,samples={},extra=extra,
               observation='구슬을 한 걸음 늦게 그리면 불빛이 먼저 보인다. 판정과 같은 시각에 그리면 구슬 중심이 판에 닿을 때 켜진다.',
               remaining='녹음과 실제 발화 시간에 맞춘 촬영, 최종 화면 검수가 남아 있다.',localOnly=True,humanApproved=False,fullFilm=False)
    return {PROOF:pilot,BRIDGE:bridge,TRIAL:trial,PLAN:plan}


def lock(expected):
    import run_remaining as queue
    from narrate import locked
    from dashboard import samples
    require(114 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(114),'Check scope')
    require(not any((A/'114').glob('*')) and not list(ROOT.glob('voice*')) and not (O/'114').exists(),'Already started')
    docs=documents()
    require(digest(docs[PLAN])==expected,'Preview changed')
    paths={ARCHIVE:DRAFT.read_bytes(),**{p:serialized(d) for p,d in docs.items()}}
    require(sha256(paths[ARCHIVE]).hexdigest()==docs[TRIAL]['plan'],'Draft mismatch')
    for path in paths:
        require(not path.exists() and path.resolve()==path,'Existing path '+path.name)
    for path,data in paths.items():
        with path.open('xb') as f:
            f.write(data)
        require(path.read_bytes()==data,'Write mismatch')
    plan,key=locked(114)
    require(key==expected and samples(dict(draft=plan,sha256=key)),'Dashboard links')
    return key
