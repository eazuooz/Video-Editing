"""Link the eight B58 observations to the measured narration and Minecraft source clock."""
from fractions import Fraction

import dashboard
from series import D, P, Q, read, refs, sha, source
from flight110 import require


ROOT=Q/'110'
STUDY=P/'trials/110-lead.json'
LOOK=P/'trials/110-observation-v2.json'
PLAN=P/'plans/110.json'
# Speech starts delimit comparisons. The final sound tail extends beyond the last video sample.
EDGES=(0,3.44,6.98,10.5,18.06,21.66,25.3,31.4,35.781958)
LINKS=(
    (1,5,'절벽의 주황빛과 나무통 옆면에 닿는 빛을 구분한다. 먼지가 없을 때 무엇이 안 보이는지 묻는다.'),
    (6,10,'먼지만 더해 같은 다락을 본다. 흩어진 빛 가운데 눈에 오는 몫이 보인다고 설명한다.'),
    (11,14,'한 화소를 통과하는 시선을 위에서 본다. 벽까지 6미터를 반 미터씩 나눈다.'),
    (15,29,'벽에 막힌 세 점과 창을 통과한 네 번째를 짚는다. 빛이 약해진 뒤 눈까지 온 몫을 더한다. 판자가 여섯 곳을 가리자 줄기가 갈라진다.'),
    (30,36,'산 옆의 해는 영상 끝까지 화면 안에 있다. 창이 보이는 다락에서 화면에 남은 밝은 점을 이용하는 방법과 공간의 먼지를 살피는 방법을 비교한다.'),
    (37,42,'같은 방향으로 돌려 창을 화면 밖으로 보낸다. 왼쪽은 더할 점을 잃고 오른쪽은 보이는 먼지에 빛이 계속 닿는다. 이 비교는 시연한 두 방법에 한정한다.'),
    (43,47,'백만 화소마다 열두 번 살피면 천이백만 번이다. 깊이별로 저장한 값을 이웃한 화소가 쓸 수 있다.'),
    (48,59,'판자가 같아도 여덟 줄에서는 사라진 그늘이 예순네 줄에서 돌아온다. 여덟 배는 계산할 칸 수다. 실제로 판자를 뺄 때와 비교하고 첫 질문에 답한다.'),
)


def game_windows(shots,cues):
    windows=[]
    for key,shot in shots.items():
        rows=[row for row in cues if row['shot']==key]
        points=[p for c in rows for p in c['sourcePts']]
        require(rows and len(points)==shot['frames'] and points==shot['cuts'][0]['pts'],
                'Source timestamps changed')
        require(all(c['sourceAudio'] is False and c['scale']=='1/15360'
                    and c['count']==len(c['sourcePts']) for c in rows),'Expected silent original clock')
        require(all(b-a==256 for a,b in zip(points,points[1:])),'Keep 60 distinct source frames per second')
        begin=rows[0]['start']
        end=rows[-1]['start']+rows[-1]['count']
        require(end-begin==len(points),'Split game shot')
        scale=Fraction(rows[0]['scale'])
        window=dict(window=key,kind=shot['observation'],first=begin,last=end-1,scale=rows[0]['scale'],
                    firstPts=points[0],lastPts=points[-1],startMs=round(float(points[0]*scale*1000),5),
                    lastMs=round(float(points[-1]*scale*1000),5))
        dashboard.source_shot(shots,window)
        windows.append(window)
    require([w['window'] for w in windows]==['G1','G2']
            and windows[0]['last']<windows[1]['first']
            and sum(w['last']-w['first']+1 for w in windows)==564,'Check both game windows')
    return windows


def compare(subs):
    require(sha(STUDY)=='d5641e7ffc74df207857ff426d77f4d1e2d4b4c75cafdac0223bed269fa073da'
            and sha(LOOK)=='6259a60364f037f7d1ba83871a97bea701bb691f1c12333a959c63359b120037'
            and sha(PLAN)=='86e2b86c1dd58e17f5bf385a49b27a97627a981fdef6d3e58216980607f26194',
            'Changed reference or script')
    base=source('B58')
    study=read(STUDY)['referenceStudy']
    survey=ROOT/'reference-survey.json'
    ref=read(survey)['B58']
    sound=study['sound']
    require(study['url']==base['url'] and base['sha256']==sha(refs/base['media'])
            and sha(refs/base['local'])==ref['source']==study['source']
            and sha(survey)==study['survey'] and len(ref['times'])==64
            and sha(ROOT/'ref-B58-64.jpg')==ref['sheet']==study['sheet']
            and ref['transcript']==study['transcript']
            and ref['audio']==sound['sha256']==sha(D/sound['file'])
            and sound['reviewedSeconds']==[0,EDGES[-1]],'Check the original, analysis copy and audio separately')
    plan=read(PLAN)
    gate=read(P/'trials/110-voice-gate.json')
    clock=ROOT/gate['timingPath']
    require(sha(clock)==gate['timing'] and gate['plan']==sha(PLAN),'Different timeline')
    cues=read(clock)['cues']
    for i,(sub,c,line) in enumerate(zip(subs,cues,plan['lines'],strict=True),1):
        require(i==c['id']==line['id']==sub['id'] and sub['ko']==line['ko'] and line['shot']==c['shot']
                and sub['start']==c['start'] and sub['end']==c['start']+c['count'],'Different speech or cut')
    require(len(cues)==59 and subs[-1]['end']==8712,'Different duration')
    pairs=[]
    for a,b,sample,(i,j,note) in zip(EDGES[:-1],EDGES[1:],study['samples'],LINKS,strict=True):
        pairs.append(dict(sourceLabel='B58',ref=[a,b],cues=list(range(i,j+1)),
                          cutFrames=[[x['start'],x['end']] for x in subs[i-1:j]],
                          note=sample['heard'],seen=sample['observed'],extension=note))
    require([i for r in pairs for i in r['cues']]==list(range(1,60)),'Lost or repeated cue')
    return dict(comparison=pairs,gameWindows=game_windows(plan['gameShots'],cues),
                referenceAudio=sha(STUDY),referenceSurvey=sha(survey),referenceSheet=ref['sheet'],
                referenceAudioDigest=ref['audio'],continuousReferencePlayback=False)
