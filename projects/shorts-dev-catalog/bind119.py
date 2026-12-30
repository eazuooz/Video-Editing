"""TABS narration proposal. Metadata by default. Only --lock verifies media and creates records.

The original drafts, legacy game searches and measured solver traces stay untouched.
A narration lock cannot serve as proof of guide readability, playback or final capture.
"""
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
import sys

from bind115 import data, local, signature
import decisions
import landing119
from prep115 import voice_profile
import prep119 as prep
import revision_windows117 as obs
from revision_windows117 import catalog, checked, field, require
from series import D, P, R, W, disk, guard, read, reserve, sha
import state_map119 as states

Q, HOME = prep.Q, D/'audio/119'
PLAN, PILOT, TRIAL = P/'plans/119.json', Q/'pilot.json', P/'trials/119.json'
LINK, RAW = Q/'impact119-lesson-v2.json', Q/(states.PILOT.name+'-check.json')
CODE, CLIP, SIZE, DRAFT = obs.LESSONS[119]
GAME, ARCHIVE = D/'game'/CLIP, catalog.ROOT/'game'/CLIP
FIELD = Q/'revision-source-ColqWCqbJhs-5721427f11f541ea'
STUDY, ENDING = P/'trials/119-revision-field-v1.json', P/'trials/119-landing-selection-v1.json'
RECEIPT = Q/'local-source-aa1e939d18490a2f.json'
FIELD_PIN = 'a273566a4ea517d3996deb945078b08b00ec13884f3f8c9ea70af9d31aadfa54'
END_PIN = '8f093b478b9bb7009a5727022025e8799d1780418962b0068b72137b312bc9df'
COPY_PIN = '8d0b8d545b948ba40c16db58679c2917ed82e835c37779d847598ba6ca3432c7'
SCREEN_EN = ('See the legs?', 'Different directions.')
METHODS = {
    'revision_windows117.py':'589f899a0ec250a66feb5f0e1e159123fc1a4791def4dc3b1fa6d486b9563984',
    'landing119.py':'34523fd478188383bb8a0e9849d29385539a8a80f4635f9b56f6c17d624020ff',
    'state_map119.py':'e4c79708f0235be983afe0a5bd661532999a12a3081cae1d9fceb48ebc778f44',
    'local_sources117.py':'acaa337965f0f3d562a5070318a8f202b21431b236ee3019d96dce755553f9c6',
    'sibling_manifest.py':'cfc6ea0b2432cefed9228d077f510ae585c7409039312b27730ae08cdd17a451',
    'decisions.py':'043b47dc710f0db3a0c41fd242205c244d1795ce3ddb904b67e29291823e2ea6',
    'prep115.py':'60582e59a4600f38a498edcc1de70aac65a3cba7fe006be84c162c331e889e50',
    'bind115.py':'a2f6a81b86eda603ca9838351cb2f497312d8995d7cca1c37664d55a71417691',
    **obs.METHODS,
}


def scope(n=119):
    entries,old,claims,records,pending = catalog.scope()
    require(__debug__ and n==119 and n in pending and n not in old and n in records
            and claims[n]['state']=='local-final-review' and entries[n]['refs']==[CODE]
            and not any(p.exists() for p in (P/'delivery/119.json',D/'output/119',W/'remaining98.stop')),
            'Expected unfinished revision and protected sibling')


def free():
    for path in (PLAN,PILOT,TRIAL,LINK,HOME,D/'output/119',P/'delivery/119.json'):
        local(path,D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(),f'Inspect {path}')
    require(not any(Q.glob('voice-*.json')),'Prior recording evidence')


def reviewed_lines(original,ending):
    """Preserve both proposed Korean lines. Short English cues still require a timed check."""
    require(original['lines'][65:]==ending['before'] and ending['unchanged']==[1,65]
            and [r['id'] for r in ending['proposed']]==[66,67] and sum(map(len,SCREEN_EN))<36,
            'Check the leg comparison and subtitle budget')
    return deepcopy(original['lines'][:65])+[dict(r,en=text) for r,text in zip(ending['proposed'],SCREEN_EN,strict=True)]


def paragraphs(plan):
    original = checked(prep.LESSON,DRAFT)
    ending = checked(ENDING,END_PIN)
    require(plan['lines']==reviewed_lines(original,ending),'Use the reviewed ending only')
    return prep.scenes(plan)


def verify_log(folder,log,cuts):
    shots = log['shots']
    require(log['decoded'] and log['sourceRehashed'] and not log['sourceAudio']
            and field.digest(shots)==log['shotsSha'] and set(shots)==set(cuts),'Study identity')
    for tag,row in shots.items():
        require(row==read(local(folder/(tag+'.json'),Q)) and all(row[k]==v for k,v in cuts[tag].items())
                and all(row[k]==tag+'-'+k+'.jpg' for k,_ in field.SHEETS),'Study changed '+tag)


def observation(draft):
    """Reconstruct the original archive identity, even after copy and registration."""
    note,ending,receipt = checked(STUDY,FIELD_PIN),checked(ENDING,END_PIN),checked(RECEIPT,COPY_PIN)
    log = checked(local(FIELD/'frames.json',Q),note['proof'])
    prior = catalog.SIBLING/'plans/119.json'
    orig = checked(prior,log['priorPlan'])
    record = checked(catalog.SIBLING/'records/119.json',log['priorRecord'])
    edit = checked(catalog.ROOT/'work/119/edit.json',log['priorEdit'])
    review = checked(obs.REVIEW,log['review'])
    story, = [r for r in review['rows'] if r['n']==119]
    require(log['priorPlan']==record['planSha']==edit['planSha'] and record['shots']==edit['shots']
            and review['queueSha']==catalog.QUEUE and not any(CLIP in p.read_text('utf-8-sig')
            for root in (P,catalog.SIBLING) for p in (root/'plans').glob('*.json') if p not in (prior,PLAN)),
            'Changed sibling or duplicate game')
    media = obs.provenance(119,draft,story,orig,record)
    current = local(GAME/'game.mp4',D)
    require(Path(media['sourcePath'])==current and Path(media['archive'])==ARCHIVE/'game.mp4'
            and not current.samefile(ARCHIVE/'game.mp4') and receipt['source']==ARCHIVE.as_posix()
            and receipt['target']==GAME.as_posix() and receipt['driver']==METHODS['local_sources117.py']
            and receipt['files']=={'game.mp4':media['source'],'evidence.json':media['evidence']}
            and receipt['bytes']==SIZE and receipt['samples']==FIELD_PIN and receipt['proof']==note['proof']
            and RECEIPT.name=='local-source-'+field.digest(receipt)[:16]+'.json','Check independent copy')
    info = {k:log[k] for k in ('n','game','draft','base','review','priorPlan','priorEdit','priorRecord',
                               'requests','coverSearch','inspect','method','driver','guardFrames',*media,*field.FLAGS)}
    require(obs.target(info)==FIELD and Path(note['log'])==FIELD/'frames.json'
            and log['driver']==METHODS['revision_windows117.py'] and log['method']==METHODS['scene_windows.py']
            and info['requests']==obs.requests(119,draft,draft,story,orig,edit,media['secondsRecord'])
            and all(info[k]==v for k,v in dict(media,sourcePath=media['archive'],**field.FLAGS).items())
            and all(note[k]==ending[k]==log[k] for k in ('n','game','clip','credit','source','draft'))
            and log['draft']==DRAFT and log['clock']['timeBase']==note['clock']==[1,60000]
            and note['proof']==landing119.ORIGINAL and ending['prior']==FIELD_PIN
            and note['sampledShotPreference']=={'G1':'G1','G2':'G2','G3':None}
            and not any(log['cadenceExceptions'].values()) and not ending['acceptedForFirstContact']
            and all(r['sampledOnly'] and r['localReviewOnly'] and not any(r[k] for k in
                    ('sourceAudio','voiceTimed','finalIntervalsSelected','continuousPlayback',
                     'publicUseConfirmed','humanApproved','uploaded')) for r in (note,ending)),
            'Recheck source lineage or limits')
    cuts = obs.cuts(info,log['clock'])
    verify_log(FIELD,log,cuts)
    obs.compare(log['shots'])
    for tag,row in log['shots'].items():
        sheet = note['sheets'][tag]
        require(sheet['viewport']==row['viewport'] and sheet['path']==row['detail']
                and sheet['sha256']==row['detailSha'] and sheet['frameRange']==[row['firstFrame'],row['endExclusive']]
                and sheet['samples']==[row['firstFrame']+j for j in row['detailIndices']]
                and sheet['samplesPts']==[row['pts'][j] for j in row['detailIndices']]
                and sheet['nativeIdenticalPairs']==len(row['adjacentEqualCrops']),'Sample changed '+tag)
    cover,shot = note['coverCandidate'],log['shots']['cover']
    i = cover['frame']-shot['firstFrame']
    require(cover['frame']==shot['targetFrame']==8662 and cover['pts']==shot['pts'][i]==8670662
            and cover['rgbSha']==shot['pixels'][i] and not note['coverSelected'],'Cover candidate changed')
    logs = {FIELD:(log,cuts)}
    require([r['scout'] for r in ending['studies']]==[131,323,507],'Landing studies changed')
    for trial in ending['studies']:
        sec = trial['scout']
        path = local(D/trial['proof'],Q)
        extra = checked(path,trial['sha256'])
        identity = {k:v for k,v in extra.items() if k not in ('sourceRehashed','decoded','shots','shotsSha')}
        a,b,x = landing119.SCOUT[sec]
        row = extra['shots']['G3']
        require(landing119.target(identity)==path.parent and path.name=='frames.json'
                and all(extra[k]==v for k,v in info.items()) and extra['clock']==log['clock']
                and extra['priorObservation']==note['proof'] and extra['supplement']==METHODS['landing119.py']
                and extra['scout']==sec and not extra['selectedForEdit'] and not trial['firstContactVisible']
                and row['cues']==[66,67] and [row['start'],row['end']]==[a,b]
                and row['viewport']==trial['viewport']==[x,0,900,900] and trial['frames']==len(row['pts'])
                and trial['sheets']=={row[k]:row[h] for k,h in field.SHEETS},'Recheck landing study')
        cut = field.window({k:row[k] for k in ('shot','cues','start','end','viewport','inspect','confirmed')},
                           log['clock'],list(log['shots'].values()))
        require(cut==extra['cut'],'Recheck landing range')
        verify_log(path.parent,extra,{'G3':cut})
        logs[path.parent] = (extra,{'G3':cut})
    return note,ending,logs


def games(plan,note,ending,logs):
    source = logs[FIELD][0]
    replacement, = [r for r in ending['studies'] if r['scout']==323]
    scout = logs[(D/replacement['proof']).parent][0]['shots']['G3']
    candidate = ending['candidate']
    samples = candidate['samples']
    require(candidate['scout']==323 and candidate['viewport']==scout['viewport']==[540,0,900,900]
            and [candidate['firstFrame'],candidate['endExclusive']]==[18968,19122]
            and [candidate['startPts'],candidate['stopPts']]==[18986968,19141122]
            and candidate['timeBase']==[1,60000] and candidate['rate']==[60000,1001]
            and candidate['maxSeconds']==154*1001/60000
            and [s['frame']-scout['firstFrame'] for s in samples]==[86,130,173,217],
            'Use only the reviewed 323 excerpt')
    for sample in samples:
        i = sample['frame']-scout['firstFrame']
        require(i in scout['detailIndices'] and sample['pts']==scout['pts'][i]
                and sample['seconds']==sample['pts']/60000 and sample['full']==scout['fullFrameHashes'][i]
                and sample['crop']==scout['pixels'][i],'Different leg comparison')
    result = {}
    for name,cue,word,frame in [('G1',2,'쓰러질',18197),('G2',43,'몽둥이가',8650),('G3',67,'다리',19012)]:
        row = scout if name=='G3' else source['shots'][name]
        start,stop = (86,240) if name=='G3' else (0,len(row['pts']))
        a,b = row['firstFrame']+start,row['firstFrame']+stop
        pts = row['pts'][start:stop]
        require(start<=frame-row['firstFrame']<stop and frame-row['firstFrame'] in row['detailIndices']
                and start<stop<=row['endExclusive']-row['firstFrame']
                and row['shot']==name and row['cues']==[x['id'] for x in plan['lines'] if x['shot']==name]
                and cue in row['cues'] and word in plan['lines'][cue-1]['ko'].split()
                and pts==list(range(a*1001,b*1001,1001))==source['clock']['packetPts'][a:b]
                and source['clock']['packetPts'][b]==b*1001,'Wrong native frame or cue '+name)
        cut = dict(window=name,first=start,stop=stop,sourceFrames=[a,b],viewport=row['viewport'],
                   start=pts[0]/60000,end=b*1001/60000,frames=b-a,pts=pts,timeBase=[1,60000])
        field.disjoint(cut['start'],cut['end'],result.values())
        anchor = dict(id=cue,spokenKo=word,sourceFrame=frame,sourcePts=pts[frame-a],sampleOnly=True,voiceTimed=False)
        result[name] = dict(clip=CLIP,sha256=note['source'],cues=row['cues'],credit=note['credit'],cuts=[cut],
                            anchors=[anchor],start=cut['start'],end=cut['end'],frames=b-a,localScopeChecked=True,
                            observation=replacement['observation'] if name=='G3' else note['observations'][name],
                            guide=ending['guide'] if name=='G3' else plan['gameCandidates'][name]['guide'],
                            proof=replacement['sha256'] if name=='G3' else note['proof'],
                            confirmed=True,sourceAudio=False,publicApproval=False,holdNativeRepeats=True,
                            trimAfterVoice=True,finalIntervalsSelected=False)
    result['G2']['pointerOffByFrame'] = 8733
    result['G3'].update(cuePolicy=candidate['cuePolicy'],maxSeconds=candidate['maxSeconds'],
                        comparisonFrame=19012,firstContactVisible=False,trackSingleSoldier=False,
                        pointers=False,scout=323)
    return result


def parts(draft,pilot,mapping):
    """Bind observed states to the pilot. Never count the missing support poses as filmed."""
    cfg,physics = draft['pilot119_v3'],pilot['observed']
    warnings = [['Compare separation on the incline'],
                ['Review lines 52 and 53. Do not assume an arm delay.',{'shoulder':1,'1':1,'3':1,'4':1}]]
    require(physics['flags']==cfg['physicsFlags']==warnings and not pilot['flags']
            and physics['shoulderFirstMotion']==warnings[1][1] and not pilot['visualReview']
            and not pilot['gameplayReviewed'] and not pilot['finalCapture']
            and mapping['draftSha']==DRAFT and mapping['bank']['checkSha']==cfg['reportSha']
            and mapping['bank']['scoreSha']=='95b0003b48b028edb7c77d9deab252b21664162ccbfd06cefa99600acf14d792',
            'Reconcile solver flags and trial')
    marks = mapping['landmarks']
    require([(m['id'],m['physicsTick'],m['source'][1]) for m in marks if m['source'][0]=='new']
            ==[(9,6,86),(34,33,576),(41,48,631),(41,55,637)]
            and any(m['id']==39 and m['physicsTick']==35 and m['source']==('pilot',124) for m in marks),
            'Recheck support impulse pickups')
    tests = {}
    for i,(exp,span) in enumerate(zip(draft['experiments'],cfg['clock'],strict=True),1):
        name,ids = exp['shot'],exp['cues']
        a,b = span['trialFrames']
        rows = pilot['checks'][a:b]
        require(name==span['shot']==f'D{i}' and ids==sorted({r['id'] for r in rows})
                and exp['reuseMotion'] and exp['newTrialRequired'] and all(r['view']==i for r in rows)
                and [r['frame'] for r in rows]==list(range(a,b)),'Review pilot range '+name)
        tests[name] = dict(engine='Unity',cues=ids,keys=[[r['id'],r['tick'],r['frame']] for r in rows],
                           physicsTicks=[r['time'] for r in rows],observation=exp['priorEvidence']['observation'],
                           scope='sampled physical replay only',guideVerified=False,
                           pickups=[m['physicsTick'] for m in marks if m['id'] in ids and m['source'][0]=='new'])
    require([j for t in tests.values() for _,_,j in t['keys']]==list(range(208)),'Incomplete trial')
    return tests


def build():
    disk()
    scope()
    require(all(sha(P/name)==pin for name,pin in METHODS.items()),'Recheck binding methods')
    mapping = states.build()  # Includes prep119.facts(), replay and camera checks, no media.
    draft = checked(prep.LESSON,DRAFT)
    note,ending,logs = observation(draft)
    pilot = checked(RAW,draft['pilot119_v3']['reportSha'])
    cfg = pilot['inputs']
    lead = checked(P/'trials/119-lead.json',cfg['study'])
    require(lead['fullAudioReviewedByAssistant'] and lead['referenceStudy']['sources']==read(Q/'reference-survey.json')[CODE]
            and cfg['plan']==draft['pilot119_v3']['oldPlan']==sha(P/'drafts/119-pilot.json')
            and cfg['source']==CODE and not cfg['solverRerun'] and len(pilot['sheets'])==20,'Pilot or reference changed')
    tests = parts(draft,pilot,mapping)
    bank = mapping['bank']
    marks = [dict(m,source=list(m['source'])) for m in mapping['landmarks']]
    plan = deepcopy(draft)
    plan['lines'] = reviewed_lines(draft,ending)
    plan['endingSource'] = dict(path=ENDING.relative_to(P).as_posix(),sha256=END_PIN,
                                proposed=ending['proposed'],reason=ending['reason'],
                                englishShortened=True,captionTimingVerified=False)
    paragraphs(plan)
    plan.update(status='locked',version='119-lesson-v2',approvedForNarration=True,scriptLocked=True,selected=True,
                pilotAccepted=True,trialComplete=True,trialScope='sampled physics for narration only',
                guideVerified=False,story=DRAFT,sourceAudio=False,sampledOnly=True,continuousPlayback=False,
                fullListening=False,coverSelected=False,coverCandidate=note['coverCandidate'],coverNote=note['coverNote'],
                finalIntervalsSelected=False,gameShots=games(plan,note,ending,logs),
                gameEvidence=dict(study=FIELD_PIN,frames=note['proof'],receipt=COPY_PIN,ending=END_PIN),
                guideEvidence=dict(landmarks=marks,solverHz=120,score=bank['scoreSha'],counts=bank['counts'],
                                   driver=METHODS['state_map119.py'],solverRerun=False))
    del plan['gameCandidates']
    plan['gameSource'].update(file=(GAME/'game.mp4').as_posix(),archive=(ARCHIVE/'game.mp4').as_posix(),
                              check='원속도와 실제 발화 길이를 확인한 뒤 사용한다. G3는 19012번을 포함하고 회전 중 표식을 쓰지 않는다.')
    plan['refmap'][CODE][-1] = '31.86~33.42초 · D15, G3. 평지와 계단의 마지막 자세를 대조한 뒤 쓰러진 병사들의 다리 방향을 비교한다.'
    plan['checks'][0] = plan['checks'][0].replace('G3 착지','G3 두 병사의 다리')
    plan['notes'].extend([ending['reason'],ending['candidate']['cuePolicy'],note['coverNote'],
        'D4는 팔꿈치 양쪽 중심 거리를 잰다. D12는 첫 틱에 양쪽 팔이 모두 움직인다. 어깨를 민 경우와 속력을 비교한다.',
        '음성용으로 물리 기록과 이전 표본을 확인했다. 9·34·41번의 새 네 자세와 375px 안내는 촬영 및 검수 전이다.'])
    for exp in plan['experiments']:
        exp.update(engineVersion=cfg['engine']['version'],recording=draft['pilot119_v3']['entry'],
                   guideTrialRequired=True,settings=draft['pilot119_v3']['timing'])
        if exp['shot']=='D8':
            exp['anchor'] = '34번 32틱에 접근하고 33틱에 두 공이 받쳐진다. 36번에 18cm를 짚고 37번 41틱에 아래 공의 첫 충격을 보인다.'
        if exp['shot']=='D9':
            exp['anchor'] = '39번 35틱에 오른발, 40번 36틱에 왼발이 받쳐진다. 41번에 정강이 지지 48·55틱을 구분하고 42번에 골반을 따라간다.'
    env = decisions.inventory()
    require(cfg['engine']==env['Unity'] and all(r['inputsFound'] and set(r['assets'])<=set(cfg['assets'])
            for r in decisions.check(119,plan,env)),'Review engine or assets')
    pin = signature(plan)
    raw = dict(path=RAW.name,sha256=bank['checkSha'])
    link = dict(n=119,role='pilot-binding',capture=pilot['capture'],frames=pilot['frames'],trace=bank['traceSha'],
                inputs=dict(plan=pin,assets=cfg['assets']),originalPlan=cfg['plan'],diagnostics=raw,
                pending=dict(score=bank['scoreSha'],poses=bank['counts']['new'],marks=[m for m in marks if m['source'][0]=='new']),
                sampledOnly=True,guideVerified=False,finalCapture=False,humanApproved=False,localReviewOnly=True)
    capture = dict(path=LINK.name,sha256=signature(link))
    for test in tests.values():
        test.update(matchesExplanation=True,capture=capture,diagnostics=raw)
    bridge = dict(n=119,lessonSha=DRAFT,planSha=pin,experiments=tests,rawPilot=raw,originalPilotPlan=cfg['plan'],
                  gameWindows=note['proof'],ending=END_PIN,physicsFlags=pilot['observed']['flags'],
                  localReviewOnly=True,humanApproved=False,finalCapture=False)
    extra = []
    for folder,(log,_) in logs.items():
        for key in (['G1','G2'] if folder==FIELD else ['G3'] if log['scout']==323 else []):
            row = log['shots'][key]
            extra.append(dict(path=folder.name+'/'+row['detail'],title=key+' · 실제 게임',sha256=row['detailSha']))
    trial = dict(n=119,plan=pin,lockedPlan=pin,pilotSha=signature(bridge),proof=LINK.name,sha256=capture['sha256'],
                 extra=extra,samples={'00052.png':'팔꿈치 중심 비교','00124.png':'오른발 지지','00157.png':'팔의 첫 반응',
                                      '00197.png':'골반 변위','00207.png':'5초 뒤 자세'},
                 observation='중심 거리와 첫 틱의 팔 속력, 발과 정강이를 받치는 물리 충격을 구분한다.',
                 remaining=plan['notes'][-1]+' 게임 구간과 표지는 녹음 후 결정한다.',
                 localOnly=True,humanApproved=False,fullFilm=False)
    return {LINK:link,PILOT:bridge,TRIAL:trial,PLAN:plan}


def inventory():
    draft = checked(prep.LESSON,DRAFT)
    raw = checked(RAW,draft['pilot119_v3']['reportSha'])
    files = {R/k:h for k,h in draft['inputsSha256'].items()}
    survey = read(Q/'reference-survey.json')[CODE]
    files.update({Q/'ref-B73-64.jpg':survey['sheet'],Q.parent/'reference/chunks/B73-scene.wav':survey['audio'],
                  D.parents[1]/'shorts-game-dev-catalog/v1/work/B73.analysis.mp4':survey['source'],
                  Path('C:/Windows/Fonts/malgunbd.ttf'):raw['inputs']['font']})
    for folder in (GAME,ARCHIVE):
        files.update({folder/k:pin for k,pin in checked(RECEIPT,COPY_PIN)['files'].items()})
    require(set(raw['frames'])=={p.name for p in states.PILOT.glob('*.png')},'Unexpected native frames')
    for folder,entries in ((states.PILOT,raw['frames']),(Q,raw['sheets'])):
        files.update({local(folder/k,D):pin for k,pin in entries.items()})
    return files


@contextmanager
def exclusive():
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason()
            and not any((catalog.ROOT/'work').glob('*worker.json')),'Busy')
    with reserve('119-local-source-verification'):
        def check():
            obs.rev.active(g)
            scope()
            require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                            for p in g.psutil.process_iter(['name']))
                    and not any((catalog.ROOT/'work').glob('*worker.json')),'External worker or editor')
        check()
        _,_,logs = observation(checked(prep.LESSON,DRAFT))
        files = inventory()
        for folder,(log,cuts) in logs.items():
            check()
            field.verify(folder,{k:v for k,v in log.items() if k not in ('shots','shotsSha')},cuts)
            if folder!=FIELD:
                files[catalog.ROOT/f"review/scan-{CLIP}/s{log['scout']:05}.jpg"] = log['scoutSha']
        for j,(path,pin) in enumerate(files.items()):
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
    return dict(n=119,planSha=sha(PLAN),pilotSha=sha(PILOT),trial=sha(TRIAL),story=DRAFT,
                channel=voice_profile(),scenes=paragraphs(expected[PLAN]))


def verify_locked():
    proposal = inspect_locked()
    with exclusive() as check:
        decisions.check(119,read(PLAN),decisions.inventory(),lock=True)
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
        decisions.check(119,docs[PLAN],decisions.inventory(),lock=True)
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
