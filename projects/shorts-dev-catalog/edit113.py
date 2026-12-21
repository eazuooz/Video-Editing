"""Frame-exact edit for the three water observations and eleven wave experiments."""
import os
from PIL import Image
import catalog_edit as cut
import readback113 as native
import rush113 as rush
import guide113 as guide
import pickup113
from rush113 import clock,require
from series import W,P,Q,read,sha

N=113
ROOT=Q/'113'
STUDY=P/'trials/113-native-readback-v1.json'
OBSERVED='9e2a8ab7b3843a96ed5ff38d390e6f633eded9be95c7645a02832bb70e148b1c'
CAPTURE=ROOT/'readback-630263abb6295455/report.json'
CAPTURE_SHA='4cb53eda1567352bc9fd78e6723a66ef7c81f22042e4b12666f8f2049d47a1b3'
GAME_SHA='824f59704e024d0e541b5874178e815f7e112955bccb6b824c57d25f02adf5b8'
GATE=clock.REPORT
PLAN=clock.source.pinned(P/'plans/113.json',clock.PLAN)
TITLE=tuple(PLAN['header'])
QUESTIONS=PLAN['questions']
BREAKS={int(k):v for k,v in PLAN['breaks'].items()}
SHORT={'Watch the water.':'See the water?',
       'and there’s a splash.':'and water sprays.',
       'Let’s start with one jumper.':'Try one jumper first.',
       'Divide it into little squares.':'Make a grid of squares.',
       'The rim rises by the volume lost.':'That volume lifts the rim.',
       'Look at the centre of our pool.':'Watch the pool’s centre.',
       'That same point rises again.':'That spot rises again.',
       'the surface can look calm briefly.':'can look calm for a moment.'}
SCRIPTS=tuple(sorted(set((*read(P/'trials/113-voice-source-v1.json')['programs'],*pickup113.INPUTS,
    *native.film.PROGRAMS,'readback113.py','test_readback113.py','rush113.py','score113.py',
    'guide113.py','edit113.py','test_edit113.py','trials/113-camera-source-v1.json',
    'trials/113-native-readback-v1.json','trials/113-water-observation-v2.json',
    'trials/113-original-listening.json','trials/113-voice-edit-1.json'))))
DETAILS={
    1:'물 위를 날다 뛰어들면?',2:'물에 닿는 순간을 보세요',3:'물보라가 걷히면 뭐가 남을까요?',
    4:'직접 만든 수영장에서 뛰어 볼게요',5:'둘이 뛰면 물결도 두 배일까요?',
    6:'양쪽에서 똑같이 뛰어 볼게요',7:'물방울이 가라앉고 나면?',
    8:'오른쪽에는 뭐가 더 있을까요?',9:'물방울과 수면을 따로 만들어요',
    12:'각 칸에 어떤 값을 적을까요?',13:'높이는 어디서부터 재나요?',
    15:'밀려난 만큼 어디가 솟을까요?',17:'수면을 잘라 옆에서 보면?',
    18:'이 칸이 이웃보다 낮으면?',19:'반대로 높은 칸은요?',
    20:'높이가 같아도 움직임이 같을까요?',21:'방금까지 올라오던 칸을 보세요',
    22:'올라오던 물은 바로 멈출까요?',23:'이웃의 높이도 바뀌겠죠?',
    24:'첫 발에서 생긴 고리를 보세요',26:'다음 고리는 어디서 생길까요?',
    27:'배 옆을 보세요',28:'양쪽 물보라가 만나면?',
    29:'같은 자리에서 비교해 볼게요',30:'가운데 흰 점이 기준입니다',
    32:'혼자 뛴 높이를 기억해 두세요',34:'첫 착지 후 같은 시간에 비교해요',
    35:'두 물결의 높은 곳이 만나면?',36:'혼자 뛰었을 때와 비교해 보세요',
    38:'둘이 뛴 건 같은데 왜 다르죠?',39:'가운데 흰 점을 다시 보세요',
    40:'왼쪽에서 온 물결만 보면?',41:'오른쪽에서 온 물결은요?',42:'두 높이를 더하면?',
    44:'시간을 조금 더 흘려보낼게요',45:'같은 점이 다시 솟아요',
    46:'물결이 가파른 곳을 보세요',47:'오른쪽에만 물방울을 더하면?',
    48:'물방울을 꺼도 높이가 같을까요?',49:'배 뒤에 남는 흰 띠를 보세요',
    50:'흰 띠만 보고 높이를 알 수 있나요?',51:'두 사람의 착지 시각을 바꿔 봤어요',
    52:'왼쪽은 높은 곳끼리 만났어요',53:'오른쪽 물결은 어떻게 만났죠?',
    54:'잔잔해 보인 다음도 살펴보세요',
}
REACTIONS={5:'puzzled',16:'puzzled',36:'relief',39:'puzzled',50:'puzzled'}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def samples(cues):
    out=[]
    for c in cues:
        i=c['id']
        keys={0,c['count']//2,c['count']-1,c['edges']['start'],c['edges']['release']-1}
        if 'sourcePts' in c:
            keys.update(range(0,c['count'],8))
            if i==3:
                keys.update(range(6))
                keys.update(range(58,66))
        else:
            ticks=c['clockFrames']
            for instant in set(ticks):
                if instant%4==0 or instant in (3,5,9,18,27,45,54):
                    keys.add(ticks.index(instant))
            if c['changes']:
                j=c['changes']['frame']
                keys.update((j-1,j,j+1))
        out.extend([i,c['start']+j] for j in sorted(keys) if 0<=j<c['count'])
    return out


def combined(job):
    score=CAPTURE.with_name('poses.jsonl')
    require(sha(score)==job['scoreSha'],'Other native observations')
    return dict(job,score=os.path.relpath(score,W))


def inputs():
    scripts=cut.check_sources(N,SCRIPTS)
    study=clock.source.pinned(STUDY,OBSERVED)
    meta,job,rows,data,mapping=native.inputs()
    report=clock.source.pinned(CAPTURE,CAPTURE_SHA)
    require(not study['holds'] and not report['flags'] and study['proof']==CAPTURE_SHA
            and report['timing']==meta['timing']==study['timing'] and len(report['probes'])==641
            and study['driver']==sha(P/'readback113.py') and report['sheets']==study['sheets']
            and all(sha(CAPTURE.parent/k)==v for k,v in study['sheets'].items()),'Review the wave tank')
    for i,((path,digest,trace,mesh),entry,row) in enumerate(zip(mapping,report['probes'],rows,strict=True)):
        require(entry['index']==i and entry['source']==meta['layout'][i] and entry['id']==row['id']
                and entry['frame']==row['frame'] and entry['tick']==row['tick']
                and sha(path)==entry['sha256']==digest,'Changed Unity source')
    game=rush.prepare(job)
    require(rush.field.digest(game)==GAME_SHA and job['frames']==5906 and job['engineFrames']==5337
            and len(game['frames'])==569 and job['scoreSha']==study['editionData'],'Wrong timing')
    gate=clock.source.pinned(GATE,clock.GATE)
    pins=dict(n=N,plan=clock.PLAN,voice=clock.VOICE,timing=meta['timing'],capture=CAPTURE_SHA,panels=GAME_SHA,
              voiceGate=clock.GATE,listening=gate,music=sha(cut.M),sources=scripts)
    return PLAN,combined(job),mapping,game,pins


def material(edition,c,n):
    j=n-c['start']
    require(0<=j<c['count'],'Wrong frame')
    if 'sourcePts' in c:
        r=edition.gameIndex[n]
        require((r['id'],r['shot'],r['sourcePts'])==(c['id'],c['shot'],c['sourcePts'][j]),'Wrong water insert')
        if not hasattr(edition,'reader'):
            edition.reader=rush.Reader()
        return edition.reader.get(r)
    shot,slot,index=c['views'][j]
    row=edition.poses[index]
    require(shot==c['shot'] and slot==j and row['id']==c['id'] and row['frame']==c['clockFrames'][j],
            'Pose does not match the cue')
    path,digest,trace,mesh=edition.engine[index]
    require(sha(path)==digest,'Camera changed')
    with Image.open(path) as image:
        return guide.panel(image,row)
