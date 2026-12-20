"""112. Bind the reviewed mine to the original flat frame report and return to B after G3.

The preflight used three lines over the last game clip. The new last line is
the outcome of the experiment, so give it the mine cameras instead.
"""
from hashlib import sha256
import json
import re

import decisions
from lock112 import (ROOT, PLAN, TRIAL, BRIDGE, REVIEW, DRAFT, ARCHIVE, STUDY_SHA,
                     STEM, PROOF, OVERVIEW, LOG, DEMO, GAMES, LINES, guide, source,
                     _pinned, _base, _camera, _overview, _files, _cut, require)
from series import A, R, W, P, read, sha

DEST=A/'112'
START=ROOT/'voice-start-1.json'
PIN='290f869da9e74aaae2c19461ce61d15ce06f39f1ff6a5d6b6fae5bebb9f62a19'
GAME_FRAMES={'G1':('G1',55,178),'G2':('G2a',25,199),'G3':('G3',0,91)}


def serialized(doc):
    return (json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')


def digest(doc):
    return sha256(serialized(doc)).hexdigest()


def check_story(doc,plan):
    require(doc['n']==112 and doc['draft']==sha(DRAFT) and doc['contactStudy']==STUDY_SHA
            and doc['localReviewOnly'] is True and doc['holds']==[]
            and doc['pilotCheck']==guide.CHECK_SHA and doc['guideFrames']==list(guide.KEYFRAMES)
            and not any(doc[k] for k in ('humanApproved','publicUseConfirmed','uploaded',
                                         'finalCapture','videoComplete','candidatePlayback')),
            'Need a local review of both panels and the game source')
    story=_pinned(P/'drafts/112-story-v1.json',doc['story'])
    notes=_pinned(P/'trials/112-guide-review-v2.json',doc['guideReview'])
    windows=_pinned(P/'trials/112-game-cues-v1.json',doc['gameCues'])
    require(notes['guideCheck']==doc['guideCheck'] and notes['guideNotes']==doc['guideNotes']
            and notes['guideFrames']==doc['guideFrames'] and windows['story']==doc['story']
            and windows['frames']==doc['fullFrameLog'] and windows['source']==source.SOURCE
            and windows['guide']==doc['guideReview'], 'Check guide and source records')
    require(doc['observation'].strip() and set(doc['experiments'])==DEMO
            and set(doc['gameShots'])==set(GAMES) and all(doc['guideNotes'][k].strip() for k in guide.LANGS)
            and all(r['observation'].strip() and r['matchesExplanation'] is True
                    for r in doc['experiments'].values()), 'Incomplete scene review')
    tags=re.findall(r'(?<!\S)#\S+',doc['title'])
    require(doc['title']==story['title'] and len(doc['title'])<=100
            and len(set(tags))==len(tags)==doc['title'].count('#')==5
            and tags==doc['title'].split()[-5:] and tags[-1]=='#'+plan['game'],
            'Title or hashtags changed')
    require(len(doc['lines'])==55,'Expected all bilingual lines')
    for i,row in enumerate(doc['lines'],1):
        shot='D12' if i==55 else LINES[i]
        require(type(row['id']) is int and row['id']==i and row['shot']==shot
                and row['ko'].strip() and row['en'].strip(),(i,'Different cue or wrong shot'))


def checked_windows(review,log,meta):
    # The immutable report stores all inputs alongside clock and shots.
    require(all(log[k]==v for k,v in meta.items()) and log['sourceRehashed'] is True
            and log['decoded'] is True and log['clock']['timeBase']==[1,30000]
            and source.digest(log['shots'])==log['shotsSha']
            and set(log['shots'])==set(source.KEYS), 'Unexpected inspection identity')
    cuts={}
    for name,(window,first,stop) in GAME_FRAMES.items():
        item=review['gameShots'][name]
        part=_cut(name,item,log['shots'])
        shot=log['shots'][window]
        require(item['window']==window and item['observation'].strip() and item['limits'].strip()
                and part['cuts'][0]['pts']==shot['pts'][first:stop]
                and not shot['adjacentEqualFrames'] and not shot['adjacentEqualCrops'],
                'Inspect game windows and boundaries')
        cuts[name]=part
    require(cuts['G2']['cuts'][0]['pts'][128-25]==19511492 and
            cuts['G2']['cuts'][0]['stopPts']==19582563,'Check first and second hole')
    return cuts


def documents(review_sha):
    require(__debug__ and sha(P/'lock112.py')=='0317d32301088570268b8584004e3cb938f7e3f9d81b079c14a7133080425a8d'
            and review_sha==PIN,'Expected pinned pilot and review')
    source.active()
    study,plan=_base()
    check=_camera(study)
    review=_pinned(REVIEW,PIN)
    check_story(review,plan)
    overview=_pinned(OVERVIEW,review['guideCheck'])
    _overview(overview,check)
    log=_pinned(LOG,review['fullFrameLog'])
    identity,requests=source.prepare()
    cuts=checked_windows(review,log,identity)
    require(source.output(identity)==LOG and source.verify(LOG,identity,requests)==839,
            'Recheck all game pages and edges')
    require(source.VIDEO.resolve()==source.VIDEO and sha(source.VIDEO)==source.SOURCE,
            'Recheck original game source')
    cfg=check['inputs']
    _files(W/STEM,{**check['frames'],'B.edits.bin':check['edits']})
    _files(ROOT,check['sheets'])
    _files(OVERVIEW.parent,{f'overview-{k}.png':h for k,h in overview['sheets'].items()})
    _files(R,cfg['assets'])
    _files((W/STEM).with_suffix('.inputs'),cfg['seeds'])
    require(sha(guide.FONT)==cfg['font'] and sha((W/STEM).with_suffix('.txt'))==cfg['settings']
            and sha(R/decisions.unity/'Assets/Editor/DevSpatial.shader')==cfg['shader'],
            'Changed font, settings or shader')
    env=decisions.inventory()
    del plan['gameCandidates']
    plan.update(status='locked',clip=study['clip'],title=review['title'],priorPlanSha=study['draft'],
                lines=[{k:v[k] for k in ('id','shot','ko','en')} for v in review['lines']],
                contactStudy=STUDY_SHA,visualStudy=review_sha,guideCheck=review['guideCheck'],
                fullFrameLog=review['fullFrameLog'],gameShots=cuts,credit=study['credit'],trialComplete=True)
    plan['notes'][0]='최초 후보와 실황이 다르다. 실황은 Big Simple의 영상이며 공개 조건과 완성본 검수는 남아 있다.'
    plan['notes'][1]='LoadChunkColumn으로 위치를 골라 읽을 수 있다. 실제 화면만으로 반경이나 구역 수를 추측하지 않는다.'
    plan['notes'][3]='033과 달리 구역을 떠났다가 돌아오면 판 자리가 남는지 실험한다. 마지막 대사는 시연 광산으로 돌아와 세 구역을 짚는다.'
    plan['refmap']['B62'][-1]=plan['refmap']['B62'][-1].replace('D10~D12, G3(43~55)','D10~D12(43~52), G3(53~54), D12(55)')
    plan['experiments'][-1]['cues'].append(55)
    plan['experiments'][-1]['change']+=' 실황 뒤 B의 복원 상태에서 새 구도로 세 구역을 보여 준다.'
    target=dict(path=PROOF.name,sha256=guide.CHECK_SHA)
    experiments={}
    for demo in plan['experiments']:
        name=demo['shot']
        item=review['experiments'][name]
        note=item['observation']
        demo.update(pilot=note,result=note,engineVersion=cfg['engine']['version'],
                    recording='Yamyam112.MineLab112.Run · 1080×540 두 시점',
                    settings='시험 촬영 129장, 한영 교정 표본 각 28장, 삽입 폭 984픽셀')
        experiments[name]=dict(engine='Unity',observation=note,matchesExplanation=item['matchesExplanation'],
                               capture=target,diagnostics=target)
    require(cfg['engine']==env['Unity'] and all(d['inputsFound'] and d['engine']=='Unity'
            for d in decisions.check(112,plan,env)),'Missing engine or prop')
    bridge=dict(planSha=digest(plan),originalPilotPlan=study['draft'],experiments=experiments)
    samples={f"{r['frame']:05}.png":f"D{r['view']} · {r['id']} + {r['tick']}" for r in overview['frames']}
    extra=[dict(path=OVERVIEW.parent.name+f'/overview-{k}.png',sha256=h,title='375px · '+k.upper())
           for k,h in overview['sheets'].items()]
    for take in cuts.values():
        row=log['shots'][take['cuts'][0]['window']]
        for k,h in source.field.SHEETS:
            extra.append(dict(path=LOG.parent.name+'/'+row[k],sha256=row[h],title=row[k]))
    trial=dict(n=112,plan=study['draft'],lockedPlan=bridge['planSha'],pilotSha=digest(bridge),
               proof=PROOF.name,sha256=guide.CHECK_SHA,review=review_sha,samples=samples,extra=extra,
               observation=review['observation'],remaining='녹음과 본촬영, 완성본 검수 전이다.',
               localOnly=True,humanApproved=False,fullFilm=False)
    require(sha(REVIEW)==review_sha and sha(OVERVIEW)==review['guideCheck']
            and sha(LOG)==review['fullFrameLog'],'Review changed during validation')
    return {BRIDGE:bridge,TRIAL:trial,PLAN:plan}


def proposal(review_sha):
    return documents(review_sha)[PLAN]


def _reserved(expected_plan):
    start = read(START)
    require(start['n']==112 and start['plan']==expected_plan
            and set(ROOT.glob('voice*'))=={START} and not any(ROOT.glob('blind-*'))
            and not any(ROOT.glob('monitor-*')) and set(DEST.iterdir())=={DEST/'profile.json'}
            and (DEST/'profile.json').is_file(), 'Await isolated voice start and profile')


def lock(review_sha, expected_plan):
    """Future guarded voice job only. Publish last, with no replacement of existing paths."""
    import dashboard
    import narrate
    _reserved(expected_plan)
    docs = documents(review_sha)
    require(digest(docs[PLAN])==expected_plan,'Different reviewed plan')
    raw = DRAFT.read_bytes()
    require(sha256(raw).hexdigest()==docs[TRIAL]['plan'] and sha(REVIEW)==review_sha,
            'Review changed before lock')
    outputs = {ARCHIVE:raw, **{p:serialized(d) for p,d in docs.items()}}
    for path,data in outputs.items():
        if path.resolve()!=path or (path.exists() and path.read_bytes()!=data):
            raise FileExistsError(path)
    _reserved(expected_plan)
    for path,data in outputs.items():
        if not path.exists():
            with path.open('xb') as out:
                out.write(data)
        require(path.read_bytes()==data,'Changed '+path.name)
    plan,key = narrate.locked(112)
    require(key==expected_plan and dashboard.samples(dict(draft=plan,sha256=key)),
            'Check narration bridge and trial links')
    return key


