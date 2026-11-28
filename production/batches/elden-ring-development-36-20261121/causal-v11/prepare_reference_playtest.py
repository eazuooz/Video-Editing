"""Human route evaluation and automated technical testing have separate outcomes."""
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words

def main():
    n='12';w=Words(n,'12-r5',{'0':[dict(wordIndex=0,recognized='엘덴',caption='엘든',reason='Standard Korean spelling of the same proper title; retained whole-word edge.')]});a=w.anchor
    first=[a(1,'높은 곳에서',0),a(1,'건너편 탑을',.20),a(1,'봅시다',.28,'end'),a(1,'싶다면',.44),a(1,'두 탑을 잇는',.55),a(1,'길을 더해 볼 수 있죠',.75,'end'),a(1,'통로를 검토했습니다',.97,'end'),dict(end=True,progress=1)]
    verify=[dict(localSeconds=.13,progress=0),a(3,'시연의 두 과정을',.02),a(3,'사람은',.06),a(3,'걸어 봅니다',.48,'end'),a(3,'자동 검사는',.53),a(3,'같은 구간을',.56),a(3,'문제 위치를 표시합니다',.97,'end'),dict(end=True,progress=1)]
    source=WORK/'sources/stormveil-uS9SiEYW6gE-647-950.mp4';desc='독립 검수 모형 · 실제 개발 도구와 측정값 아님'
    labels=['재미있는 탐험길은 어떻게 다듬을까?','높은 곳에서 보고 새 길을 직접 시험','사람의 판단과 자동 검사는 다른 일','같은 다리 · 사람이 걷고 자동 검사도 걷기','탐험의 선택은 사람이 · 기술 문제는 반복 검사로']
    cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle='엘든 링 · 사람이 탐험하고 도구가 검사하기',clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=w.phrase(3,'문제 위치를 표시합니다','end'),
        native={'1':native(first,['높은 곳에서 건너편 탑을 봄','두 탑을 잇는 길 추가','직접 걸어 보고 탐험 판단'],[0,2,4],[1,3,6],desc),'3':native(verify,['사람: 새 길을 걸어 보고 판단','자동 검사: 같은 경로 이동','시연용 장애물에 막힌 위치 기록'],[0,4,6],[3,5,6],desc)},
        additionalEvidence=[str(WORK/'sources/stormveil-provenance.json')],selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=read(w.lock)['footageEvidence']),
        gameplayPools={str(i):dict(path=str(source),sha256=sha(source),start=s,observedUntil=e) for i,(s,e) in enumerate([(208,225),(230,248)])},
        beats=[dict(kind=k,role=r,label=labels[i],**({'pool':[0,1,1][[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
    p=HERE/'reference-config-12.json'
    if p.exists():assert read(p)==cfg
    else:save(p,cfg)
    prepare(p)

if __name__=='__main__':main()
