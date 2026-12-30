"""Bind the skribbl.io narration to the desk trial and the three reviewed crops.

Default and build() are proposals in memory. Only --lock with all three reviewed
hashes can create new records. Source playback, guide QA and speech remain separate.
"""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
from itertools import groupby
import json
from pathlib import Path
import sys

from bind115 import data, local, signature
import capture_studies as studies
import decisions
import desk_inset118 as inset
from prep115 import voice_profile
import prep118 as desk
import revision_windows117 as windows
import scene_windows as field
import table118
from scene_windows import require
from series import D, P, R, W, disk, guard, read, reserve, sha


HOME, Q = D/'audio/118', D/'review/118'
PLAN, PILOT, TRIAL = P/'plans/118.json', Q/'pilot.json', P/'trials/118.json'
LINK, RAW = Q/'desk118-lesson-v2.json', Q/(desk.WORK.name+'-check.json')
GAME = D/'game'/desk.GAME
ARCHIVE = desk.SIBLING/'game'/desk.GAME
FIELD = Q/'revision-source-5p5nyeQ-l2I-c61f246bf2f68be4'
REVIEW = P/'trials/118-revision-field-v1.json'
GUIDE = P/'trials/118-inset-audit-v1.json'
FIELD_SHA = '8701133f0af3b781e2e0b1cc0befa3370b255676c61a5003d8847f7e3dea6d0d'
INSET_SHA = 'ecc079014db8d13aafb7100ba8b57a3119eaa784c191c78010500bad180d1fe1'

# The old pilot printed the totals before the narration reached them.
QUESTIONS = [
    ('점 하나에 그림 한 장?', 'An image for each dot?'),
    ('어디서 시작할까?', 'Where do we start?'),
    ('한 장은 몇 바이트?', 'How many bytes per image?'),
    ('어디가 달라졌을까?', 'What changed?'),
    ('어느 칸에 찍을까?', 'Which cell gets the dot?'),
    ('점 하나에 뭐가 필요할까?', 'What describes a dot?'),
    ('누가 선을 이을까?', 'Who draws the line?'),
    ('점을 줄이면?', 'What if we send fewer points?'),
    ('점을 더 보내면?', 'Do more points help?'),
    ('두 점의 한가운데는?', 'Where is the midpoint?'),
    ('어느 칸을 칠할까?', 'Which cell gets filled?'),
    ('어떻게 맞출까?', 'How can we match them?'),
    ('뒤늦게 들어오면?', 'What if you join late?'),
    ('저장해 둔 그림이라면?', 'Already saved this image?'),
    ('어디부터 그릴까?', 'Where should we resume?'),
]


def free():
    for path in (PLAN, PILOT, TRIAL, LINK, HOME, D/'output/118', P/'delivery/118.json'):
        local(path,D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(),f'Review {path}')
    require(not any(Q.glob('voice-*.json')),'Prior recording evidence')


def reviewed_lines(draft):
    """Use the visible stroke as a question. The missed corner belongs to the kite."""
    rows = deepcopy(draft['lines'])
    require([(r['id'],r['shot'],r['spokenKo']) for r in rows[28:30]]==
            [(29,'G2','꺾일 때'),(30,'G2','놓치면요')],'Review G2 changes')
    rows[28].update(ko='선을 따라가 볼까요?',en='Follow the tip of the line.',spokenKo='따라가')
    rows[29].update(ko='연에서 점 하나를 놓치면요?',en='What if we miss a point on our kite?')
    return rows


def paragraphs(plan):
    groups = []
    for shot,rows in groupby(plan['lines'],key=lambda row:row['shot']):
        cues = list(rows)
        text = ' '.join(c['ko'].strip() for c in cues)
        groups.append(dict(id=f's{len(groups)+1:02}',shot=shot,cues=cues,text=text,
                           textSha=hashlib.sha256(text.encode()).hexdigest()))
    order = ['G1',*[f'D{i}' for i in range(1,8)],'G2',*[f'D{i}' for i in range(8,16)],'G3']
    require([s['shot'] for s in groups]==order and [r['id'] for r in plan['lines']]==list(range(1,68)),
            'Keep 18 takes and 67 cues')
    for row in plan['lines']:
        i = row['id']
        shot = 'D'+str(table118.VIEWS[i]) if i in table118.VIEWS else 'G'+str(1 if i<3 else 2 if i<31 else 3)
        words = ' '+row['ko'].replace(',','').rstrip('.?')+' '
        require(row['shot']==shot and 0<len(row['en'].strip())<=36 and row['spokenKo'].strip()
                and words.count(' '+row['spokenKo']+' ')==1,f'Cue or word changed {i}')
    return groups


def observation():
    """Verify the archived extraction, including after registration. Never call pending()."""
    review = json.loads(desk.read(REVIEW,FIELD_SHA))
    require(Path(review['log'])==FIELD/'frames.json' and review['sampledOnly']
            and not any(review[k] for k in ('continuousPlayback','fullListening','voiceTimed',
                    'humanApproved','publicUseConfirmed','coverSelected','finalIntervalsSelected')),
            'Sample scope changed')
    log = json.loads(desk.read(FIELD/'frames.json',review['proof']))
    identity = {k:v for k,v in log.items() if k not in ('shots','shotsSha')}
    generated = ('clock','sourceRehashed','decoded','bodySearches','comparisonOnly',
                 'cadenceExceptions','units','rgbHash','coverSheet','coverSelected')
    info = {k:v for k,v in identity.items() if k not in generated}
    require(windows.target(info)==FIELD and info['driver']==sha(P/'revision_windows117.py')
            and info['method']==sha(P/'scene_windows.py') and all(sha(P/k)==v for k,v in windows.METHODS.items())
            and all(info[k]==review[k] for k in ('n','game','draft','clip','source','credit','dimensions'))
            and info['n']==118 and info['draft']==desk.LESSON and info['clip']==desk.GAME
            and info['archive']==info['sourcePath']==(ARCHIVE/'game.mp4').as_posix()
            and all(info[k]==v for k,v in field.FLAGS.items())
            and not info['sourceAudio'] and not review['sourceAudio'] and review['localReviewOnly']
            and log['sourceRehashed'] and log['decoded'] and not log['coverSelected']
            and info['rateRecord']==review['rate']=='60000/1001'
            and log['clock']['timeBase']==review['clock']==[1,60000],'Recheck source provenance')
    windows_requested = windows.cuts(info,log['clock'])
    shots = log['shots']
    require(set(shots)==set(windows_requested)==set(review['sheets'])
            and field.digest(shots)==log['shotsSha'],'Changed window set')
    windows.compare(shots)
    for key,cut in windows_requested.items():
        row, sheet = shots[key],review['sheets'][key]
        require(row==read(local(FIELD/(key+'.json'),Q)) and all(row[k]==v for k,v in cut.items())
                and sheet['path']==row['detail']==key+'-detail.jpg' and sheet['sha256']==row['detailSha']
                and sheet['frameRange']==[row['firstFrame'],row['endExclusive']]
                and sheet['viewport']==row['viewport']
                and sheet['samples']==[row['firstFrame']+i for i in row['detailIndices']]
                and sheet['samplesPts']==[row['pts'][i] for i in row['detailIndices']]
                and sheet['nativeIdenticalPairs']==len(row['adjacentEqualCrops']),f'Check sheet {key}')
    return review, log, identity, windows_requested


def games(plan,review,log):
    # These are native display frames, not 60 fps timeline offsets. They locate
    # samples for the editor. No event onset or word length follows from a sheet.
    result = {}
    for name,frame in [('G1',12772),('G2',3753),('G3',12402)]:
        key = review['sampledShotPreference'][name]
        row = log['shots'][key]
        a,b = row['firstFrame'],row['endExclusive']
        pts = row['pts']
        ids = [c['id'] for c in plan['lines'] if c['shot']==name]
        require(key==name+'b' and row['shot']==name and ids==row['cues']
                and row['viewport']==[480 if name=='G2' else 500,232,778,778]
                and frame in review['sheets'][key]['samples']
                and b-a==len(pts)==len(row['pixels'])==len(row['fullFrameHashes'])
                and pts+[row['stopPts']]==log['clock']['packetPts'][a:b+1]
                and all(y-x==1001 for x,y in zip(pts,pts[1:]+[row['stopPts']])),f'Check {key}')
        cut = dict(window=key,first=0,stop=b-a,sourceFrames=[a,b],pts=pts,timeBase=[1,60000],
                   start=pts[0]/60000,end=row['stopPts']/60000,frames=b-a,viewport=row['viewport'])
        first = plan['lines'][ids[0]-1]
        anchor = dict(id=first['id'],spokenKo=first['spokenKo'],sourceFrame=frame,sourcePts=pts[frame-a],
                      sampleOnly=True,voiceTimed=False)
        result[name] = dict(clip=desk.GAME,sha256=review['source'],start=cut['start'],end=cut['end'],
                            frames=b-a,cuts=[cut],anchors=[anchor],cues=ids,credit=review['credit'],
                            observation=review['observations'][name],confirmed=True,trimAfterVoice=True,
                            localScopeChecked=True,sourceAudio=False,publicApproval=False,
                            finalIntervalsSelected=False,holdNativeRepeats=True)
    require(result['G2']['end']<=result['G3']['start']<result['G3']['end']<=result['G1']['start'],
            'Source windows overlap or lose flashback')
    require(12801 in review['sheets']['G1b']['samples'],'Missing closed ring sample')
    result['G1']['closedRingSample'] = 12801
    result['G2']['cornerDemo'] = 'D8'
    result['G3']['overlay'] = dict(fromFirstFrame=True,untilCut=True,ko='버튼을 그리기 전',en='Before the button',
                                   conditionsKo='같은 바탕 · 같은 규칙',conditionsEn='Same canvas · same rules')
    return result


def cover(review,log):
    item = review['coverCandidate']
    tight,wide = log['shots']['G1b'],log['shots']['cover']
    j = item['frame']-tight['firstFrame']
    require(not item['useWideCover'] and item['shot']=='G1b' and item['viewport']==tight['viewport']
            and item['frame']==wide['targetFrame']==12984 and 0<=j<len(tight['pts'])
            and item['pts']==tight['pts'][j]==wide['targetPts']==12996984
            and item['sourceSeconds']==item['pts']/60000 and item['rgbSha']==tight['pixels'][j],
            'Use G1b at the recorded cover time. Wide image exposes the answer')
    return dict(item,selected=False,note=review['coverNote'])


def parts(plan,raw):
    """Index the sampled desk poses, preserving the old script identity."""
    rows = raw['checks']
    require(not raw['flags'] and len(rows)==len(raw['frames'])==208
            and raw['comparison']==plan['pilot118_v2']['comparison'],'Check pilot')
    groups = {}
    for i,(demo,span) in enumerate(zip(plan['experiments'],plan['pilot118_v2']['viewRanges'],strict=True),1):
        name,ids = demo['shot'],demo['cues']
        lo,hi = span['trialFrames']
        keys = [[r['id'],r['tick'],r['serial']] for r in rows[lo:hi]]
        require(name==span['shot']==f'D{i}' and ids==sorted({k[0] for k in keys})
                and ids==[c['id'] for c in plan['lines'] if c['shot']==name]
                and [j for _,_,j in keys]==list(range(lo,hi))
                and all(rows[j]['view']==i and rows[j]['readback']==[b['image'] for b in rows[j]['boards']]
                        and len(rows[j]['boards'])==2 for _,_,j in keys)
                and all(any(k[:2]==[j,plan['lines'][j-1]['tick']] for k in keys) for j in ids)
                and all(lo<=j<hi for j in demo['priorEvidence']['pilotFrames']),f'Check desk {name}')
        groups[name] = dict(engine='Unity',cues=ids,keys=keys,observation=demo['priorEvidence']['observation'],
                            matchesExplanation=True,scope='sampled model only',guideVerified=False)
    require(len(groups)==15 and [j for g in groups.values() for _,_,j in g['keys']]==list(range(208)),
            'Missing trial poses')
    return groups

def overlays():
    guide = json.loads(desk.read(GUIDE,INSET_SHA))
    for key,pin in guide['inputsSha256'].items():
        path = R/key
        if path.suffix != '.png':
            require(sha(path)==pin,'Recheck inset '+path.name)
    check = inset.verify()
    examples = check.pop('examples')
    for current,record in zip(examples,guide['examples'],strict=True):
        require(all(current[k]==record[k] for k in ('serial','cue','tick')) and
                all(a[k]==v for a,b in zip(current['panes'],record['panes'],strict=True)
                    for k,v in b.items()),'Inset target or nearest mark changed')
    require(check==guide['checks'] and not guide['verifiedRenderedGuide']
            and inset.FOCUS==(25,35,49,49) and inset.TIP==(32,42),'Recheck D8/D9 geometry')
    return dict(sha256=INSET_SHA,guideChanges=guide['guideChanges'],pending=guide['pending'],
                desk=guide['desk'],anchors=guide['anchors'],focusXYXY=list(inset.FOCUS),
                requireWholeWordAndState=True,verifiedRenderedGuide=False)


def build():
    disk()
    studies.scope(118)
    draft,base,raw = desk.sources()
    study = desk.plan()
    review,log,_,_ = observation()
    pilot = json.loads(raw[RAW])
    source = json.loads(raw[ARCHIVE/'evidence.json'])
    stream, = source['probe']['streams']
    require(source['id']==desk.GAME and source['sha256']==review['source']
            and source['name']=='game.mp4' and source['localReviewOnly'] and source['silentVideoOnly']
            and not source['publicUseConfirmed'] and source['license']=='Creative Commons Attribution license (reuse allowed)'
            and review['credit']=={k:source[k] for k in ('title','author','url','license')}
            and (stream['codec_type'],stream['width'],stream['height'],stream['avg_frame_rate'])==
                ('video',1920,1080,review['rate'])
            and log['evidence']==base['gameSource']['evidenceSha']==sha(ARCHIVE/'evidence.json')
            ==sha(local(GAME/'evidence.json',D)),
            'Different game source or license')
    lead = json.loads(raw[P/'trials/118-lead.json'])
    survey = json.loads(raw[Q/'reference-survey.json'])['B71']
    require(lead['referenceStudy']['sources']==survey and lead['fullAudioReviewedByAssistant']
            and len(survey['times'])==64 and survey['source']==base['reference']['videoRecordSha']
            and sha(RAW)==studies.PROOF[118] and study['missing']==698,'Reference, pilot or pose count')
    guide = overlays()
    plan = {k:deepcopy(base[k]) for k in ('policy','experiments','assetSelection','refmap',
                                         'reference','lesson','pilot118_v2','measurements')}
    plan.update(n=118,code='B71',version=2,revision=draft['revision'],story=desk.LESSON,
                game=draft['game'],clip=desk.GAME,title=draft['title'],lines=reviewed_lines(draft),
                titleEn='Does skribbl.io send the whole drawing? #gamedev #indiedev #multiplayer #netcode #skribblio',
                status='locked',approvedForNarration=True,scriptLocked=True,selected=True,
                pilotAccepted=True,trialComplete=True,trialScope='sampled model for narration only',
                localReviewOnly=True,sourceAudio=False,voiceTimed=False,finalCapture=False,humanApproved=False,
                publicUseConfirmed=False,uploaded=False,gameStudy=FIELD_SHA,sourceProof=review['proof'],
                evidence=log['evidence'],sampledOnly=True,coverCandidate=cover(review,log),guide=guide,
                guideRules=draft['guideRules'][:-1]+['G2는 선의 움직임을 따라간다. 점을 놓친 결과는 D8의 연에서만 보인다.'],
                recheck=[review['action'],*draft['recheck'][1:],*guide['pending']])
    paragraphs(plan)
    plan['gameShots'] = games(plan,review,log)
    tests = parts(plan,pilot)
    for demo,(ko,en) in zip(plan['experiments'],QUESTIONS,strict=True):
        # Prior guide titles often disclose the result. Start with the question only.
        demo.update(engineVersion=pilot['inputs']['engine']['version'],recording=pilot['inputs']['entry'],
                    newTrialRequired=False,guideTrialRequired=True,guide=dict(ko=ko,en=en),
                    settings='진행도 0~60은 초나 영상 프레임이 아니다. 단어와 상태를 확인한 뒤 결과를 보인다.')
    env = decisions.inventory()
    require(env['Unity']==pilot['inputs']['engine'] and all(d['inputsFound'] and
            set(d['assets'])<=set(pilot['inputs']['assets']) for d in decisions.check(118,plan,env)),
            'Check Unity and clipboard')
    pin = signature(plan)
    diagnostics = dict(path=RAW.name,sha256=studies.PROOF[118])
    link = dict(n=118,role='pilot-binding',capture=pilot['capture'],frames=pilot['frames'],
                inputs=dict(plan=pin,assets=pilot['inputs']['assets']),trace=pilot['trace'],
                originalPlan=pilot['inputs']['plan'],diagnostics=diagnostics,guide=INSET_SHA,
                sampledOnly=True,guideVerified=False,finalCapture=False,humanApproved=False,localReviewOnly=True)
    for entry in tests.values():
        entry.update(capture=dict(path=LINK.name,sha256=signature(link)),diagnostics=diagnostics)
    bridge = dict(n=118,lessonSha=desk.LESSON,planSha=pin,experiments=tests,rawPilot=diagnostics,
                  originalPilotPlan=link['originalPlan'],gameWindows=review['proof'],guide=INSET_SHA,
                  localReviewOnly=True,humanApproved=False,finalCapture=False)
    extra = []
    for name,key in review['sampledShotPreference'].items():
        sheet = review['sheets'][key]
        extra.append(dict(path=(FIELD/sheet['path']).relative_to(Q).as_posix(),
                          title=name+' · 실제 게임',sha256=sheet['sha256']))
    trial = dict(n=118,plan=pin,lockedPlan=pin,pilotSha=signature(bridge),proof=LINK.name,sha256=signature(link),
                 extra=extra,samples={'00095.png':'다섯 점과 연결선','00125.png':'스무 점과 예순 점',
                                      '00156.png':'열세 번째 점과 빈틈','00207.png':'여덟 점을 더 그린 뒤'},
                 observation='양쪽의 점 기록과 선을 잇는 규칙, 마지막 펜 위치를 따로 바꿔 결과를 비교했다.',
                 remaining='기존 확대창을 교체하고 결과 노출 시각과 375px 가독성을 확인한다. 녹음 뒤 게임 컷과 표지를 결정한다.',
                 localOnly=True,humanApproved=False,fullFilm=False)
    return {LINK:link,PILOT:bridge,TRIAL:trial,PLAN:plan}


def inventory():
    _,spec,_,frames = studies.prepare(118)
    pilot = read(RAW)
    require(spec['draft']==desk.LESSON and spec['count']==699 and spec['missingOffset']==1
            and len(frames)==208 and set(frames)=={p.name for p in desk.WORK.glob('*.png')},
            'Recheck pilot or supplemental score')
    survey = read(Q/'reference-survey.json')['B71']
    review,log,identity,cuts = observation()
    field.verify(FIELD,identity,cuts)
    require(sha(FIELD/'frames.json')==review['proof'],'Observation changed')
    files = {Q/'ref-B71-64.jpg':survey['sheet'], Q.parent/'reference/chunks/B71-scene.wav':survey['audio'],
             D.parents[1]/'shorts-game-dev-catalog/v1/work/B71.analysis.mp4':survey['source']}
    for root in (desk.SIBLING,D):
        movie,_ = windows.source_at(root,desk.GAME,log['sourceBytes'],log['evidence'])
        files[movie] = log['source']
    require(not any(desk.GAME in path.read_text('utf-8-sig') for root in (P,windows.catalog.SIBLING)
                    for path in (root/'plans').glob('*.json') if path.name!='118.json'),'Footage reused')
    files.update({local(desk.WORK/k,D):v for k,v in frames.items()})
    files.update({local(Q/k,Q):v for k,v in pilot['sheets'].items()})
    for key,pin in read(GUIDE)['inputsSha256'].items():
        if key.endswith('.png'):
            require(files.get(Path(key))==pin,'Inset pilot not in inventory')
    return files


@contextmanager
def exclusive():
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('118-local-source-verification'):
        worker = read(W/'worker.json')
        def check():
            studies.ready(g,worker)
            studies.scope(118)
        check()
        for j,(path,pin) in enumerate(inventory().items()):
            if not j%32 or path.suffix=='.mp4':
                check()
            require(path.is_file() and not path.is_symlink() and sha(path)==pin,'Recheck '+path.name)
        check()
        yield check


def inspect_locked():
    expected = build()
    for path,obj in expected.items():
        local(path,D if path.is_relative_to(D) else P)
        require(sha(path)==signature(obj),'Changed binding '+path.name)
    require(sha(local(GAME/'evidence.json',D))==expected[PLAN]['evidence'],'Check catalog evidence')
    return dict(n=118,planSha=sha(PLAN),pilotSha=sha(PILOT),trial=sha(TRIAL),
                story=desk.LESSON,channel=voice_profile(),scenes=paragraphs(expected[PLAN]))


def verify_locked():
    proposal = inspect_locked()
    with exclusive() as check:
        require(proposal==inspect_locked(),'Lock changed')
        check()
        decisions.check(118,read(PLAN),decisions.inventory(),True)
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
