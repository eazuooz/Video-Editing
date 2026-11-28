"""One observed RT-enabled condition plus a controlled general occlusion model."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words

def main():
    n='33';w=Words(n,spelling={'2':[dict(wordIndex=1,recognized='1',caption='일',reason='Exact version-number reading; positive ASR token retained.'),dict(wordIndex=2,recognized='.09',caption='점 영구',reason='Exact decimal version reading; no within-token interpolation.')]});a=w.anchor;lock=read(w.lock)
    source=Path(lock['footageEvidence']['path'])
    first=[a(1,'시연의',0),a(1,'선을',.14),a(1,'기둥이 없으면',.16),a(1,'기둥이 있으면',.42),a(1,'이 확인을',.46),a(1,'그림자가 생길 곳을',.95),dict(end=True,progress=1)]
    verify=[dict(localSeconds=.13,progress=0),a(3,'같은 빛과',.10),a(3,'기둥만',.30),a(3,'함께 바뀝니다',.78,'end'),a(3,'일반 원리입니다',.99,'end'),dict(end=True,progress=1)]
    desc='일반 차폐 원리 모형 · 실제 게임의 구현·성능 측정 아님'
    labels=['옵션을 켠 실제 녹화 · 왜 계산이 더 필요할까?','바닥 한 점에서 광원까지 · 기둥이 가리면?','실제 옵션 적용 상태 · 같은 조건의 전후 비교 아님','빛과 카메라 고정 · 기둥만 이동','이득과 비용은 같은 조건에서 판단']
    pools=[(source,10,30),(source,45,64)];order=[0,1,1]
    cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle='엘든 링 · 빛이 가려지는지 확인하기',clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=w.phrase(3,'일반 원리입니다','end'),
      native={'1':native(first,['빛까지 한 줄로 확인','기둥이 경로를 가림','여러 바닥 지점을 확인'],[0,3,4],[2,3,5],desc),'3':native(verify,['같은 광원 · 같은 카메라','기둥만 옮기기','가려지는 바닥 위치도 변화'],[0,2,3],[1,2,3],desc)},
      selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=lock['footageEvidence']['sampleReview'],matchedGameComparison=False),
      gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
      additionalEvidence=[str(Path(__file__))],
      beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
    path=HERE/'reference-config-33.json'
    if path.exists():assert read(path)==cfg
    else:save(path,cfg)
    prepare(path)

if __name__=='__main__':main()
