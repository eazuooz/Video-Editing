"""Bind surface and frame-delivery explanations to the actual spoken word edges."""
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words,independent

def main():
    for n in ['29','30']:
        spelling={}
        if n=='29':
            for t,j,actual,caption in [(1,10,'화면에','화면의'),(3,13,'바닥에','바닥의')]:
                spelling[str(t)]=[dict(wordIndex=j,recognized=actual,caption=caption,reviewKind='possessive-orthography',reason='Complete independent context retains every word. Written possessive ending only; no phonetic/listening approval.',evidence=independent(n,n,f'context-29-{t}-surface-reference.json'))]
        else:
            spelling={'2':[dict(wordIndex=2,recognized='PC',caption='피시',reason='Exact acronym reading, whole recognized word retained.'),dict(wordIndex=20,recognized='2024년',caption='이천이십사 년',reason='Exact year reading, whole recognized word retained.') ]}
        w=Words(n,spelling=spelling);a=w.anchor
        if n=='29':
            p=WORK/'sources/snow-assassin/local-time/video.mp4';pools=[(p,20,43)];order=[0,0,0]
            title='엘든 링 · 화면과 바닥의 위치'
            labels=['카메라가 돌아도 땅에 남는 흔적','화면에만 붙인 무늬는 미끄러진다','실제 눈밭의 흔적 · 구현 방식의 증거 아님','같은 카메라 · 같은 바닥 위치에 연결','화면의 점에서 표면의 위치로']
            first=[a(1,'시연에서',0),a(1,'카메라가',.12),a(1,'미끄러집니다',.90,'end'),a(1,'알아야 합니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'이번에는',.04),a(3,'같은 카메라로',.12),a(3,'남죠',.90,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'남죠','end');nl=[['같은 무늬와 바닥 기준점','카메라 회전','무늬와 바닥 기준점이 어긋남'],['같은 시작 위치','표면 위치에 무늬 연결','회전해도 같은 바닥에 남음']];phases=[[0,1,2],[0,2,3]];pilots=[[0,1,2],[1,2,3]]
            desc='표면 위치를 설명하는 독립 모형 · 게임의 실제 셰이더 아님'
        else:
            p=WORK/'sources/rt-GFy7USdE-l8-255-390/local-time/video.mp4';pools=[(p,11,30),(p,111,129)];order=[0,1,1]
            title='엘든 링 · 평균과 화면 도착 간격'
            labels=['평균이 같아도 움직임이 끊길까?','같은 거리 · 시간 · 갱신 횟수','원본 측정 그래프 · 2024년 패치 녹화','긴 간격 동안 같은 자세가 유지된다','평균 수치와 도착 간격을 함께 보기']
            first=[a(1,'시연에서는',0),a(1,'같은 시간에',.10),a(1,'다른 쪽은',.26),a(1,'기다리게 합시다',.465,'end'),a(1,'끊겨 보입니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.10),a(3,'긴 막대가',.26),a(3,'유지됩니다',.464,'end'),a(3,'다음 화면이',.466),a(3,'도착한 겁니다',.91,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'도착한 겁니다','end');nl=[['같은 두 경로','한쪽은 다음 화면을 기다림','갱신 수는 같고 간격은 다름'],['동일한 경로를 다시 확인','긴 막대 · 자세 유지','다음 화면이 뒤늦게 도착']];phases=[[0,2,4],[0,2,4]];pilots=[[1,2,4],[1,3,5]]
            desc='독립 시간 간격 모형 · 실제 게임 측정값 아님'
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,
          native={'1':native(first,nl[0],phases[0],pilots[0],desc),'3':native(verify,nl[1],phases[1],pilots[1],desc)},
          selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=read(w.lock)['footageEvidence']['sampleReview']),
          gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
          beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        if n=='30':cfg['additionalEvidence']=[str(HERE/'render_reference_detail.py')]
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
