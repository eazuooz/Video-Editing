"""Map the 17 B52 speech intervals to actual output frames and silent ARC shots."""
import dashboard
from series import P,Q,read,sha
from verify103_terms import require

ROOT=Q/'106'
STUDY=P/'trials/106-reference-listening.json'
LOOK=P/'trials/106-observation-v2.json'
PLAN=P/'plans/106.json'
# The order in the lesson changes: replay vs. feedback comes before the gait study.
# Never imply the game uses this illustrative table or a particular AMP model.
LINKS=(
    (1,2,'문 안에서 움직이는 다리를 먼저 보여 주고 누가 움직임을 정하는지 묻는다.'),
    (3,5,'같은 시작 자세에서 왜 세 대의 결과가 다른지 질문한다.'),
    (6,10,'정해 둔 동작 대신 두 받침 길이를 읽는 실험을 준비한다.'),
    (11,14,'입력과 출력을 두 길이와 아홉 선택으로 줄여 눈으로 셀 수 있게 한다.'),
    (15,20,'수평에 준 12점에서 움직이는 비용을 빼고, 실제로 표에 들어가는 몫을 구분한다.'),
    (21,27,'연습 한 번의 점수가 바로 앞 행동에 돌아가는 과정을 천천히 본다. 병렬 훈련 규모를 재현하지 않는다.'),
    (49,51,'같은 거리를 걸어도 뛰어도 전진 목표는 만족한다.'),
    (52,53,'판별기는 두 시점의 자세를 본다. 접촉표는 시청자가 발을 읽기 위한 보조 그림이다.'),
    (54,54,'걸음 모양이 닮은 정도를 보상에 더한다.'),
    (49,54,'보행과 뛰기의 접촉 차이를 보고 본보기의 역할을 확인한다.'),
    (55,55,'비교를 본 다음에 AMP라는 이름을 소개한다.'),
    (35,42,'왼쪽을 10 cm 낮춘 뒤 순서 재생과 상태를 다시 읽는 선택을 가른다.'),
    (43,44,'접지한 채 기울었을 때와 완전히 뒤집혔을 때를 나눈다.'),
    (45,47,'네발 로봇 연구에서 몸 돌리기, 다리 펴기, 걷기를 구분한다.'),
    (48,48,'자세에 맞는 동작을 고르는 단계다. 게임의 내부 구현으로 단정하지 않는다.'),
    (56,58,'실제 게임으로 돌아와 학습한 걸음과 물리, 상황별 동작의 조합을 설명한다.'),
    (59,62,'첫 세 대를 다시 보여 주고 수평과 높이를 모두 만족하는 한 대를 확인한다.'),
)


def compare(subs):
    require(sha(STUDY)=='0e4ed250ca23ec3568ddcc916681aeaa8d6e98cf4fbf760286e7c7697586e6ce'
            and sha(LOOK)=='70678cd9d49543b2ff4f320ada1f2709fc18c40df626a8f468a281ea8fce505c'
            and sha(PLAN)=='bd969289f6839c4220f4be3b400891da91ce75b3f47fb52647c2e36f10e78e2b',
            'Recheck reference, recorded plan and selected shots')
    source=read(STUDY)
    ref=read(ROOT/'reference-survey.json')['B52']
    require(ref['sheet']==source['sheet']==sha(ROOT/'ref-B52-64.jpg')
            and source['fullAudioReviewedByAssistant'] and len(ref['times'])==64,'Wrong B52 survey')
    plan=read(PLAN)
    gate=read(P/'trials/106-voice-gate.json')
    path=ROOT/gate['timingPath']
    require(sha(path)==gate['timing'] and gate['plan']==sha(PLAN),'Wrong clock')
    cues=read(path)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Different edit')
    require(len(cues)==62 and subs[-1]['end']==7875,'Wrong cut')
    edges=source['edges']['B52']
    pairs=[]
    for a,b,source_note,(i,j,explanation) in zip(edges[:-1],edges[1:],source['timing']['B52'],LINKS,strict=True):
        intervals=[[x['start'],x['end']] for x in subs[i-1:j]]
        pairs.append(dict(sourceLabel='B52',ref=[a,b],cues=list(range(i,j+1)),cutFrames=intervals,
                          note=source_note,extension=explanation))
    require(len(pairs)==len(LINKS)==len(edges)-1 and pairs[-1]['ref'][1]==52.361,'Incomplete B52 map')
    additions=dict(cues=list(range(28,35)),cutFrames=[subs[27]['start'],subs[33]['end']],
                   note='목표를 높이만, 다시 높이와 수평으로 바꿔 30·50과 40·40을 비교한다.')
    windows=[]
    for k,shot in plan['gameShots'].items():
        rows=[c for c in cues if c['shot']==k]
        points=[t for c in rows for t in c['sourcePts']]
        require(points==shot['cuts'][0]['pts'] and len(points)==shot['frames']
                and all(c['sourceAudio'] is False for c in rows),'Check silent PTS mapping')
        begin=rows[0]['start']
        end=rows[-1]['start']+rows[-1]['count']-1
        require(end-begin+1==len(points),'Noncontiguous shot')
        window=dict(window=k,kind=read(LOOK)['frameReview']['shots'][k]['observation'],
                    scale='1/1000',first=begin,last=end,firstPts=points[0],lastPts=points[-1],
                    startMs=points[0],lastMs=points[-1])
        dashboard.source_shot(plan['gameShots'],window)
        windows.append(window)
    require(len(windows)==3 and sum(a['last']-a['first']+1 for a in windows)==762,'Wrong ARC footage')
    return dict(comparison=pairs,additionalExperiment=additions,gameWindows=windows,
                referenceAudio=sha(STUDY),referenceSurvey=sha(ROOT/'reference-survey.json'),
                referenceSheet=ref['sheet'],continuousReferencePlayback=False)
