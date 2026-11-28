"""Four separately authored vegetation, prototype, flower and sightline examples."""
import argparse
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words,independent

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',default=['05','06','15','16']);args=p.parse_args()
    src=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources')
    for n in args.episodes:
        assert n in ['05','06','15','16']
        spelling={}
        if n=='05':spelling={'3':[dict(wordIndex=3,recognized='앞에',caption='앞의',reviewKind='possessive-orthography',reason='Both blind transcripts retain the same noun and action; preserve the written possessive ending. Orthographic reconciliation only, no new listening or pronunciation approval.',evidence=independent(n,n,'context-05-3-0-reference.json'))]}
        if n=='15':spelling={'3':[dict(wordIndex=23,recognized='자리의',caption='자리에',reason='Independent complete-sentence recognition of the unchanged source.',evidence=independent(n,n,'context-15-3-16-reference.json'))]}
        w=Words(n,spelling=spelling);a=w.anchor;lock=read(w.lock)
        description='독립 원리 모형 · 실제 게임의 제작 화면 아님'
        if n=='05':
            pools=[(src/'fliq56e0_f0.mp4',271,290),(src/'fliq56e0_f0.mp4',497,508)];order=[0,0,1]
            title='엘든 링 · 비워 둔 풍경의 역할'
            labels=['큰 나무가 많으면 풍경도 좋아질까?','같은 카메라 · 앞의 나무만 크게','실제 열린 풍경과 먼 실루엣','같은 카메라 · 나무를 줄여 시야 확인','작은 식생 너머로 이어지는 먼 풍경']
            first=[a(1,'같은 자리에서',0),a(1,'큰 나무를',.49),a(1,'세워 봅시다',.51,'end'),a(1,'지평선이 가려집니다',.75,'end'),a(1,'놓았느냐입니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'이제 카메라는',.20),a(3,'줄여 봅시다',.51,'end'),a(3,'다시 이어집니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'다시 이어집니다','end')
            n1=native(first,['처음 시야','큰 나무가 먼 풍경을 가림','위치와 크기가 만드는 차이'],[0,2,3],[0,2,4],description)
            n3=native(verify,['가려진 시야','카메라 유지 · 나무 크기 변경','먼 실루엣이 다시 보임'],[0,2,3],[1,2,3],description)
        elif n=='06':
            game=Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4')
            pools=[(game,1629,1644),(game,820,840)];order=[0,1,1]
            title='엘든 링 · 먼저 통과해 보는 임시 공간'
            labels=['이전 모델로 새 월드를 먼저 만든 이유','같은 캐릭터가 좁은 문에서 멈춤','완성 게임의 공간 · 프로토타입 영상 아님','폭 수정 → 다시 이동 → 세부 표현','완성 전에 공간의 요구를 알아내기']
            first=[a(1,'시연의',0),a(1,'지나가게 해 봅시다',.28,'end'),a(1,'폭이 부족하다는',.55),a(1,'부담이 작습니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'문 폭을',.35),a(3,'고친 뒤',.52,'end'),a(3,'다시 이동하고',.90,'end'),a(3,'세부 표현을',.92),a(3,'더합니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'더합니다','end')
            n1=native(first,['캐릭터로 실제 통과 시도','좁은 폭 때문에 진행 불가','세부 제작 전에 구조 확인'],[0,1,2],[1,2,3],description)
            n3=native(verify,['같은 출발과 문','문 폭 수정 후 다시 통과','작동하는 구조에 세부 표현'],[0,2,4],[2,3,5],description)
        elif n=='15':
            game=src/'spON_VMwCq8.mp4';pools=[(game,21,33),(game,268,293)];order=[0,1,1]
            title='엘든 링 · 꽃밭과 길을 함께 만드는 방법'
            labels=['넓은 꽃밭을 모두 하나씩 놓았을까?','가까운 꽃과 넓은 채움의 역할','실제 꽃밭에서 길과 풍경 읽기','길 위의 꽃을 옮기고 걸어 확인','볼 거리와 자리에 작업 집중']
            first=[a(1,'모든 꽃을',0),a(1,'작업량이 커집니다',.20,'end'),a(1,'아무 곳에나',.22),a(1,'흐려질 수 있죠',.58,'end'),a(1,'나눠야 합니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.10),a(3,'가장자리로 옮기면',.58,'end'),a(3,'이동 방향이',.60,'end'),a(3,'다시 보입니다',.95,'end'),a(3,'비교해 보세요',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'비교해 보세요','end')
            n1=native(first,['가까운 개별 꽃','길을 가리는 배치','넓게 채울 곳과 정교하게 다룰 곳'],[0,2,3],[1,2,4],description)
            n3=native(verify,['같은 길과 캐릭터','꽃을 길 가장자리로 이동','길을 걸어 보고 근경과 원경 비교'],[0,2,3],[1,2,5],description)
        else:
            game=src/'fliq56e0_f0.mp4';pools=[(game,269,289),(game,497,508)];order=[0,0,1]
            title='엘든 링 · 움직이는 동안 보이는 목표'
            labels=['출발점에서 보이면 충분할까?','이동하면 기둥 뒤로 가려지는 목표','실제 이동 중 겹치고 드러나는 윤곽','기둥 위치만 변경 · 같은 경로 다시 이동','중요한 순간의 시야를 움직이며 확인']
            first=[a(1,'시연에서',0),a(1,'먼 탑을 가립니다',.44,'end'),a(1,'놓친 문제죠',.50,'end'),a(1,'기둥 위치를 바꾸고',.55),a(1,'다시 이동해 봅시다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'기둥이',.45),a(3,'바뀐 뒤에는',.55,'end'),a(3,'이동 중에도',.64,'end'),a(3,'더 오래 읽을 수 있습니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'더 오래 읽을 수 있습니다','end')
            n1=native(first,['경로를 따라 걸어 보기','처음 위치에서 놓친 가림','수정할 위치 선택'],[0,1,3],[1,2,4],description)
            n3=native(verify,['수정 전 같은 경로','기둥 이동','같은 경로와 카메라로 확인'],[0,2,3],[1,2,4],description)
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,
          verificationEnd=end,native={'1':n1,'3':n3},selectionReview=dict(observation=lock['footageEvidence'].get('sampleReview'),continuousPlayback=False),
          gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
          beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
