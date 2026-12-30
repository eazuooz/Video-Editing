"""Align the eight sections of B63 with 54 cues and three silent Horizon excerpts."""
from pathlib import Path
from fractions import Fraction
import dashboard
from series import P,Q,read,refs,sha,source
from rush113 import require

ROOT=Q/'113'
STUDY=P/'trials/113-basin-observation-v2.json'
HEARD=P/'trials/113-lead.json'
LOOK=P/'trials/113-water-observation-v2.json'
PLAN=P/'plans/113.json'
CLOCK=ROOT/'timing-df7856bfd02b93f267f0-bdd0948c1ae2.json'
LINKS=[
 (1,5,'날개가 물에 닿는 장면에서 시작한다. “둘이 같이 뛰면 물결도 두 배가 될까요?”라고 물어 수면 높이로 관심을 돌린다.'),
 (6,10,'물방울을 두 쪽에 똑같이 놓고 수면에 남는 물결을 비교한다. 위에서 본 수영장으로 시점을 바꾼다.'),
 (11,13,'격자 한 칸의 높이에 집중한다. 잔잔한 수면을 0으로 두면 위와 아래를 비교할 수 있다.'),
 (14,15,'발이 누른 칸이 내려간 시점에 둘레가 솟는 것을 함께 읽는다.'),
 (16,23,'이웃 네 칸이 미는 방향과 직전부터 움직이던 방향을 나눠 본다. 밀어 올리는 힘이 줄어도 물은 더 올라간다.'),
 (24,45,'걸음의 위치와 원의 중심을 연결한다. 배 양옆의 물보라를 본 뒤 별도 실험에서 한 점을 잰다. 1.94 mm에서 두 사람이 동시에 뛰면 3.87 mm, 0.15초 어긋나면 그 순간 −0.02 mm다. 조금 지나 다시 1.41 mm로 오른다.'),
 (46,48,'같은 모형에서 튀는 물방울만 꺼 본다. 어느 쪽이나 수면의 높이는 같다.'),
 (49,54,'배 뒤 흰 자국으로는 물 높이를 알 수 없다. 모형에서 솟은 곳끼리 만날 때와 골이 함께 올 때를 비교해 잠깐 잔잔해지는 이유를 보여 준다.'),
]

def game_windows(shots,cues):
    result=[]
    for key in ('G1','G2','G3'):
        shot=shots[key]
        cut,=shot['cuts']
        rows=[r for r in cues if r['shot']==key]
        pts=[p for row in rows for p in row['sourcePts']]
        require(rows and all(r['window']==cut['window'] and r['scale']=='1/15360' and not r['sourceAudio']
                and r['count']==len(r['sourcePts']) for r in rows),'Unbound gameplay')
        start=cut['pts'].index(pts[0])
        a=rows[0]['start']
        b=rows[-1]['start']+rows[-1]['count']
        require(pts==cut['pts'][start:start+len(pts)] and len(pts)==b-a and
                all(y-x==256 for x,y in zip(pts,pts[1:])),'Different cut or repeated frame')
        scale=Fraction(1000,15360)
        win=dict(window=cut['window'],kind=shot['observation'],first=a,last=b-1,scale='1/15360',
                 firstPts=pts[0],lastPts=pts[-1],startMs=round(float(pts[0]*scale),5),
                 lastMs=round(float(pts[-1]*scale),5),unique=len(pts))
        require(dashboard.source_shot(shots,win)==shot,'Wrong source interval')
        result.append(win)
    require([(w['window'],w['first'],w['unique']) for w in result]==
            [('dive',0,183),('wake',2691,129),('turn',5150,257)],'Different game positions')
    return result

def compare(subs):
    require(sha(STUDY)=='f7741ac003773e092d3b0d987b8c4f0c8f77d3f8bf254bf3a6307cee03a39e2d'
            and sha(HEARD)=='69dd38c4840c8f8941ab6cc37001d9464d806fcab3a860534f8e4fa3fe94d78f'
            and sha(LOOK)=='28bccb4b4d15b5e6e062bf12f0405641a0cb3a86f166835c6c14636de13871ea'
            and sha(PLAN)=='2bcce7333a6d7bb1a3ed9d55d2b423bbb72aa69a20892c1488cab35fd4ed101a'
            and sha(CLOCK)=='bdd0948c1ae23a3957efe66cde06bbe204633cfc9cac7fbc29a00c6657449fe2','Changed lesson')
    lead=read(HEARD)
    base=source('B63')
    study=lead['referenceStudy']
    survey=ROOT/'reference-survey.json'
    ref=read(survey)['B63']
    require(lead['fullAudioReviewedByAssistant'] and lead['referenceListened'] and
            study['url']==base['url'] and len(ref['times'])==64 and
            all(sha(Path(p))==h for p,h in lead['hashes'].items()) and
            sha(refs/base['media'])==base['sha256'] and sha(refs/base['local'])==ref['source'] and
            sha(Q/'reference/asr/B63.json')==ref['transcript'] and
            sha(Q/'reference/chunks/B63-scene.wav')==ref['audio'] and
            sha(ROOT/'ref-B63-64.jpg')==ref['sheet'],'Reference evidence changed')
    plan=read(PLAN)
    cues=read(CLOCK)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko'] and line['shot']==c['shot']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Changed cue')
    require(len(cues)==54 and subs[-1]['end']==5906,'Duration')
    pairs=[]
    for sample,(a,b,note),basis in zip(study['samples'],LINKS,plan['refmap']['B63'],strict=True):
        pairs.append(dict(sourceLabel='B63',ref=sample['seconds'],speech=sample['speechSeconds'],
                          sampleRangeOnly=True,cues=list(range(a,b+1)),
                          cutFrames=[[x['start'],x['end']] for x in subs[a-1:b]],note=basis,
                          seen=sample['observed'],extension=note))
    require([i for row in pairs for i in row['cues']]==list(range(1,55)),'Lost or repeated cue')
    return dict(comparison=pairs,gameWindows=game_windows(plan['gameShots'],cues),
                referenceAudio=sha(HEARD),referenceSurvey=sha(survey),referenceSheet=ref['sheet'],
                referenceAudioDigest=ref['audio'],continuousReferencePlayback=False)
