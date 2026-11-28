"""Show setup cost, encoded positions, and a real data-driven replay."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words

def main():
    n='08';w=Words(n,'08-r2',{'2':[dict(wordIndex=20,recognized='8에는',caption='팔에는',reason='Numeral eight and Korean arm share this reading; original arm context and whole-word timing retained.')]});a=w.anchor
    old=read(HERE/'edit-08-r2.json');source=Path(old['gameplay'][0]['path']);desc='독립 데이터 재생 모형 · 실제 리카드 모델과 엔진 아님'
    first=[a(1,'먼저',0),a(1,'뼈대를 넣습니다',.17,'end'),a(1,'이 작업을',.18),a(1,'반복한다고 생각해 보세요',.45,'end'),a(1,'팔의 수나 윤곽을',.48),a(1,'설정할 대상도 달라집니다',.65,'end'),a(1,'텍스처에 저장했습니다',.99,'end'),dict(end=True,progress=1)]
    verify=[dict(localSeconds=.13,progress=0),a(3,'세 포즈의',.04),a(3,'시간별 칸에 저장하고',.17,'end'),a(3,'재생할 때',.18),a(3,'지금 시간의 칸을',.40),a(3,'읽어 봅시다',.60,'end'),a(3,'점들이 저장된 위치로',.68),a(3,'팔 모양이 되살아납니다',.99,'end'),dict(end=True,progress=1)]
    labels=['검의 수많은 팔마다 뼈대가 필요할까?','팔 하나에서 여러 팔로 · 늘어나는 설정','색 그림 대신 표면의 위치와 방향 데이터','저장된 칸 읽기 → 같은 팔 모양 재생','움직임 저장 방식으로 제작 부담 다루기']
    cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle='엘든 링 · 움직임을 담은 텍스처',clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=w.phrase(3,'팔 모양이 되살아납니다','end'),
        native={'1':native(first,['팔 하나에 뼈대 설정','팔 수와 윤곽이 바뀌면 설정도 변경','표면 움직임을 데이터로 저장'],[0,2,4],[1,3,6],desc),'3':native(verify,['세 포즈의 표면 점 저장','현재 시간에 해당하는 칸 읽기','저장된 점 위치로 팔 모양 재생'],[0,3,6],[2,5,7],desc)},
        selectionReview=old['selectionReview'],gameplayPools={'0':dict(path=str(source),sha256=sha(source),start=134,observedUntil=146),'1':dict(path=str(source),sha256=sha(source),start=180,observedUntil=210)},
        combatAppendix=dict(path=str(source),sha256=sha(source),start=210,observedUntil=220,frames=600,label='실제 리카드 전투 · 연속 10초'),
        beats=[dict(kind=k,role=r,label=labels[i],**({'pool':[0,1,1][[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
    p=HERE/'reference-config-08.json'
    if p.exists():assert read(p)==cfg
    else:save(p,cfg)
    prepare(p)

if __name__=='__main__':main()
