"""Forza #117. Build a local narration proposal from existing evidence, without opening media.

Only --lock creates new catalog files. The earlier sibling edit, measured Unity
inputs and contact-sheet reviews remain separate from the new narration plan.
"""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
from itertools import groupby
from pathlib import Path
import sys

from bind115 import data, local, signature
import decisions
import exposure_cues117 as guides
import prep117_states as states
from prep115 import voice_profile
import revision_windows117 as windows
from revision_windows117 import catalog, checked, field, require
from series import D, P, R, W, disk, guard, read, reserve, sha

Q, RAW = states.Q, states.REPORT
HOME = D/'audio/117'
PLAN, PILOT, TRIAL = P/'plans/117.json', Q/'pilot.json', P/'trials/117.json'
LINK = Q/'exposure117-lesson-v2.json'
CODE, CLIP, SIZE, DRAFT = windows.LESSONS[117]
GAME = D/'game'/CLIP
STUDY = P/'trials/117-revision-field-v1.json'
FIELD = Q/'revision-source-eej5sBg9_fQ-5963308ba2f3cef0'
RECEIPT = Q/'local-source-c17d13f1ee0d54f5.json'
FIELD_PIN = 'b165bec92015462373ab6435706c7b8bc99a56d3e235c3a69b1e847779c20bc1'
COPY_PIN = 'bf81f4f483f2b7fcfdec3ed5bffdfa3e641855326fd57fa627d8f1fb528c5797'
METHODS = {
    'revision_windows117.py':'589f899a0ec250a66feb5f0e1e159123fc1a4791def4dc3b1fa6d486b9563984',
    'prep117_states.py':'4c17c5d408a53452b40511c1bfc40383bc0c78071bf0021ed64125c7bc40954c',
    'exposure_cues117.py':'32040ca98c5332f3d810d8d108fdfe5e2292d34422fafb8735f9e68495dc5e62',
    'sibling_manifest.py':'cfc6ea0b2432cefed9228d077f510ae585c7409039312b27730ae08cdd17a451',
    'decisions.py':'043b47dc710f0db3a0c41fd242205c244d1795ce3ddb904b67e29291823e2ea6',
    'prep115.py':'60582e59a4600f38a498edcc1de70aac65a3cba7fe006be84c162c331e889e50',
    'bind115.py':'a2f6a81b86eda603ca9838351cb2f497312d8995d7cca1c37664d55a71417691',
}
# Native indices of reviewed samples, not inferred narration or subtitle times.
TARGETS = {'G1':('G1',2,29143),'G2':('G2',29,36637),'G3':('G3c',70,23394)}


def scope(n=117):
    entries,old,claims,records,pending = catalog.scope()
    require(__debug__ and n==117 and n in pending and n not in old and n in records
            and claims[n]['state']=='local-final-review' and entries[n]['refs']==[CODE]
            and not any(p.exists() for p in (P/'delivery/117.json',D/'output/117',W/'remaining98.stop')),
            'Expected an unfinished revision with a protected sibling')


def free():
    for path in (PLAN,PILOT,TRIAL,LINK,HOME,D/'output/117',P/'delivery/117.json'):
        local(path,D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(),f'Review {path}')
    require(not any(Q.glob('voice-*.json')),'Prior recording evidence')


def paragraphs(plan):
    groups = []
    for shot,rows in groupby(plan['lines'],key=lambda r:r['shot']):
        cues = list(rows)
        text = ' '.join(c['ko'].strip() for c in cues)
        groups.append(dict(id=f's{len(groups)+1:02}',shot=shot,cues=cues,text=text,
                           textSha=hashlib.sha256(text.encode()).hexdigest()))
    order = ['G1',*[f'D{i}' for i in range(1,7)],'G2',*[f'D{i}' for i in range(7,17)],'G3']
    require([g['shot'] for g in groups]==order and [c['id'] for c in plan['lines']]==list(range(1,72))
            and all(c['ko'].strip() and c['en'].strip() for c in plan['lines']),'Interrupted narration')
    return groups


def observation(draft):
    """Recheck the original observation without running the pre-lock pending check."""
    note = checked(STUDY,FIELD_PIN)
    copy = checked(RECEIPT,COPY_PIN)
    log = checked(local(FIELD/'frames.json',Q),note['proof'])
    prior = catalog.SIBLING/'plans/117.json'
    orig = checked(prior,log['priorPlan'])
    record = checked(catalog.SIBLING/'records/117.json',log['priorRecord'])
    edit = checked(catalog.ROOT/'work/117/edit.json',log['priorEdit'])
    review = checked(windows.REVIEW,log['review'])
    story, = [r for r in review['rows'] if r['n']==117]
    require(log['priorPlan']==record['planSha']==edit['planSha'] and record['shots']==edit['shots']
            and review['queueSha']==catalog.QUEUE and not any(CLIP in p.read_text('utf-8-sig')
            for root in (P,catalog.SIBLING) for p in (root/'plans').glob('*.json') if p not in (prior,PLAN)),
            'Changed sibling or shared local cut')
    media = windows.provenance(117,draft,story,orig,record)
    archive = Path(media['archive'])
    current = local(GAME/'game.mp4',D)
    require(current==Path(media['sourcePath']) and not current.samefile(archive)
            and copy['source']==archive.parent.as_posix() and copy['target']==GAME.as_posix()
            and copy['files']=={'game.mp4':media['source'],'evidence.json':media['evidence']}
            and copy['proof']==note['proof'] and copy['samples']==FIELD_PIN
            and copy['driver']==sha(P/'local_sources117.py') and copy['bytes']==SIZE
            and RECEIPT.name=='local-source-'+field.digest(copy)[:16]+'.json',
            'Recheck independent catalog copy')
    # The observation was made on the identical archive before the catalog copy existed.
    info = {k:log[k] for k in ('n','game','draft','base','review','priorPlan','priorEdit','priorRecord',
                               'requests','coverSearch','inspect','method','driver','guardFrames',*media,*field.FLAGS)}
    requests = windows.requests(117,draft,draft,story,orig,edit,media['secondsRecord'])
    require(windows.target(info)==FIELD and Path(note['log'])==FIELD/'frames.json'
            and log['requests']==requests and log['driver']==METHODS['revision_windows117.py']
            and all(log[k]==v for k,v in dict(media,sourcePath=media['archive'],**field.FLAGS).items())
            and note['draft']==log['draft']==DRAFT and note['source']==log['source']
            and note['credit']==log['credit'] and note['sampledOnly'] and not note['finalIntervalsSelected']
            and log['sourceRehashed'] and log['decoded'] and not any(log['cadenceExceptions'].values()),
            'Changed source provenance or clock')
    cuts = windows.cuts(info,log['clock'])
    rows = log['shots']
    require(set(rows)==set(cuts)==set(note['sheets']) and field.digest(rows)==log['shotsSha'],'Shot inventory')
    windows.compare(rows)
    for tag,row in rows.items():
        sample = note['sheets'][tag]
        ids = row['detailIndices']
        require(read(local(FIELD/(tag+'.json'),Q))==row and all(row[k]==v for k,v in cuts[tag].items())
                and sample['path']==row['detail'] and sample['sha256']==row['detailSha']
                and sample['frameRange']==[row['firstFrame'],row['endExclusive']]
                and sample['viewport']==row['viewport'] and sample['nativeIdenticalPairs']==0
                and sample['samples']==[row['firstFrame']+j for j in ids]
                and sample['samplesPts']==[row['pts'][j] for j in ids],f'Check {tag} samples')
    cover = note['coverCandidate']
    row = rows['cover']
    i = cover['frame']-row['firstFrame']
    require(cover['frame']==row['targetFrame']==29142 and cover['pts']==row['pts'][i]==7460352
            and cover['rgbSha']==row['pixels'][i] and not note['coverSelected'],'Cover is only a crop candidate')
    return note,log,cuts


def games(draft,note,log):
    require(note['sampledShotPreference']=={n:t[0] for n,t in TARGETS.items()}
            and log['clock']['timeBase']==note['clock']==[1,15360],'Unexpected crop or time base')
    shots = {}
    for name,(tag,cue,frame) in TARGETS.items():
        row = log['shots'][tag]
        a,b = row['firstFrame'],row['endExclusive']
        pts = row['pts']
        require(row['shot']==name and row['viewport']==[260 if name=='G3' else 420,0,1080,1080]
                and pts==log['clock']['packetPts'][a:b]==list(range(a*256,b*256,256))
                and row['stopPts']==log['clock']['packetPts'][b]==b*256
                and frame in note['sheets'][tag]['samples'] and cue in row['cues']
                and row['cues']==[x['id'] for x in draft['lines'] if x['shot']==name],
                'Wrong game address '+name)
        cut = dict(window=tag,first=0,stop=len(pts),sourceFrames=[a,b],viewport=row['viewport'],
                   start=pts[0]/15360,end=row['stopPts']/15360,pts=pts,timeBase=note['clock'],frames=len(pts))
        field.disjoint(cut['start'],cut['end'],shots.values())
        anchor = dict(id=cue,spokenKo=draft['wordCandidates'][cue-1]['phrase'],
                      sourceFrame=frame,sourcePts=pts[frame-a])
        shots[name] = dict(clip=CLIP,sha256=note['source'],start=cut['start'],end=cut['end'],frames=len(pts),
                           cuts=[cut],anchors=[anchor],cues=row['cues'],credit=note['credit'],
                           observation=note['observations'][name],guide=draft['gameCandidates'][name]['guide'],
                           confirmed=True,localScopeChecked=True,trimAfterVoice=True,
                           finalIntervalsSelected=False,sourceAudio=False,publicApproval=False)
    shots['G3']['pointerFrames'] = [23394,23585]  # Half-open. Hide before the car leaves the left edge.
    return shots


def cards():
    review = checked(states.REVIEW,states.REVIEW_SHA)
    for folder,pin in review['versions']:
        base = local(Q/folder,Q)
        proof = checked(base/'proof.json',pin)
        require(proof['draft']==DRAFT and proof['trial']==review['baseSha']
                and set(proof['sheets'])=={f'panel-{n:02}.png' for n in range(11)}
                and not proof['actualWordTiming'],'Changed 375 px guide evidence')
        yield base,proof


def parts(draft,raw,proof):
    """The old trial supplies geometry, the final card pairs supply reviewed cue routing."""
    groups = {}
    rows = raw['checks']
    require(len(rows)==len(raw['frames'])==134 and len(proof['rows'])==126,'Trial or guide count')
    for i,(demo,view) in enumerate(zip(draft['experiments'],draft['pilot117_v3']['viewRanges'],strict=True),1):
        shot,ids = demo['shot'],demo['cues']
        a,b = view['trialFrames']
        keys = [[r['id'],r['tick'],r['frame']] for r in rows[a:b]]
        guide = [[r['cue'],r['spoken'],r['frame'],r['prior']] for r in proof['rows'] if r['cue'] in ids]
        require(view['shot']==shot==f'D{i}' and ids==list(range(view['cueIds'][0],view['cueIds'][1]+1))
                and sorted({k[0] for k in keys})==ids and [k[2] for k in keys]==list(range(a,b))
                and all(r['view']==i and r['lanes'] for r in rows[a:b])
                and [r[:2] for r in guide]==[[j,s] for j in ids for s in (False,True)],'Check '+shot)
        groups[shot] = dict(engine='Unity',cues=ids,keys=keys,guidePairs=guide,
                            observation=demo['priorEvidence']['observation'])
    require(len(groups)==16 and groups['D10']['guidePairs'][-4:]==[
                [45,False,78,None],[45,True,78,72],[46,False,78,72],[46,True,78,72]]
            and [x[2] for x in groups['D15']['guidePairs'][:4]]==[116,116,116,121],
            'Changed star comparison or early shutter switch')
    return groups


def build():
    disk()
    scope()
    require(all(sha(P/k)==v for k,v in {**METHODS,**windows.METHODS}.items()),'Review binding methods')
    model = states.plan()  # Checks axes, scores, traces and candidate words, never native media.
    draft = checked(states.DRAFT,DRAFT)
    raw = checked(RAW,model['inputs']['pilot'])
    cfg = raw['inputs']
    lead = checked(P/'trials/117-lead.json',cfg['study'])
    survey = read(Q/'reference-survey.json')[CODE]
    require(lead['referenceStudy']['sources']==survey and len(survey['times'])==64
            and lead['fullAudioReviewedByAssistant'] and len(draft['refmap'][CODE])==8
            and survey['source']==draft['reference']['videoRecordSha']
            and cfg['plan']==draft['pilot117_v3']['inputDraftSha']==sha(P/'drafts/117-pilot.json')
            and cfg['assets']==lead['hashes']['assets'] and cfg['baseDriver']==sha(P/'pilot117.py')
            and cfg['previousVerifier']==sha(P/'pilot117_v2.py')
            and not cfg['gameplayIncluded'] and not raw['flags'],'Reference or pilot changed')
    paragraphs(draft)
    phrases = guides.phrases(draft)
    note,log,_ = observation(draft)
    base,proof = list(cards())[-1]
    tests = parts(draft,raw,proof)
    plan = deepcopy(draft)
    del plan['gameCandidates']
    plan.update(status='locked',approvedForNarration=True,scriptLocked=True,selected=True,
                pilotAccepted=True,trialComplete=True,story=DRAFT,gameShots=games(draft,note,log),
                gameEvidence=dict(study=FIELD_PIN,frames=note['proof'],receipt=COPY_PIN),
                coverCandidate=note['coverCandidate'],coverSelected=False,finalIntervalsSelected=False,
                guideEvidence=dict(**model['inputs'],driver=METHODS['exposure_cues117.py'],
                                   beforeResult=[dict(id=i,first=first,result=result)
                                                 for i,(result,first) in phrases.items() if first]),
                notes=[draft['notes'][-1],note['action'],note['coverNote'],
                       '실측한 어절에서 세 구간을 원속도로 자른다. 왼쪽 차를 가리키는 구간은 원본 23394~23584번 안에 둔다.',
                       '시험 시연과 수정 안내의 두 상태를 대조했다. 발화 시점, 연속 동작과 최종 표지는 아직 검수 전이다.'])
    plan['gameSource'].update(file=(GAME/'game.mp4').as_posix(),archive=log['archive'],
                              check='무음 FHD 자료의 프레임 시각과 표본 구도를 대조했다. 최종 시간은 녹음 후 맞춘다.')
    for demo in plan['experiments']:
        demo.update(engineVersion=cfg['engine']['version'],recording='Yamyam117.Exposure117.RunV3',
                    newTrialRequired=False,settings='실측 기준은 원본 1080픽셀이다. 안내를 붙이기 전 센서 값을 쓴다.')
        if demo['shot']=='D10':
            demo['priorEvidence']['pilotFrames'] = [78]
    env = decisions.inventory()
    require(all(x['inputsFound'] for x in decisions.check(117,plan,env)) and env['Unity']==cfg['engine'],
            'Review engine or inputs')
    pin = signature(plan)
    diag = dict(path=RAW.name,sha256=model['inputs']['pilot'])
    link = dict(n=117,role='pilot-binding',capture=raw['capture'],frames=raw['frames'],trace=raw['trace'],
                inputs=dict(plan=pin,assets=cfg['assets']),originalPlan=cfg['plan'],diagnostics=diag,
                guide=base.name,guidePins=model['inputs'],guideReview=states.REVIEW_SHA,
                pending=dict(score=model['scoreSha256'],poses=len(model['toFilm']),traceRows=model['traceRows']),
                sampledOnly=True,actualWordTiming=False,finalCapture=False,humanApproved=False,localReviewOnly=True)
    capture = dict(path=LINK.name,sha256=signature(link))
    for test in tests.values():
        test.update(matchesExplanation=True,capture=capture,diagnostics=diag)
    bridge = dict(n=117,lessonSha=DRAFT,planSha=pin,experiments=tests,rawPilot=diag,originalPilotPlan=cfg['plan'],
                  gameWindows=note['proof'],guide=states.REVIEW_SHA,localReviewOnly=True,
                  humanApproved=False,finalCapture=False)
    extra = [dict(path=FIELD.name+'/'+note['sheets'][tag]['path'],title=name+' · 실제 게임',
                  sha256=note['sheets'][tag]['sha256']) for name,(tag,_,_) in TARGETS.items()]
    trial = dict(n=117,plan=pin,lockedPlan=pin,pilotSha=signature(bridge),proof=LINK.name,sha256=capture['sha256'],
                 extra=extra,samples={'00072.png':'별까지 흐린 상태','00078.png':'별 끝 복원',
                                      '00116.png':'흔적 6도와 3도','00121.png':'둘 다 3도'},
                 observation='같은 시각의 별과 기둥을 비교한다. 한 장의 간격과 그중 빛을 담은 시간을 나눠 본다.',
                 remaining='49·61·62번 두 어절과 64번 전환, 실황 표식과 30·60장 움직임을 완성 화면에서 확인한다.',
                 localOnly=True,humanApproved=False,fullFilm=False)
    return {LINK:link,PILOT:bridge,TRIAL:trial,PLAN:plan}


def inventory():
    """List recorded hash expectations. No media reads until exclusive verification."""
    raw = read(RAW)
    cfg = raw['inputs']
    survey = read(Q/'reference-survey.json')[CODE]
    copy = checked(RECEIPT,COPY_PIN)
    old = W/('exposure117-'+cfg['previous'])
    files = {R/k:h for k,h in checked(states.DRAFT,DRAFT)['inputsSha256'].items()}
    files.update({GAME/'game.mp4':copy['files']['game.mp4'],Path(copy['source'])/'game.mp4':copy['files']['game.mp4'],
                  Q.parent/'reference/chunks/B70-scene.wav':survey['audio'],
                  D.parents[1]/'shorts-game-dev-catalog/v1/work/B70.analysis.mp4':survey['source'],
                  Path('C:/Windows/Fonts/malgunbd.ttf'):cfg['font'],old/'trace.jsonl':cfg['previousTrace'],
                  Q/(old.name+'-attempt.json'):cfg['previousAttempt']})
    require(set(raw['frames'])=={p.name for p in states.PILOT.glob('*.png')},'Native frame inventory')
    for root,items in [(states.PILOT,raw['frames']),(Q,raw['sheets']),(old,cfg['previousFrames']),
                       *((base,proof['sheets']) for base,proof in cards())]:
        files.update({local(root/k,D):v for k,v in items.items()})
    return files


@contextmanager
def exclusive():
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason()
            and not any((catalog.ROOT/'work').glob('*worker.json')),'Busy')
    with reserve('117-local-source-verification'):
        def check():
            windows.rev.active(g)
            scope()
            require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                            for p in g.psutil.process_iter(['name']))
                    and not any((catalog.ROOT/'work').glob('*worker.json')),'External worker or editor')
        check()
        _,log,cuts = observation(checked(states.DRAFT,DRAFT))
        field.verify(FIELD,{k:v for k,v in log.items() if k not in ('shots','shotsSha')},cuts)
        for j,(path,pin) in enumerate(inventory().items()):
            if not j%32 or path.suffix=='.mp4':
                check()
            require(path.is_file() and not path.is_symlink() and sha(path)==pin,'Changed '+path.name)
        check()
        yield check


def inspect_locked():
    expected = build()
    for path,obj in expected.items():
        local(path,D if path.is_relative_to(D) else P)
        require(sha(path)==signature(obj),'Changed binding '+path.name)
    return dict(n=117,planSha=sha(PLAN),pilotSha=sha(PILOT),trial=sha(TRIAL),story=DRAFT,
                channel=voice_profile(),scenes=paragraphs(expected[PLAN]))


def verify_locked():
    proposal = inspect_locked()
    with exclusive() as check:
        decisions.check(117,read(PLAN),decisions.inventory(),lock=True)
        require(proposal==inspect_locked(),'Lock changed')
        check()
    return proposal


def save(driver,plan,pilot):
    free()
    docs = build()
    require(sha(Path(__file__))==driver and signature(docs[PLAN])==plan and signature(docs[PILOT])==pilot,
            'Proposal changed')
    voice_profile()
    with exclusive() as check:
        require(docs==build() and driver==sha(Path(__file__)),'Changed input')
        free()
        check()
        for path,obj in docs.items():
            with path.open('xb') as f:
                f.write(data(obj))
            require(sha(path)==signature(obj),'Incomplete '+path.name)
        decisions.check(117,docs[PLAN],decisions.inventory(),lock=True)
        check()
        return inspect_locked()


if __name__=='__main__':
    if len(sys.argv)==1:
        free()
        docs = build()
        print('Proposed only',sha(Path(__file__)),signature(docs[PLAN]),signature(docs[PILOT]))
    elif len(sys.argv)==5 and sys.argv[1]=='--lock':
        print('Local lock',save(*sys.argv[2:])['planSha'])
    else:
        raise SystemExit('Preview, then --lock DRIVER PLAN PILOT')
