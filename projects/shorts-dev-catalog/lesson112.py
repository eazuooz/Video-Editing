"""B62 observation windows and all selected presentation times in the 55-cue mine cut."""
from fractions import Fraction

import dashboard
from series import P, Q, read, refs, sha, source
from flight112 import require

ROOT=Q/'112'
STUDY=P/'trials/112-observation-v1.json'
HEARD=P/'trials/112-reference-listening.json'
LOOK=P/'trials/112-observation-v2.json'
PLAN=P/'plans/112.json'
LINKS=(
    (1,10,'산을 보며 구리 한 칸을 캐는 질문을 던진다. 같은 광석을 두고 다섯 구역과 세 구역의 지도를 번갈아 본다.'),
    (11,17,'돌 세 칸에 같은 번호를 써 본다. 곡괭이가 가운데 돌에 닿을 때 111이 101로 바뀐다.'),
    (18,23,'받침을 없애자 출발 칸이 비고 자갈의 높이가 낮아진다. 도착한 뒤에만 바닥 위 칸에 3을 적는다.'),
    (24,27,'같은 높이에서 수거함 위로 떨어뜨린다. 바닥 칸을 채우지 않고 주울 조각 하나를 남긴다.'),
    (28,42,'구멍이 생기는 순간에서 두 돌의 맞닿은 면으로 옮겨 간다. 모형의 구멍을 펼쳐 사라진 한 면과 생긴 다섯 면을 계산한다.'),
    (43,55,'B에서 D까지 갔다가 돌아온다. 다섯 칸의 기록을 적용한 후 구멍이 남은 자리를 확대하고 처음 지도로 답한다.'),
)


def game_windows(shots,cues):
    windows=[]
    for key,shot in shots.items():
        rows=[c for c in cues if c['shot']==key]
        cut,=shot['cuts']
        name=cut['window']
        points=[p for c in rows for p in c['sourcePts']]
        require(rows and all(c['window']==name and not c['sourceAudio'] and c['scale']=='1/30000'
                             and c['count']==len(c['sourcePts']) for c in rows),'Silent source mismatch')
        require(points[::2]==points[1::2] and all(b-a==1001 for a,b in zip(points[::2],points[2::2])),
                'CFR must retain every selected pair')
        start=cut['pts'].index(points[0])
        require(points[::2]==cut['pts'][start:start+len(points)//2],'Changed original pictures')
        first=rows[0]['start']
        last=rows[-1]['start']+rows[-1]['count']-1
        require(last-first+1==len(points),'Split gameplay')
        ms=Fraction(1000,30000)
        win=dict(window=name,kind=shot['observation'],first=first,last=last,scale='1/30000',
                 firstPts=points[0],lastPts=points[-1],startMs=round(float(points[0]*ms),5),
                 lastMs=round(float(points[-1]*ms),5),unique=len(points)//2)
        require(dashboard.source_shot(shots,win)==shot,'Ambiguous original')
        windows.append(win)
    require([(w['window'],w['first'],w['last'],w['unique'])for w in windows]==
            [('G1',0,207,104),('G2a',2915,3164,125),('G3',6034,6187,77)],'Different source windows')
    return windows


def compare(subs):
    require(sha(STUDY)=='2e326127f474c1bf067c73aebaaa6b916a269b5e1c056f0d6b38c6286cf6fea6'
            and sha(HEARD)=='627005688ec41de49f79bb342f2434ad505db511da49e2715d309d6e8f831b3b'
            and sha(LOOK)=='290f869da9e74aaae2c19461ce61d15ce06f39f1ff6a5d6b6fae5bebb9f62a19'
            and sha(PLAN)=='89271a5a482445620a14eaa85b43bed940c1adc08a631549d46cb110ab6775d7','Changed source')
    base=source('B62')
    study=read(STUDY)['referenceStudy']
    survey=ROOT/'reference-survey.json'
    ref=read(survey)['B62']
    sound=read(HEARD)
    require(study['url']==base['url'] and base['sha256']==sha(refs/base['media'])
            and sha(refs/base['local'])==ref['source']==study['source']
            and sha(survey)==study['survey'] and len(ref['times'])==64
            and sha(ROOT/'ref-B62-64.jpg')==ref['sheet']==study['sheet']
            and ref['transcript']==study['transcript']==sha(Q/'reference/asr/B62.json')
            and ref['audio']==sound['sha']==sha(Q/'reference/chunks/B62-scene.wav')
            and sound['fullReferenceAudio'] and sound['heardSampleRanges']==[[0,264000],[264000,528000],[528000,778519]],
            'Original audio or analysis changed')
    plan=read(PLAN)
    gate=read(P/'trials/112-voice-gate.json')
    clock=ROOT/gate['timingPath']
    require(sha(clock)==gate['timing'] and gate['plan']==sha(PLAN),'Different clock')
    cues=read(clock)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko'] and line['shot']==c['shot']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Changed cut or speech')
    require(len(cues)==55 and subs[-1]['end']==6340,'Different duration')
    pairs=[]
    for sample,(i,j,note),basis in zip(study['comparison'],LINKS,plan['refmap']['B62'],strict=True):
        pairs.append(dict(sourceLabel='B62',ref=sample['sampleSeconds'],sampleRangeOnly=True,
                          cues=list(range(i,j+1)),cutFrames=[[x['start'],x['end']] for x in subs[i-1:j]],
                          note=basis,seen=sample['observation'],extension=note))
    require([i for r in pairs for i in r['cues']]==list(range(1,56)),'Lost or repeated cue')
    return dict(comparison=pairs,gameWindows=game_windows(plan['gameShots'],cues),
                referenceAudio=sha(HEARD),referenceSurvey=sha(survey),referenceSheet=ref['sheet'],
                referenceAudioDigest=ref['audio'],continuousReferencePlayback=False)
