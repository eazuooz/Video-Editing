"""Individually authored environment, discovery and balance explanations."""
import argparse
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words,independent

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',default=['13','24','25','32']);args=p.parse_args()
    src=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources')
    for n in args.episodes:
        spelling={}
        if n=='13':spelling={'2':[dict(wordIndex=19,recognized='마쳤습니다.',caption='맞췄습니다.',reason='Independent complete unchanged sentence recognizes the intended verb.',evidence=independent(n,n,'context-13-2-7-reference.json'))]}
        if n=='19':spelling={'1':[dict(wordIndex=25,recognized='전에',caption='전의',reviewKind='possessive-orthography',reason='Written possessive ending; no phoneme or listening approval.',evidence=independent(n,n,'context-19-1-reference.json'))]}
        if n=='22':spelling={'0':[dict(wordIndex=2,recognized='엘덴딩을',caption='엘든 링을',reason='Requires independent sentence recognition of the proper noun.',evidence=independent(n,n,'context-22-0-reference.json'))]}
        if n=='24':spelling={'3':[dict(wordIndex=13,recognized='뒤에',caption='뒤의',reviewKind='possessive-orthography',reason='Written possessive ending; no phoneme or listening approval.',evidence=independent(n,n,'context-24-3-9-reference.json'))]}
        if n=='32':spelling={'2':[dict(wordIndex=3,recognized='1',caption='일',reason='Exact numeric reading of patch version 1.07; retain the complete ASR word edge.'),dict(wordIndex=4,recognized='.07에서',caption='점 영칠에서',reason='Exact numeric reading of patch version 1.07; no interpolation within this ASR word.') ]}
        w=Words(n,spelling=spelling);a=w.anchor;lock=read(w.lock)
        desc='독립 원리 모형 · 실제 개발 도구나 내부 수치 아님'
        if n=='13':
            pools=[(WORK/'sources'/f'daynight-F0hsUIWkkeg-{v}'/'video.mp4',0,10) for v in (20,1800,2700)];order=[0,1,2]
            title='엘든 링 · 하늘과 물체가 같은 공간에 보이려면'
            labels=['하늘만 바꾸면 왜 어색할까?','같은 바위 · 하늘색만 바꾸기','실제 시간과 날씨에 따른 풍경 변화','같은 장면 · 빛과 안개도 함께 조정','배경과 물체를 잇는 빛의 관계']
            first=[a(1,'같은 바위와',0),a(1,'하늘만',.24),a(1,'어둡게 해 봅시다',.80,'end'),a(1,'한낮처럼 밝습니다',.90,'end'),a(1,'이유죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'이번에는',.08),a(3,'하늘과 함께',.24),a(3,'안개도 바꿉니다',.80,'end'),a(3,'보이죠',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'보이죠','end');nl=[['같은 카메라와 바위','하늘색 변경','한낮처럼 밝게 남은 바위'],['동일한 초기 상태','하늘 · 직접광 · 환경광 · 안개 변경','한 공간으로 연결된 표현']]
            phases=[[0,1,3],[0,2,4]];pilots=[[0,2,4],[1,3,4]]
        elif n=='19':
            pools=[(src/'y7G02jp1h0I.mp4',20,38),(Path('D:/Github/VideoEditing/production/batches/animation-18-20261031/contrast-v5/footage/local/elden-margit.mp4'),0,9.9)];order=[0,0,1]
            title='엘든 링 · 보스를 만나기 전의 선택'
            labels=['공격하기 전부터 달라지는 선택','같은 적 · 열린 길에서 관문으로','실제 필드에서 접근 방향 살피기','캐릭터와 적 유지 · 주변 길만 변경','던전에서는 어떻게 만나게 될까?']
            first=[a(1,'같은 적을',0),a(1,'길이 생깁니다',.43,'end'),a(1,'관문이',.52),a(1,'모입니다',.96,'end'),a(1,'달라지죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서는',.04),a(3,'주변 길만 바꿉니다',.43,'end'),a(3,'열린 쪽은',.50),a(3,'관문 쪽은',.60),a(3,'좁아집니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'좁아집니다','end');nl=[['같은 적을 옆으로 접근','출발점 복귀 · 경계 추가','관문으로 모이는 접근'],['동일한 적과 캐릭터','열린 경로 확인','관문을 둔 같은 경로 확인']];phases=[[0,2,3],[0,3,4]];pilots=[[1,2,3],[2,4,5]]
        elif n=='22':
            pools=[(Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4'),1628,1655),(src/'-b1tasnLhCY.mp4',137,154)];order=[0,0,1]
            title='엘든 링 · 같은 세계에서 다른 모험 이야기'
            labels=['같은 장소인데 이야기가 다른 이유','두 캐릭터 · 반대 순서로 발견','실제 탐험의 발견과 선택','같은 장소 · 각자의 발견 순서 기록','발견과 선택이 이어져 나의 모험으로']
            first=[a(1,'두 목표를',0),a(1,'가 보게 합시다',.42,'end'),a(1,'두 번째 장소에',.50),a(1,'정보가 다릅니다',.91,'end'),a(1,'달라지죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연의 두 경로에서',.10),a(3,'차례로 켜 보세요',.42,'end'),a(3,'장소 두 개는',.50),a(3,'순서는 다릅니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'순서는 다릅니다','end');nl=[['같은 두 목적지','반대 순서로 첫 발견','다른 정보를 가진 두 번째 방문'],['두 탐험자의 기록','각자의 첫 발견','같은 장소 · 다른 순서']];phases=[[0,1,3],[0,2,4]];pilots=[[0,1,3],[1,2,4]]
        elif n=='24':
            pools=[(src/'y7G02jp1h0I.mp4',24,42),(src/'y7G02jp1h0I.mp4',223,246)];order=[0,1,1]
            title='엘든 링 · 지금 이겨야만 하는 것은 아니다'
            labels=['강적 앞에서 막혔을 때 다른 선택은?','같은 적 · 재도전과 탐험의 두 길','실제 탐험과 전투 준비의 선택','적은 유지 · 다른 길로 갔다 돌아오기','다음 도전까지의 선택을 열어 두기']
            first=[a(1,'시연의 강적 앞에서',0),a(1,'바로 다시 도전할 수도',.25),a(1,'다른 곳을 탐험하며',.50),a(1,'준비할 수도 있습니다',.93,'end'),a(1,'쉽습니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서는',.08),a(3,'같은 적을 남겨 두고',.25,'end'),a(3,'다른 길로',.50),a(3,'돌아옵니다',.93,'end'),a(3,'열어 둡니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'열어 둡니다','end');nl=[['그대로 남아 있는 강적','다른 경로에서 준비','다시 접근할 수 있는 선택'],['동일한 적','다른 길에서 준비','적을 약화하지 않고 복귀']];phases=[[0,2,3],[0,3,4]];pilots=[[1,2,3],[2,3,4]]
        elif n=='25':
            pools=[(src/'y7G02jp1h0I.mp4',12,28),(src/'fliq56e0_f0.mp4',275,297)];order=[0,1,1]
            title='엘든 링 · 큰 제작 뒤 팀에 남은 것'
            labels=['완성한 모델과 코드만 남을까?','계획 → 시험 → 수정의 경험','완성된 세계 · 팀 성장의 측정 영상 아님','이전 기록으로 다음 확인 항목 선택','자산과 함께 남는 판단 기준']
            first=[a(1,'처음 해 보는 작업에서는',0),a(1,'가늠하기 어렵습니다',.30,'end'),a(1,'만들고 고쳐 본',.60),a(1,'무엇을 먼저 시험할지',.76),a(1,'바탕이 됩니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서는',.05),a(3,'기록으로 남깁니다',.24,'end'),a(3,'다음 작업에서는',.25),a(3,'먼저 고릅니다',.85,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'먼저 고릅니다','end');nl=[['처음 계획하는 작업','시험하며 문제 발견','수정 내용과 판단을 기록'],['이전 시험과 수정 기록','다음 작업에서 기록 참고','먼저 시험할 항목 선택']];phases=[[0,2,3],[0,2,3]];pilots=[[1,2,4],[1,3,4]]
        elif n=='32':
            pools=[(src/'gQ9oo9jrOlo.mp4',8,26),(src/'y7G02jp1h0I.mp4',242,262)];order=[0,1,1]
            title='엘든 링 · 대인전만 따로 조정하는 이유'
            labels=['대인전 조정이 보스전에도 영향을 준다면?','같은 공격 · 공통 수치는 양쪽에 영향','실제 대인전과 보스전은 다른 환경','플레이어 상대만 보정하는 원리','공통 변경과 대인전 전용 보정 구분']
            first=[a(1,'같은 공격을',0),a(1,'적용해 봅시다',.40,'end'),a(1,'공통 수치를',.50),a(1,'둘 다 바뀝니다',.94,'end'),a(1,'여지가 생기죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연의 막대는',.04),a(3,'공통 조정에서는',.40),a(3,'분리 조정에서는',.50),a(3,'막대가 바뀝니다',.94,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'막대가 바뀝니다','end');nl=[['동일한 공격과 두 상대','공통 수치 변경','두 결과가 함께 변경'],['처음과 같은 기준 결과','대인전 전용 보정 적용','플레이어 대상만 변경']];phases=[[0,2,3],[0,3,4]];pilots=[[1,2,3],[2,3,4]]
            desc='독립 계산 예시 · 막대는 게임의 실제 피해 수치 아님'
        else:raise ValueError(n)
        ns={'1':native(first,nl[0],phases[0],pilots[0],desc),'3':native(verify,nl[1],phases[1],pilots[1],desc)}
        extension=WORK/'sources'/f'extended-{n}-reference-v2.json'
        selection=dict(sampleReview=True,continuousPlayback=False,observation=lock['footageEvidence'].get('sampleReview'))
        if extension.exists():selection['sourceExtension']=str(extension)
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,native=ns,
            selectionReview=selection,
            gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
            beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
