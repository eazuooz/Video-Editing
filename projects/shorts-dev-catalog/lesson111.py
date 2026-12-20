"""B60 observation windows and all selected presentation times in the 44-cue concertina cut."""
from fractions import Fraction

import dashboard
from series import P, Q, read, refs, sha, source
from flight111 import require

ROOT=Q/'111'
STUDY=P/'trials/111-observation-v1.json'
HEARD=P/'trials/111-lead.json'
LOOK=P/'trials/111-observation-v2.json'
PLAN=P/'plans/111.json'
LINKS=(
    (1,7,'실제 연주자의 손부터 짚고 모형을 좁힌다. 자세가 그대로라 오른쪽에 보이는 손만 16cm 빗나간다.'),
    (8,9,'반대편은 붙어 있다. 빈 손잡이 옆 파란 원과 실제 손을 번갈아 본다.'),
    (10,12,'손을 쥔 모양을 겹치면 손목은 손잡이보다 뒤에 있어야 한다. 손목의 목표를 따로 표시한다.'),
    (13,15,'기준 손은 그대로 둔다. 폭만 달라지면 어깨에서 원까지 34.7cm가 39.1cm로 변한다.'),
    (16,21,'팔을 옆에서 보며 점 세 곳을 연결한다. 주름을 펴고 접을 때 팔꿈치 안쪽 각도가 커졌다 작아진다.'),
    (22,28,'어깨와 손목을 고정하고 팔꿈치만 옆으로 돌린다. 주황 표식을 둔 다음 두 뼈 역운동학의 이름을 소개한다.'),
    (29,34,'같은 폭 변화에서 손과 원이 함께 움직인다. 실제 주름이 접히는 방향과 나란히 대조한다.'),
    (35,38,'팔을 모두 펴도 흰 점과 원 사이에 5.7cm가 남는다. 모형에서 측정한 두 지점이다.'),
    (39,44,'주름은 편 채 손잡이만 당긴다. 실제 연주 화면을 한번 더 보여 주고 원 안의 흰 점으로 답한다.'),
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
            [('open',0,51,26),('open',3831,3904,37),('fold',5021,5100,40)],'Different source windows')
    return windows


def compare(subs):
    require(sha(STUDY)=='e29205eb3cac69a615b7afef0fc7946f082a36a43153acb72490044ca41fa2e3'
            and sha(HEARD)=='f782da22f36231cf6de97e26239dbdda1f1197d4221944b451128dd08ecd5b63'
            and sha(LOOK)=='0e1943ab093a5b08e15179b4976c85a130abbca771a4c08cb493dbc474f8ec7e'
            and sha(PLAN)=='28656d96eab9f2011787fb818ca836baa6b54f9c28104ce38145808b4fcb468d','Changed source')
    base=source('B60')
    sound=read(HEARD)
    study=sound['referenceStudy']
    hashes=sound['hashes']
    survey=ROOT/'reference-survey.json'
    ref=read(survey)['B60']
    sheet=ROOT/'ref-B60-64.jpg'
    transcript=Q/'reference/asr/B60.json'
    audio=Q/'reference/chunks/B60-scene.wav'
    require(study['url']==base['url'] and base['sha256']==sha(refs/base['media'])
            and sha(refs/base['local'])==ref['source']==read(STUDY)['referenceReview']['sourceSha256']
            and sha(survey)==read(STUDY)['reference'] and len(ref['times'])==64
            and sha(sheet)==ref['sheet'] and ref['transcript']==sha(transcript)
            and ref['audio']==sha(audio) and sound['fullAudioReviewedByAssistant']
            and sound['referenceListened'] and study['sound']['review']
            and all(sha(p)==hashes[p.as_posix()] for p in (audio,transcript,sheet,survey)),
            'Original audio or analysis changed')
    plan=read(PLAN)
    gate=read(P/'trials/111-voice-gate.json')
    clock=ROOT/gate['timingPath']
    require(sha(clock)==gate['timing'] and gate['plan']==sha(PLAN),'Different clock')
    cues=read(clock)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko'] and line['shot']==c['shot']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Changed cut or speech')
    require(len(cues)==44 and subs[-1]['end']==5420,'Different duration')
    pairs=[]
    for sample,(i,j,note),basis in zip(study['samples'],LINKS,plan['refmap']['B60'],strict=True):
        pairs.append(dict(sourceLabel='B60',ref=sample['seconds'],speech=sample['speechSeconds'],sampleRangeOnly=True,
                          cues=list(range(i,j+1)),cutFrames=[[x['start'],x['end']] for x in subs[i-1:j]],
                          note=basis,seen=sample['observed'],extension=note))
    require([i for r in pairs for i in r['cues']]==list(range(1,45)),'Lost or repeated cue')
    return dict(comparison=pairs,gameWindows=game_windows(plan['gameShots'],cues),
                referenceAudio=sha(HEARD),referenceSurvey=sha(survey),referenceSheet=ref['sheet'],
                referenceAudioDigest=ref['audio'],continuousReferencePlayback=False)
