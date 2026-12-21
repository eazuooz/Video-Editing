"""B65 observation windows and all selected presentation times in the 47-cue tank cut."""
from fractions import Fraction

import dashboard
from series import P, Q, read, refs, sha, source
from rush114 import require

ROOT=Q/'114'
STUDY=P/'trials/114-field-review-v1.json'
HEARD=P/'trials/114-lead.json'
LOOK=P/'trials/114-observation-v3.json'
PLAN=P/'plans/114.json'
LINKS=(
    (1,6,'화면 아래 확대된 낚싯찌로 시작한다. 모형에서는 노란 구슬이 아직 위에 있는데 조개가 먼저 켜진다.'),
    (7,8,'수조 위아래 눈금은 같은 시간을 나타낸다. 계산 한 번을 한 걸음이라고 부른다.'),
    (9,10,'한 걸음이 끝나는 순간 두 점은 네 칸과 한 칸에 있다. 움직이는 두 점으로 한 번의 계산을 펼쳐 보인다.'),
    (11,19,'같은 속도 차이에 1.25배, 2배를 적용한 뒤 한도를 둔다. 덜 내려가는 경우와 아예 위로 가는 경우를 분리한다.'),
    (20,26,'점선대로라면 세 칸까지 간다. 첫 걸음을 나누니 수면까지 사분의 일, 물속에는 사분의 삼만 남는다.'),
    (27,37,'끝점만 보면 판을 건너뛴다. 선으로 잇고 거리도 바꿔 본다. 세 구슬 모두 물보라를 내지만 조개는 왼쪽만 켜진다.'),
    (38,43,'실제 찌를 확대해도 검사한 거리는 보이지 않는다. 수조에서 흰 점과 노란 구슬 그림 사이에 한 걸음 차이를 둔다.'),
    (44,47,'두 점을 같은 시각에 그린다. 수면을 지날 때와 스위치가 켜질 때를 따로 확인해 첫 질문을 푼다.'),
)


def game_windows(shots,cues):
    windows=[]
    for key,shot in shots.items():
        rows=[c for c in cues if c['shot']==key]
        cut,=shot['cuts']
        name=cut['window']
        points=[p for c in rows for p in c['sourcePts']]
        require(rows and all(c['window']==name and not c['sourceAudio'] and c['scale']=='1/90000'
                             and c['count']==len(c['sourcePts']) for c in rows),'Silent source mismatch')
        require(points[::2]==points[1::2] and all(b-a==3003 for a,b in zip(points[::2],points[2::2])),
                'CFR must retain every selected pair')
        start=cut['pts'].index(points[0])
        require(points[::2]==cut['pts'][start:start+len(points)//2],'Changed original pictures')
        first=rows[0]['start']
        last=rows[-1]['start']+rows[-1]['count']-1
        require(last-first+1==len(points),'Split gameplay')
        ms=Fraction(1000,90000)
        win=dict(window=name,kind=shot['observation'],first=first,last=last,scale='1/90000',
                 firstPts=points[0],lastPts=points[-1],startMs=round(float(points[0]*ms),5),
                 lastMs=round(float(points[-1]*ms),5),unique=len(points)//2)
        require(dashboard.source_shot(shots,win)==shot,'Ambiguous original')
        windows.append(win)
    require([(w['window'],w['first'],w['last'],w['unique'])for w in windows]==
            [('G1',0,151,76),('G2',4782,4949,84)],'Different source windows')
    return windows


def compare(subs):
    require(sha(STUDY)=='db034fa2607fe58b69de2e24a6f23a13f7a1b7c085bac4c92487469bb723c591'
            and sha(HEARD)=='55e6314fec41e13e13f328957213b8def8075d53239b4164872962eaf2043d12'
            and sha(LOOK)=='7bb0a1df1cb26990b21c4fbff67bcfec05af97eff6cc45b5e1a3ef2e85aa1447'
            and sha(PLAN)=='358b78b1be02823d05d838d15860c0f98c6b97d70b311e1e6c95472ca9b52fae','Changed source')
    base=source('B65')
    sound=read(HEARD)
    study=sound['referenceStudy']
    hashes=sound['hashes']
    survey=ROOT/'reference-survey.json'
    ref=read(survey)['B65']
    sheet=ROOT/'ref-B65-64.jpg'
    transcript=Q/'reference/asr/B65.json'
    audio=Q/'reference/chunks/B65-scene.wav'
    require(study['url']==base['url'] and base['sha256']==sha(refs/base['media'])
            and sha(refs/base['local'])==ref['source']==study['source']
            and sha(survey)==study['survey'] and len(ref['times'])==64
            and sha(sheet)==ref['sheet'] and ref['transcript']==sha(transcript)
            and ref['audio']==sha(audio) and sound['fullAudioReviewedByAssistant']
            and sound['referenceListened'] and study['sound']['reviewedSeconds']==[0,study['sound']['seconds']]
            and all(sha(p)==hashes[p.as_posix()] for p in (audio,transcript,sheet,survey)),
            'Original audio or analysis changed')
    plan=read(PLAN)
    gate=read(P/'trials/114-assembly-source.json')['timing']
    clock=ROOT/gate['path']
    require(sha(clock)==gate['sha256'] and read(clock)['plan']==sha(PLAN),'Different clock')
    cues=read(clock)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko'] and line['shot']==c['shot']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Changed cut or speech')
    require(len(cues)==47 and subs[-1]['end']==6005,'Different duration')
    pairs=[]
    for sample,(i,j,note),basis in zip(study['samples'],LINKS,plan['refmap']['B65'],strict=True):
        pairs.append(dict(sourceLabel='B65',ref=sample['seconds'],speech=sample['heard'],sampleRangeOnly=True,
                          cues=list(range(i,j+1)),cutFrames=[[x['start'],x['end']] for x in subs[i-1:j]],
                          note=basis,seen=sample['observed'],extension=note))
    require([i for r in pairs for i in r['cues']]==list(range(1,48)),'Lost or repeated cue')
    return dict(comparison=pairs,gameWindows=game_windows(plan['gameShots'],cues),
                referenceAudio=sha(HEARD),referenceSurvey=sha(survey),referenceSheet=ref['sheet'],
                referenceAudioDigest=ref['audio'],continuousReferencePlayback=False)
