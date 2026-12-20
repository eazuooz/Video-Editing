"""110 pre-narration checks. The CLI only inventories existing records.

The future guarded voice job supplies the SHA of a separate V2 review. That
record binds the final bilingual lines to observed V2 frames and both silent
excerpts. Neither the V1 study nor a successful automatic check can replace it.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import decisions
import flight110 as flight
import pilot110_v2 as pilot
import select110 as select
from series import A, P, Q, W, read, sha


ROOT = Q/'110'
DRAFT = P/'drafts/110-pilot.json'
ARCHIVE = P/'drafts/110-preflight.json'
STORY = P/'drafts/110-story-v1.json'
STORY_SHA = '36a894e57b94a54346b6df7b246d3648447e583b9c2caa420e5c24368807544c'
STUDY, STUDY_SHA = flight.STUDY, flight.STUDY_SHA
REVIEW = P/'trials/110-observation-v2.json'
STEM = 'attic110-v2-553a5689e4706ac9'
PROOF = ROOT/(STEM+'-check.json')
ATTEMPT = ROOT/(STEM+'-attempt.json')
PLAN = decisions.planpath(110)
TRIAL = P/'trials/110.json'
BRIDGE = ROOT/'pilot.json'
START = ROOT/'voice-start-1.json'
DEST = A/'110'
GUIDES = tuple(f'{STEM}-guide-{i:02}.png' for i in range(3))
SHEETS = tuple(f'{STEM}-sheet-{i:02}.png' for i in range(9))
DEMO = {f'D{i}' for i in range(1,13)}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def serialized(value):
    return (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()


def digest(value):
    return sha256(serialized(value)).hexdigest()


def _pinned(path, pin):
    require(isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin), 'Need a full review SHA')
    raw = path.read_bytes()
    require(sha256(raw).hexdigest()==pin, 'Changed '+path.name)
    return json.loads(raw)


def _lines(lines, bilingual):
    require(len(lines)==59, 'Expected 59 lines')
    for i,line in enumerate(lines,1):
        require(type(line['id']) is int and line['id']==i and line['shot']==flight.LINES[i]
                and line['ko'].strip() and (not bilingual or line['en'].strip()),
                (i,'Check line, language and shot'))


def _base():
    if not __debug__:
        raise RuntimeError('Use the checked interpreter')
    story = _pinned(STORY,STORY_SHA)
    for name,pin in story['sha256'].items():
        require(sha(P/name)==pin,'Revisit '+name)
    study = _pinned(STUDY,STUDY_SHA)
    draft = _pinned(DRAFT,study['draft'])
    lead = _pinned(P/'trials/110-lead.json',study['study'])
    require(draft['n']==story['n']==study['n']==110 and draft['status']==story['status']=='draft'
            and draft['study']==study['study'] and lead['code']=='B58'
            and lead['fullAudioReviewedByAssistant'] is True
            and lead['referenceStudy']['source']==study['reference']
            and draft['clip']==study['clip']==story['clip']==lead['id']
            and study['pilotReview']['accepted'] is False and study['pilotReview']['flags']==108
            and not study['selected'] and not story['scriptLocked'], 'Wrong 110 candidate lineage')
    _lines(draft['lines'],True)
    _lines(story['lines'],False)
    require(all(r['inputsFound'] and r['engine']=='Unity'
                for r in decisions.check(110,draft,decisions.inventory())), 'Missing engine or prop')
    flight.packets()
    return study,draft


def _technical(check):
    cfg = check['inputs']
    poses = list(pilot.pilot())
    require(cfg.get('observation')==STUDY_SHA and cfg.get('history')==pilot.oldCheck
            and cfg['driver']==sha(P/'pilot110_v2.py') and cfg['count']==len(poses)==108
            and check['flags']==[] and check['sampledOnly'] is True
            and check['finalCapture'] is False and check['phoneWidth']==375
            and check['guideFrames']==list(pilot.guide.KEYS)
            and set(check['sheets'])==set(GUIDES+SHEETS)
            and set(check['frames'])=={f'{j:05}.png' for j in range(108)}, 'Incomplete upright pilot')
    for i,(probe,pose) in enumerate(zip(check['checks'],poses,strict=True)):
        require((probe['frame'],probe['id'],probe['tick'])==(i,pose['id'],pose['tick'])
                and 2.62<=probe['barrelDepth']<=3.82 and 5.75<=probe['mirrorDepth']<=6.00001,
                (i,'Check upright readback'))
        if pose['id'] in (28,51,54,57):
            pair = probe['redBandContrast']
            require(len(pair)==2 and (min(pair)>=22 if pose['id'] in (28,54) else max(pair)<=16),
                    (i,'Check both shadow contrasts'))


def inventory():
    """Metadata only. Never selects, proposes, stages, hashes video or creates an output."""
    study,draft = _base()
    pending = [p.name for p in (ATTEMPT,PROOF,REVIEW) if not p.is_file()]
    if PROOF.is_file():
        try:
            _technical(read(PROOF))
        except (ValueError,KeyError,TypeError) as exc:
            pending.append(str(exc))
    if REVIEW.is_file():
        try:
            review = _review(sha(REVIEW),study,draft)
            if PROOF.is_file() and review['pilotCheck']!=sha(PROOF):
                pending.append('V2 review references another capture')
        except (ValueError,KeyError,TypeError,AttributeError) as exc:
            pending.append(str(exc))
    return dict(n=110,draft=study['draft'],story=STORY_SHA,lines=len(draft['lines']),
                contactStudy=STUDY_SHA,fullFrameLog=flight.LOG_SHA,
                gameFrames=flight.TOTALS,priorFlags=study['pilotReview']['flags'],
                stem=STEM,guideFrames=list(pilot.guide.KEYS),pending=pending,
                pilotCheck=sha(PROOF) if PROOF.is_file() else None,
                review=sha(REVIEW) if REVIEW.is_file() else None,
                existing=[p.name for p in (ARCHIVE,BRIDGE,TRIAL,PLAN,START,DEST) if p.exists()],
                metadataOnly=True)


def _title(title,game):
    tags = re.findall(r'(?<!\S)#\S+',title)
    require(len(title)<=100 and len(tags)==len(set(tags))==5 and title.split()[-5:]==tags
            and tags[-1]=='#'+game and title.split()[0] not in tags, 'Check title and five trailing tags')


def _review(pin, study, draft):
    """Require explicit reviewed wording and observations. Never infer a missing verdict.

    The V2 reviewer supplies the SHA fields echoed by inventory(), n, title,
    59 lines (id, shot, ko, en), guideFrames, localReviewOnly, holds and a
    summary observation. Each experiments[D#] has observation and
    matchesExplanation. Each gameShots[G#] has confirmed, localScopeChecked,
    observation and limits, for the complete viewport and range in fullFrameLog.
    """
    review = _pinned(REVIEW,pin)
    required = {'n','draft','story','contactStudy','fullFrameLog','pilotCheck','guideFrames',
                'localReviewOnly','holds','observation','title','lines','experiments','gameShots'}
    require(required<=review.keys(), 'Incomplete V2 review')
    require(review['n']==110 and review['draft']==study['draft'] and review['story']==STORY_SHA
            and review['contactStudy']==STUDY_SHA and review['fullFrameLog']==flight.LOG_SHA
            and review['localReviewOnly'] is True and review['holds']==[]
            and all(type(f) is int for f in review['guideFrames'])
            and review['guideFrames']==list(pilot.guide.KEYS) and review['observation'].strip(),
            'Await all 375 px samples and explicit resolution of holds')
    require(set(review['experiments'])==DEMO and set(review['gameShots'])==set(flight.GAMES),
            'Missing game or demonstration review')
    for name,item in review['experiments'].items():
        require(item['matchesExplanation'] is True and item['observation'].strip(),
                (name,'Unresolved visual explanation'))
    for name,item in review['gameShots'].items():
        require(item['confirmed'] is True and item['localScopeChecked'] is True
                and item['observation'].strip() and item['limits'].strip(),
                (name,'Await local game selection and limits'))
    _lines(review['lines'],True)
    _title(review['title'],draft['game'])
    return review


def _pilot(review):
    check = _pinned(PROOF,review['pilotCheck'])
    _technical(check)
    # The full preflight rechecks media, assets and reference files. Never call
    # prepare() from the metadata inventory or use verify() to regenerate sheets.
    key,cfg,_,_ = pilot.prepare()
    folder = W/STEM
    require('attic110-v2-'+key==STEM and read(ATTEMPT)==check['inputs']==cfg
            and folder.resolve()==folder and Path(check['capture'])==folder
            and sha(folder.with_suffix('.jsonl'))==cfg['score']
            and sha(folder.with_suffix('.txt'))==cfg['settings']
            and (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} 108"
            and sha(folder/'geometry.txt')==check['geometry'] and sha(folder/'trace.csv')==check['trace'],
            'Changed V2 capture or trace')
    for root,files in ((folder,check['frames']),(ROOT,check['sheets'])):
        for name,pin in files.items():
            path = root/name
            require(path.resolve()==path and sha(path)==pin,'Changed '+name)
    return check


def source_cuts(study, draft, review):
    """No inferred choices. Validate both full native windows and the actual reviewed selections."""
    log = _pinned(flight.LOG,flight.LOG_SHA)
    select.verify(flight.LOG.parent,{},select.prepare())
    require(sha(P/'select110.py')==log['method'] and sha(select.EVIDENCE)==study['evidence']
            and sha(select.SOURCE)==study['source'] and draft['clip']==study['clip']==log['clip'],
            'Recheck the recorded source')
    require(all(sha(flight.LOG.parent/k)==h for k,h in study['frameReview']['sheets'].items()),
            'Changed contact sheet')
    result = {}
    for name in flight.GAMES:
        row = log['shots'][name]
        note = review['gameShots'][name]
        part = dict(window=name,pts=row['pts'],viewport=row['viewport'],
                    anchors=study['frameReview']['shots'][name]['anchors'])
        take = dict(clip=draft['clip'],sha256=study['source'],start=row['start'],end=row['end'],
                    frames=len(row['pts']),cuts=[part],observation=note['observation'],limits=note['limits'],
                    localScopeChecked=note['localScopeChecked'],confirmed=note['confirmed'],
                    publicApproval=False,sourceAudio=False)
        flight.timeline_clips(name,take,log)
        result[name] = take
    return result


def documents(review_sha):
    """Return only in-memory documents, after the future V2 receipts exist."""
    select.active()
    study,plan = _base()
    review = _review(review_sha,study,plan)
    check = _pilot(review)
    cuts = source_cuts(study,plan,review)
    del plan['gameCandidates']
    plan.update(status='locked',title=review['title'],priorPlanSha=study['draft'],
                contactStudy=STUDY_SHA,visualStudy=review_sha,trialComplete=True,
                gameShots=cuts,credit=study['credit'])
    for row,choice in zip(plan['lines'],review['lines'],strict=True):
        row.update(ko=choice['ko'],en=choice['en'])
    env = decisions.inventory()
    target = dict(path=PROOF.name,sha256=review['pilotCheck'])
    experiments = {}
    for demo in plan['experiments']:
        name = demo['shot']
        item = review['experiments'][name]
        note = item['observation']
        demo.update(pilot=note,result=note,engineVersion=env['Unity']['version'],
                    recording='Yamyam110V2.AtticLab110.Run · 1080×1080',
                    settings='다락 시험 촬영 108장과 폭 375픽셀 표본, 동일 시각의 다섯 측정점')
        experiments[name] = dict(engine='Unity',observation=note,matchesExplanation=item['matchesExplanation'],
                                 capture=target,diagnostics=target)
    require(all(c['inputsFound'] and c['engine']=='Unity' for c in decisions.check(110,plan,env)),
            'Missing engine or shared prop')
    bridge = dict(planSha=digest(plan),originalPilotPlan=study['draft'],experiments=experiments)
    rows = list(pilot.pilot())
    samples = {f'{i:05}.png':f"D{rows[i]['view']} · {rows[i]['id']} + {rows[i]['tick']}"
               for i in review['guideFrames']}
    extra = [dict(path=name,sha256=check['sheets'][name],title=f'375px · {i+1}')
             for i,name in enumerate(GUIDES)]
    for name,sig in study['frameReview']['sheets'].items():
        extra.append(dict(path=flight.LOG.parent.name+'/'+name,sha256=sig,title=name))
    trial = dict(n=110,plan=study['draft'],lockedPlan=bridge['planSha'],pilotSha=digest(bridge),
                 proof=PROOF.name,sha256=target['sha256'],review=review_sha,samples=samples,extra=extra,
                 observation=review['observation'],remaining='음성 제작과 전구간 청취, 본촬영과 완성본 검수 전이다.',
                 localOnly=True,humanApproved=False,fullFilm=False)
    return {BRIDGE:bridge,TRIAL:trial,PLAN:plan}


def proposal(review_sha):
    return documents(review_sha)[PLAN]


def _reserved(expected_plan):
    # Like voice106, the guarded narrator places these two records before
    # publishing the plan so the generic queue cannot seize the new episode.
    start = read(START)
    require(start['n']==110 and start['plan']==expected_plan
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
    plan,key = narrate.locked(110)
    require(key==expected_plan and dashboard.samples(dict(draft=plan,sha256=key)),
            'Check narration bridge and trial links')
    return key


if __name__=='__main__':
    if sys.argv[1:] not in ([],['check']):
        raise SystemExit('Read-only inventory. Use a separately guarded voice job for locking.')
    print(json.dumps(inventory(),ensure_ascii=False,indent=2))
