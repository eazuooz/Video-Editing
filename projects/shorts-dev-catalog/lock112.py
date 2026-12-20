"""Read-only preflight for 112. Never capture, reserve, generate sheets or publish a plan.

inventory() inspects metadata only. documents(pin) is a separate read-only audit
of the supplied review and its files. It returns prospective links in memory.
The original mine is the camera evidence. Only guide112_v2 supplies the corrected
labels. The earlier observations, or empty flags, cannot authorize a selection.
"""
from hashlib import sha256
import json
import re
import sys

import decisions
import guide112_v2 as guide
import inspect112 as source
import score112 as score
from series import A, P, Q, R, W, read, sha

ROOT=Q/'112'
DRAFT=P/'drafts/112-pilot.json'
STUDY=P/'trials/112-observation-v1.json'
STUDY_SHA='2e326127f474c1bf067c73aebaaa6b916a269b5e1c056f0d6b38c6286cf6fea6'
CORRECTIONS=P/'trials/correction-inputs-v1.json'
CORRECTION_SHA='a3a6b56634015060e1b9829d9bb141ffc99e57fe66c8bd9afe9c38c69baa3d6e'
INSPECT_SHA='fb86838d2c076468bbb067b2e9d52f1ee5cf306bb544e0d7432862b280c53505'
STEM='mine112-84b62ccaa7326926'
PROOF=ROOT/(STEM+'-check.json')
ATTEMPT=ROOT/(STEM+'-attempt.json')
OVERVIEW=ROOT/'guide-cbc6cacc9ec19dca7206/overview.json'
LOG=ROOT/'inspect112-660966358c03be50/frames.json'
REVIEW=P/'trials/112-observation-v2.json'
ARCHIVE=P/'drafts/112-preflight.json'
TRIAL=P/'trials/112.json'
PLAN=decisions.planpath(112)
BRIDGE=ROOT/'pilot.json'
GAMES={'G1':(1,2,3),'G2':(28,29,30),'G3':(53,54,55)}
DEMO={f'D{n}' for n in range(1,13)}
LINES={**{i:f'D{v}' for i,v in score.VIEWS.items()},**{i:k for k,v in GAMES.items() for i in v}}


def require(condition,message):
    if not condition:
        raise ValueError(message)


def digest(doc):
    return sha256((json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()).hexdigest()


def _hash(value):
    return isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) is not None


def _pinned(path,pin):
    require(_hash(pin),'Need a full review SHA')
    require(path.resolve()==path,'Unexpected path '+str(path))
    data=path.read_bytes()
    require(sha256(data).hexdigest()==pin,'Changed '+path.name)
    return json.loads(data)


def _lines(lines):
    require(len(lines)==55,'Expected 55 bilingual cues')
    for i,row in enumerate(lines,1):
        require(type(row['id']) is int and row['id']==i and row['shot']==LINES[i]
                and all(isinstance(row[k],str) and row[k].strip() for k in ('ko','en')),
                (i,'Check line, language and shot'))


def _base():
    require(__debug__,'Enable Python assertions')
    study=_pinned(STUDY,STUDY_SHA)
    draft=_pinned(DRAFT,study['draft'])
    lead=_pinned(P/'trials/112-lead.json',study['study'])
    heard=_pinned(P/'trials/112-reference-listening.json',study['reference'])
    ref=study['referenceStudy']
    require(lead['n']==study['n']==draft['n']==heard['episode']==112 and draft['status']=='draft'
            and lead['code']==ref['code']==heard['source']=='B62' and heard['fullReferenceAudio'] is True
            and heard['sha']==ref['audio'] and heard['script']==study['draft']
            and heard['priorLead']==draft['study']==study['study']
            and heard['heardSampleRanges']==ref['heardSampleRanges']
            and heard['samples']==ref['samples']==778519 and heard['rate']==ref['rate']==24000
            and study['selected'] is False and study['publicUseConfirmed'] is False
            and draft['clip']==study['priorClip']==lead['id']=='HDFGr0RhMB0'
            and study['clip']==source.CLIP=='ytCulODDO9Q' and study['source']==source.SOURCE,
            'Changed B62, voice evidence or source lineage')
    require(sha(Q/'reference/asr/B62.json')==ref['transcript']
            and sha(ROOT/'reference-survey.json')==ref['survey']
            and sha(P/'inspect112.py')==INSPECT_SHA and source.PIN==STUDY_SHA
            and sha(P/'scene_windows.py')==source.ANALYZER,'Recheck reference or source method')
    scout=_pinned(source.SCOUT,source.SEARCH)['newSources']['112']
    evidence=_pinned(source.VIDEO.with_name('evidence.json'),study['evidence'])
    entry=_pinned(Q/'leads/112'/(source.CLIP+'.json'),study['frameReview']['lead'])
    source.provenance(study,scout,entry,evidence)
    survey=_pinned(ROOT/study['frameReview']['path'],study['frameReview']['survey'])
    require(tuple(source.requests(study,survey,draft))==source.KEYS,'Candidate scope drift')
    _lines(draft['lines'])
    _lines(study['proposedLines'])
    return study,draft


def _technical(check,trace):
    rows=list(score.pilot())
    cfg=check['inputs']
    require(cfg['count']==len(rows)==len(check['checks'])==129 and len(trace)==258
            and cfg['source']=='B62' and cfg['gameplayIncluded'] is False
            and check['flags']==[] and check['phoneWidth']==375
            and check['visualReview'] is False and check['finalCapture'] is False
            and check['guideFrames']==list(guide.KEYFRAMES)
            and set(check['frames'])=={f'{i:05}.png' for i in range(129)}
            and {f"D{rows[i]['view']}" for i in guide.KEYFRAMES}==DEMO,'Incomplete camera pair')
    for i,(r,c) in enumerate(zip(rows,check['checks'],strict=True)):
        require(c['frame']==i and all(c[k]==r[k] for k in ('id','tick','view','op'))
                and len(c['contrast'])==2 and min(c['contrast'])>=5,'Pose or contrast mismatch')
        v=r['view']
        pair=('pair','pair') if v==7 else ('work',
            'detail' if 3<=v<=6 else 'net' if v==8 else
            'control' if v==12 and (r['id'] in (50,51) or r['op']==10) else 'map')
        for j,kind in enumerate(pair):
            panel=trace[2*i+j]
            require(panel['kind']==kind and panel['panel']==j and panel['shown']==c['shown'][j]
                    and all(panel[k]==c[k] for k in ('frame','id','tick','view','op','saved',
                        'resident','active','counts','cells','events','pickup','moving','pairFaces'))
                    and panel['netFaces']==((1 if r['op']==3 else 5) if kind=='net' else 0),
                    (i,j,'Wrong mine camera or terrain state'))
    c=check['checks']
    require(c[0]['shown']==['B','ABCDE'] and c[3]['shown']==['B','ABC']
            and [c[i]['counts'][1] for i in (61,62,70)]==[376,380,380]
            and c[103]['events']=='save B BCDE' and c[108]['events']=='release B CDE'
            and c[103]['saved']==c[108]['saved']==5
            and [c[i]['cells'][-1] for i in (115,118,128)]==[2,0,0],
            'Recheck D8, D11 and D12 transitions')


def _camera(study):
    # Validate the pinned camera pairs without calling score.reference(), which
    # would create a temporary mine. Reading the trace requires no media decoder.
    before=study['pilotReview']
    job,=[j for j in _pinned(CORRECTIONS,CORRECTION_SHA)['jobs'] if j['n']==112]
    require(job['kind']=='guide' and job['entry']=='guide112_v2' and job['count']==129
            and ROOT/job['proof']==OVERVIEW==guide.manifest_path()
            and sha(P/'guide112_v2.py')==before['guideScript']
            and guide.CHECK==PROOF and guide.CHECK_SHA==before['sha256']
            and list(guide.KEYFRAMES)==before['guideFrames'],'Wrong corrected guide')
    check=_pinned(PROOF,before['sha256'])
    cfg=_pinned(ATTEMPT,before['attempt'])
    folder=W/STEM
    require(cfg==check['inputs'] and check['capture']==folder.as_posix()
            and cfg['plan']==study['draft'] and cfg['listening']==study['reference']
            and cfg['study']==study['study'] and check['sheets']==before['sheets']
            and sha(folder/'trace.jsonl')==check['trace']==before['trace']==guide.TRACE_SHA
            and sha(folder/'prop.json')==check['prop']==before['prop']
            and sha(folder.with_suffix('.jsonl'))==cfg['score']
            and (folder/'done.txt').read_text('utf8').strip()==cfg['engine']['version']+' 129',
            'Changed pilot capture')
    pins={**cfg['support'],'pilot112.py':cfg['driver'],'mine112.py':cfg['model'],
          **{name+'.txt':pin for name,pin in cfg['unity'].items()}}
    require(all(sha(P/k)==v for k,v in pins.items()),'Changed mine program')
    trace=[json.loads(line) for line in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    _technical(check,trace)
    return check


def _overview(doc,check):
    # Compare each receipt against the original camera and the exact authorized
    # glyph correction. Do not regenerate the manifest or any images here.
    require(doc['check']==guide.CHECK_SHA and doc['trace']==guide.TRACE_SHA
            and doc['driver']==sha(P/'guide112_v2.py') and doc['font']==check['inputs']['font']
            and doc['indices']==list(guide.KEYFRAMES) and doc['sampledOnly'] is True
            and not doc['humanApproved'] and not doc['visualReview'] and not doc['finalCapture']
            and (doc['width'],doc['canvas'],doc['insert'])==(375,1080,984)
            and set(doc['sheets'])=={'ko','en'} and all(map(_hash,doc['sheets'].values())),
            'Missing corrected KO/EN phone sheets')
    for i,row in zip(guide.KEYFRAMES,doc['frames'],strict=True):
        c=check['checks'][i]
        labels={lang:[line.replace('\u2212','-') for line in c['captions'][lang]] for lang in ('ko','en')}
        require(row==dict(frame=i,view=c['view'],id=c['id'],tick=c['tick'],
                          sha256=check['frames'][f'{i:05}.png'],captions=labels),
                (i,'Stale guide or wrong camera frame'))
        if i in (62,70):
            require(all('-' in pair[1] and '=' in pair[1] for pair in labels.values()),
                    'Check D8 subtraction in both languages')


def _review(pin,study,draft):
    """Future trial v2 must name the inventory hashes, all 55 bilingual lines,
    a title, holds=[], localReviewOnly, observation, guideNotes for ko and en,
    experiments[D#] (matchesExplanation, observation) and gameShots[G#]
    (window, startPts, stopPts, viewport, confirmed, localScopeChecked,
    observation, limits). Use one half-open, native-PTS interval per game shot.
    """
    review=_pinned(REVIEW,pin)
    fields={'n','draft','contactStudy','pilotCheck','guideCheck','fullFrameLog','guideFrames',
            'localReviewOnly','holds','observation','title','lines','guideNotes','experiments','gameShots'}
    require(fields<=review.keys(),'Incomplete V2 review')
    require(review['n']==112 and review['draft']==study['draft'] and review['contactStudy']==STUDY_SHA
            and review['pilotCheck']==guide.CHECK_SHA and review['guideFrames']==list(guide.KEYFRAMES)
            and review['localReviewOnly'] is True and review['holds']==[]
            and review['observation'].strip() and not review.get('publicUseConfirmed')
            and not review.get('humanApproved') and all(review['guideNotes'][k].strip() for k in guide.LANGS)
            and _hash(review['guideCheck']) and _hash(review['fullFrameLog']),
            'Await corrected bilingual guide inspection and resolution of holds')
    require(set(review['experiments'])==DEMO and set(review['gameShots'])==set(GAMES),
            'Missing experiment or game review')
    for k,item in review['experiments'].items():
        require(item['matchesExplanation'] is True and item['observation'].strip(),(k,'Review this scene'))
    for k,item in review['gameShots'].items():
        require(item['confirmed'] is True and item['localScopeChecked'] is True
                and item['observation'].strip() and item['limits'].strip(),(k,'Missing game observation'))
    _lines(review['lines'])
    title=review['title']
    tags=re.findall(r'(?<!\S)#\S+',title)
    require(len(title)<=100 and len(tags)==len(set(tags))==title.count('#')==5
            and title.split()[-5:]==tags and tags[-1]=='#'+draft['game'] and title.split()[0] not in tags,
            'Check title and five hashtags')
    return review


def _interval(name,item,shots):
    key=item['window']
    require(key in source.KEYS and key[:2]==name,'Choose one window per game shot')
    shot=shots[key]
    pts=shot['pts']
    a,b=item['startPts'],item['stopPts']
    require(shot['shot']==name and shot['cues']==list(GAMES[name])
            and item['viewport']==shot['viewport'] and all(type(t) is int for t in item['viewport'])
            and type(a) is int and type(b) is int
            and a in pts and b in pts+[shot['stopPts']] and a<b,
            (name,'Use the inspected square and exact PTS limits'))
    start,stop=pts.index(a),(pts+[shot['stopPts']]).index(b)
    selected=pts[start:stop]
    require(len(selected)>=len(GAMES[name]) and all(type(t) is int for t in selected)
            and all(y-x==1001 for x,y in zip(selected,selected[1:]+[b])),
            (name,'Review skipped or repeated display timestamps'))
    return dict(window=key,pts=selected,viewport=shot['viewport'],startPts=a,stopPts=b,
                timeBase=[1,30000],first=start,stop=stop)


def _cut(name,item,shots):
    part=_interval(name,item,shots)
    require(item['confirmed'] is True and item['localScopeChecked'] is True,'Unconfirmed candidate')
    return dict(clip=source.CLIP,sha256=source.SOURCE,start=part['startPts']/30000,
                end=part['stopPts']/30000,frames=len(part['pts']),cuts=[part],
                observation=item['observation'],limits=item['limits'],
                localScopeChecked=item['localScopeChecked'],confirmed=item['confirmed'],
                sourceAudio=False,publicApproval=False)


def _log(doc,study):
    ident=doc['identity']
    require(ident['method']==INSPECT_SHA and ident['observation']==STUDY_SHA
            and ident['source']==study['source'] and ident['clip']==study['clip']
            and ident['sourceAudio'] is False and ident['selected'] is False
            and doc['sourceRehashed'] is True and doc['decoded'] is True
            and source.output(ident)==LOG and doc['clock']['timeBase']==[1,30000]
            and set(doc['shots'])==set(source.KEYS)
            and source.digest(doc['shots'])==doc['shotsSha'],'Wrong game inspection')


def inventory():
    """Metadata only. No PNG, JPEG, audio, video or editor assets opened."""
    study,draft=_base()
    check=_camera(study)
    pending=[p.relative_to(ROOT).as_posix() for p in (OVERVIEW,LOG) if not p.is_file()]
    if not REVIEW.is_file():
        pending.append(REVIEW.name)
    try:
        if OVERVIEW.is_file():
            _overview(read(OVERVIEW),check)
        if LOG.is_file():
            _log(read(LOG),study)
        if REVIEW.is_file():
            review=_review(sha(REVIEW),study,draft)
            if OVERVIEW.is_file() and LOG.is_file():
                require(sha(OVERVIEW)==review['guideCheck'] and sha(LOG)==review['fullFrameLog'],
                        'Review no longer matches receipts')
                shots=read(LOG)['shots']
                for name in GAMES:
                    _cut(name,review['gameShots'][name],shots)
    except (ValueError,TypeError,KeyError,AttributeError) as error:
        pending.append(str(error))
    return dict(n=112,metadataOnly=True,draft=study['draft'],lines=len(draft['lines']),
                contactStudy=STUDY_SHA,stem=STEM,pilotCheck=guide.CHECK_SHA,cameraRows=258,
                guideFrames=list(guide.KEYFRAMES),clip=study['clip'],priorClip=study['priorClip'],
                guideCheck=sha(OVERVIEW) if OVERVIEW.is_file() else None,
                fullFrameLog=sha(LOG) if LOG.is_file() else None,
                review=sha(REVIEW) if REVIEW.is_file() else None,pending=pending,
                existing=[p.name for p in (PLAN,TRIAL,BRIDGE,ARCHIVE,ROOT/'voice-start-1.json',A/'112')
                          if p.exists()])


def _files(root,pins):
    for name,pin in pins.items():
        path=root/name
        require(path.resolve()==path and path.is_relative_to(root) and sha(path)==pin,'Changed '+name)


def documents(review_sha):
    """Validate a future reviewed selection. Return only in-memory proposals.

    Unlike inventory(), this rehashes existing artwork, assets and source bytes.
    There is no lock command or file writer here.
    """
    source.active()
    study,plan=_base()
    check=_camera(study)
    review=_review(review_sha,study,plan)
    overview=_pinned(OVERVIEW,review['guideCheck'])
    _overview(overview,check)
    log=_pinned(LOG,review['fullFrameLog'])
    _log(log,study)
    cuts={name:_cut(name,review['gameShots'][name],log['shots']) for name in GAMES}
    identity,requests=source.prepare()
    require(source.output(identity)==LOG and source.verify(LOG,identity,requests)>0,
            'Recheck all dense pages and boundary frames')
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
    return {PLAN:plan,TRIAL:trial,BRIDGE:bridge}


def proposal(review_sha):
    return documents(review_sha)[PLAN]


if __name__=='__main__':
    if sys.argv[1:] not in ([],['check']):
        raise SystemExit('Read-only inventory. No lock or media command.')
    print(json.dumps(inventory(),ensure_ascii=False,indent=2))
