"""Link the two observed Tetris Effect windows and the 17 two-panel trials to the v3 script."""
from contextlib import contextmanager
from copy import deepcopy
from itertools import groupby
from pathlib import Path
import hashlib
import sys

from bind115 import data, signature, local
import capture_studies as studies
import decisions
import prep120 as tokens
from prep115 import voice_profile
from scene_windows import require, SHEETS
from series import D,P,R,W,disk,guard,read,reserve,sha

Q = tokens.Q
HOME = D/'audio/120'
PLAN, PILOT, TRIAL = P/'plans/120.json', Q/'pilot.json', P/'trials/120.json'
LINK, RAW = Q/'token120-lesson-v3.json', Q/(tokens.STEM+'-check.json')
FIELD = Q/'field-c846b85203613b08'
GAME = D/'game'/tokens.CLIP
GUIDE = P/'trials/120-guide-review-v2.json'


def free():
    for path in (PLAN, PILOT, TRIAL, LINK, HOME, D/'output/120', P/'delivery/120.json'):
        local(path,D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(),f'Review {path}')
    require(not any(Q.glob('voice-*.json')),'Previous recording evidence')


def paragraphs(plan):
    groups = []
    for shot,rows in groupby(plan['lines'],key=lambda row:row['shot']):
        cues = list(rows)
        text = ' '.join(c['ko'].strip() for c in cues)
        groups.append(dict(id=f's{len(groups)+1:02}',shot=shot,cues=cues,text=text,
                           textSha=hashlib.sha256(text.encode()).hexdigest()))
    order = ['G1',*[f'D{i}' for i in range(1,7)],'G2',*[f'D{i}' for i in range(7,18)]]
    require([r['shot'] for r in groups]==order and
            [x['id'] for r in groups for x in r['cues']]==list(range(1,69)), 'Interrupted take or missing line')
    return groups


def games(draft,study):
    """Keep packet indices and milliseconds separate. Select a 1x subinterval after speech."""
    observed = tokens.game(draft,study)
    log = read(FIELD/'frames.json')
    source = read(GAME/'evidence.json')
    stream, = source['probe']['streams']
    require(log['sourceRehashed'] and log['localReviewOnly'] and source['name']=='game.mp4'
            and (stream['codec_type'],stream['width'],stream['height'])==('video',1920,1080)
            and not source['publicUseConfirmed'] and not log['publicUseConfirmed']
            and source['license']=='Creative Commons Attribution license (reuse allowed)'
            and study['credit']==log['credit']=={k:source[k] for k in ('author','url','title','license')},
            'Recheck footage or attribution')
    shots = {}
    for name,seen in observed.items():
        slot = study['slots'][name]
        raw = log['shots'][slot['window']]
        begin,stop = seen['candidate']
        pts = raw['pts']
        require(len(pts)==len(raw['pixels'])==len(raw['fullFrameHashes'])==stop-begin and
                raw['startPts']==pts[0] and raw['stopPts']==log['clock']['packetPts'][stop]
                and all(a<b for a,b in zip(pts,pts[1:])) and raw['stopPts']>pts[-1],
                'Duplicate, omitted or out-of-order presentation time')
        line, = [x for x in draft['lines'] if x['shot']==name and 'gameAnchor' in x]
        anchor = dict(id=line['id'],spokenKo=line['spokenKo'],sourceFrame=seen['anchorFrame'],
                      sourcePtsMs=seen['anchorPtsMs'])
        cut = dict(window=slot['window'],first=0,stop=len(pts),sourceFrames=[begin,stop],
                   start=pts[0]/1000,end=raw['stopPts']/1000,viewport=raw['viewport'],
                   frames=len(pts),pts=pts,timeBase=[1,1000])
        shots[name] = dict(clip=tokens.CLIP,sha256=study['source'],start=cut['start'],end=cut['end'],
                           frames=len(pts),cuts=[cut],anchors=[anchor],cues=slot['cues'],
                           credit=study['credit'],observation=slot['note'],confirmed=True,
                           localScopeChecked=True,trimAfterVoice=True,sourceAudio=False,publicApproval=False)
    require(shots['G1']['end']<=shots['G2']['start'],'Reused footage')
    return shots


def parts(plan,raw):
    rows = raw['checks']
    groups = {}
    for demo in plan['experiments']:
        shot,ids = demo['shot'],demo['cues']
        # Cue 39 has a deliberately shortened range to protect the answer to the question.
        keys = [[r['id'],r['tick'],r['frame']] for r in rows if r['id'] in ids and
                r['tick']<=plan['lines'][r['id']-1].get('endTick',60)]
        require(sorted({k[0] for k in keys})==ids and
                all(rows[j]['view']==int(shot[1:]) and len(rows[j]['panels'])==2 for _,_,j in keys),
                'Incomplete trial '+shot)
        groups[shot] = dict(engine='Unity',cues=ids,keys=keys)
    require(set(groups)=={f'D{i}' for i in range(1,18)},'Experiment count')
    return groups


NOTES = [
    "노란 테두리는 일곱 패 중 일 번을 가리킨다.",
    "삼 번이 밖으로 나왔다가 윗줄로 돌아간 뒤 다시 뽑힌다.",
    "일곱 자리 중 삼 번 한 자리만 다른 색이다. 패가 돌아간 다음 확률을 보인다.",
    "한 번 실패한 쪽과 열 번 실패한 쪽에 같은 패가 일곱 개씩 있다.",
    "460~490번 사이의 회색 점 31개를 센다. 양쪽의 노란 점은 뺀다.",
    "천 칸 위의 자를 한 칸 옮기면 두 구간이 겹친다. 서로 다른 시작점 970개를 독립으로 세지 않는다.",
    "빠져나간 삼 번은 바깥에 남고 주머니에 다른 여섯 패가 있다.",
    "일 번만 남는다. 모두 비운 뒤 새 패를 채운다.",
    "묶음의 경계에 일 번 두 개가 붙는다. 39번 질문의 마지막은 29틱으로 제한한다.",
    "일 번 둘을 양끝에 놓는다. 회전 중 숫자가 잠깐 가려지고 오른쪽 연결선이 가장자리 가까이 온다. 추가로 자르지 않는다.",
    "윗줄 여섯 칸과 아랫줄 여섯 칸을 연결한다.",
    "연달아 여덟 번 빗나간 모습을 전투 확률 예시로 전환한다.",
    "색칠한 칸이 열 개에서 열아홉 개, 스물여덟 개로 늘어난다.",
    "54번에서 12틱에 별과 28칸, 24틱에 별과 10칸이 보인다.",
    "양쪽 모두 성공한 첫 시도 뒤에 물음표가 두 개씩 남는다.",
    "두 번 모두 성공한 면적을 나란히 놓는다. 63번에서는 면적만 남기고 64번에 1%를 공개한다.",
    "두 묶음 양끝의 일 번을 빼고 가운데 열두 개를 센다. 열세 번째라는 문구는 결론을 말할 때만 보인다."
]


def build():
    disk()
    studies.scope(120)
    draft,old,study,_,raw = tokens.documents()
    tokens.validate(draft,old)
    paragraphs(draft)
    lead = read(P/draft['candidateFile'])
    require(lead['fullAudioReviewedByAssistant'] and len(lead['referenceStudy']['sources']['times'])==64
            and len(draft['refmap']['B74'])==8 and sha(RAW)==study['pilot'],
            'Review the full reference order and pilot')
    guide = read(GUIDE)
    plan = deepcopy(draft)
    del plan['gameCandidates']
    plan.update(status='locked',approvedForNarration=True,scriptLocked=True,selected=True,
                pilotAccepted=True,trialComplete=True,voiceTimed=False,finalCapture=False,
                sourceAudio=False,story=tokens.DRAFT,gameShots=games(draft,study),
                constraints=study['constraints'],calculation=tokens.quantities(raw['calculation']),
                sourceUse='실제 화면은 빈틈과 조각의 변화를 보여 준다. 보관과 예고를 추첨으로 세지 않는다. 주머니와 치명타는 이 영상의 실험이다.',
                basis='녹음 대본과 시연 기준을 고정했다. 원음에서 어절을 확인한 뒤 게임 구간의 시작과 끝, 시연 시각, 표지를 정한다.')
    for demo in plan['experiments']:
        demo.update(engineVersion=raw['inputs']['engine']['version'],recording='TokenLab120.cs',
                    settings='두 화면의 번호와 위치를 같은 순간에 비교한다. 0~60은 진행도이며 초 단위가 아니다.')
    env = decisions.inventory()
    require(all(x['inputsFound'] for x in decisions.check(120,plan,env))
            and env['Unity']==raw['inputs']['engine'],'Review engine and assets')
    pin = signature(plan)
    diagnostics = dict(path=RAW.name,sha256=study['pilot'])
    link = dict(n=120,role='pilot-binding',capture=raw['capture'],frames=raw['frames'],
                inputs=dict(plan=pin,assets=raw['inputs']['assets']),trace=raw['trace'],
                originalPlan=raw['inputs']['plan'],diagnostics=diagnostics,guide=study['guide'],
                sampledOnly=True,finalCapture=False,humanApproved=False,localReviewOnly=True)
    tests = parts(plan,raw)
    require(len(NOTES)==len(tests) and guide['assistantSampled'],'Check the pilot sheet notes')
    for i,observation in enumerate(NOTES,1):
        tests[f'D{i}'].update(engine='Unity',observation=observation,matchesExplanation=True,
                    capture=dict(path=LINK.name,sha256=signature(link)),diagnostics=diagnostics)
    bridge = dict(n=120,lessonSha=tokens.DRAFT,planSha=pin,experiments=tests,rawPilot=diagnostics,
                  originalPilotPlan=link['originalPlan'],gameWindows=study['frames'],guide=study['guide'],
                  localReviewOnly=True,humanApproved=False,finalCapture=False)
    log = read(FIELD/'frames.json')
    extra = []
    for name,selected in study['slots'].items():
        row = log['shots'][selected['window']]
        extra.append(dict(path=(FIELD/row['detail']).relative_to(Q).as_posix(),title=name+' · 실제 게임',sha256=row['detailSha']))
    trial = dict(n=120,plan=pin,lockedPlan=pin,pilotSha=signature(bridge),proof=LINK.name,sha256=signature(link),
                 extra=extra,samples={'00064.png':'서른한 번의 빈 구간','00146.png':'두 묶음 양끝의 일 번',
                                     '00184.png':'성공 후 다음 시도','00231.png':'사이의 열두 개'},
                 observation='한 번 뽑고 다시 넣을 때와 남겨 둘 때를 구분한다. 두 묶음의 경계를 옮겨 연속 등장과 최대 간격을 비교한다.',
                 remaining='39번에는 세 번째 패를 가리고 54번에는 성공 뒤에만 확률을 초기화한다. 실제 발화와 화면 전환을 대조한다.',
                 localOnly=True,humanApproved=False,fullFilm=False)
    return {LINK:link,PILOT:bridge,TRIAL:trial,PLAN:plan}


def inventory():
    key,_,_,reused = studies.prepare(120)
    require(key=='517564e5f9f8e124','Recheck native score before binding')
    raw = read(RAW)
    survey = read(Q/'reference-survey.json')['B74']
    log = read(FIELD/'frames.json')
    files = {GAME/'game.mp4':log['source'], Q/'ref-B74-64.jpg':survey['sheet'],
             Q.parent/'reference/chunks/B74-scene.wav':survey['audio'],
             D.parents[1]/'shorts-game-dev-catalog/v1/work/B74.analysis.mp4':survey['source'],
             Path('C:/Windows/Fonts/malgunbd.ttf'):raw['inputs']['font']}
    require(len(reused)==232 and set(reused)=={p.name for p in tokens.W.glob('*.png')},'Pilot PNG count')
    files.update({tokens.W/k:v for k,v in reused.items()})
    files.update({Q/k:v for k,v in raw['sheets'].items()})
    for frame in log['shots'].values():
        for name,pin in SHEETS:
            files[local(FIELD/frame[name],Q)] = frame[pin]
    return files


@contextmanager
def exclusive():
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('120-local-source-verification'):
        worker = read(W/'worker.json')
        def check():
            studies.ready(g,worker)
            studies.scope(120)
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
    return dict(n=120,planSha=sha(PLAN),pilotSha=sha(PILOT),trial=sha(TRIAL),
                story=tokens.DRAFT,channel=voice_profile(),scenes=paragraphs(expected[PLAN]))


def verify_locked():
    proposal = inspect_locked()
    with exclusive() as check:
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
