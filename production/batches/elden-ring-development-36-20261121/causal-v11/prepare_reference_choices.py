"""Scene-specific landmark, tactics, reward, retry and cooperative beats."""
import argparse
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words,independent

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',required=True);args=p.parse_args()
    src=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources')
    for n in args.episodes:
        key='34-r2' if n=='34' else n;spelling={}
        if n=='04':spelling={'2':[
            dict(wordIndex=1,recognized='닝의',caption='링의',reason='Independent complete first sentence of unchanged PCM.',evidence=independent(n,key,'context-04-2-opening-reference.json')),
            dict(wordIndex=21,recognized='들을지',caption='들를지',reason='Independent complete last sentence of unchanged PCM.',evidence=independent(n,key,'context-04-2-ending-reference.json'))]}
        if n=='21':spelling={'2':[dict(wordIndex=11,recognized='붓거나',caption='붙거나',reason='Independent full sentence of unchanged PCM.',evidence=independent(n,key,'context-21-2-ending-reference.json'))]}
        w=Words(n,key,spelling);a=w.anchor;lock=read(w.lock)
        desc='독립 원리 모형 · 실제 게임 내부 구현이나 수치 아님'
        if n=='04':
            source=WORK/'sources/elleh--ITj-omBrNU-3760-3970.mp4';pools=[(source,102,114),(source,117,126),(source,129,135)];order=[0,1,2]
            title='엘든 링 · 먼 성에서 가까운 입구까지'
            labels=['멀리 성이 보이는데 어디로 갈까?','같은 경로 · 이동하며 드러나는 단서','실제 교회로 다가가며 입구 발견','먼 성 → 중간 건물 → 가까운 입구','이동 중 발견한 정보가 다음 선택으로']
            first=[a(1,'먼 성',0),a(1,'단서가 적습니다',.20,'end'),a(1,'시연에서는',.25),a(1,'중간 건물이',.40),a(1,'가까워지면',.72),a(1,'입구가 보이게 해 봅시다',.94,'end'),a(1,'생깁니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'캐릭터가',.05),a(3,'성에서',.30),a(3,'건물',.50),a(3,'입구로 옮겨 갑니다',.94,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'차례로 보여 주는 겁니다','end');nl=[['먼 성을 보며 출발','중간 건물이 시야에 등장','가까운 입구가 다음 선택지'],['같은 경로를 따라 이동','성에서 건물로 강조 이동','가까운 입구를 확인']];phases=[[0,3,4],[0,3,4]];pilots=[[1,3,5],[2,3,4]]
        elif n=='21':
            pools=[(src/'y7G02jp1h0I.mp4',238,256),(src/'-b1tasnLhCY.mp4',20,52)];order=[0,1,1]
            title='엘든 링 · 같은 적에게 다른 방법으로'
            labels=['다른 길 말고 다른 전술은?','같은 적 · 가까이 접근하는 전술','실제 멀기트 · 마법과 소환을 활용','같은 적과 배치 · 거리 두고 공격','어디로 갈지와 어떻게 싸울지의 선택']
            first=[a(1,'같은 상대를',0),a(1,'가까이 접근하는 전술과',.35,'end'),a(1,'거리를 벌리는 전술을',.46),a(1,'비교해 봅시다',.58,'end'),a(1,'위치가 달라집니다',.90,'end'),a(1,'나타나는 거죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.06),a(3,'배치는 그대로 두고',.24,'end'),a(3,'플레이어의 준비만',.50),a(3,'바꿉니다',.93,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'비교가 아닙니다','end');nl=[['같은 적과 공간','가까이 이동해 공격 준비','접근에 필요한 위치 확인'],['동일한 적과 출발점','거리 두고 마법 준비','투사체가 거리를 건너감']];phases=[[0,1,4],[0,2,4]];pilots=[[0,2,4],[1,3,4]]
        elif n=='34':
            pools=[(src/'Iwvv9yi089Q-range.mp4',17,30),(src/'fliq56e0_f0.mp4',151,176)];order=[0,1,1]
            title='엘든 링 · 초반 보상의 상승폭'
            labels=['마지막 최대치만 같으면 충분할까?','같은 초반 단계 · 두 상승 곡선','실제 전투 · 패치 효과 측정 영상 아님','초반 상승폭과 마지막 단계를 따로 비교','도움을 언제 나눠 주는지도 중요하다']
            first=[a(1,'시연의 두 그래프에서',0),a(1,'같은 초반 단계를',.30),a(1,'비교해 봅시다',.60,'end'),a(1,'앞쪽 단계가',.70),a(1,'도움을 받습니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'이 그림은',.10),a(3,'조정 방향을 보여 줍니다',.50,'end'),a(3,'초반 상승폭과',.60),a(3,'마지막 단계를',.80),a(3,'따로 확인해 보세요',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'따로 확인해 보세요','end');nl=[['같은 강화 단계','앞쪽 단계에서 더 큰 상승','이른 전투 준비에 주는 도움'],['조정 방향만 표현한 예시','초반 상승폭 비교','마지막 단계 효과도 확인']];phases=[[0,1,3],[0,3,4]];pilots=[[1,2,4],[2,3,5]]
            desc='조정 방향의 도식 · 실제 게임 수치나 패치 효과 측정 아님'
        elif n=='35':
            source=Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4');pools=[(source,1110,1118),(source,1158,1173)];order=[0,1,1]
            title='엘든 링 · 굴렀는데 맞았다면'
            labels=['굴렀는데 왜 체력이 줄었을까?','준비 → 도약 → 충돌을 이어서 보기','실제 회피 모습과 충돌 뒤 체력','같은 공격 · 옆으로 움직일 시작 시점만 변경','실패에서 단서를 찾아 다음 행동 바꾸기']
            first=[a(1,'먼저 맞은 순간보다',0),a(1,'몸을 낮추고',.20),a(1,'무기를 올린 다음',.36,'end'),a(1,'뛰어들어 칩니다',.68,'end'),a(1,'공격을 그대로 두고',.80,'end'),a(1,'시작하는 순간만 바꿉니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.04),a(3,'늦게 피하면 맞고',.48,'end'),a(3,'준비를 보고',.51,'end'),a(3,'먼저 옆으로 움직이면',.78,'end'),a(3,'범위를 벗어납니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'범위를 벗어납니다','end');nl=[['준비 동작 확인','무기 상승 뒤 도약','충돌과 체력 변화까지 보기'],['늦은 회피: 모형의 공격 영역과 겹침','동일한 공격 · 먼저 시작','먼저 옆으로 움직여 영역 밖으로']];phases=[[0,2,3],[0,3,5]];pilots=[[1,3,4],[2,4,5]]
            desc='독립 기하 모형 · 게임의 실제 판정과 무적 시간 아님'
        elif n=='36':
            pools=[(WORK/'sources/coop-hhdLS_wJNt8-0-105.mp4',48,80)];order=[0,0,0]
            title='엘든 링 · 동료와 위치를 맞추는 협력'
            labels=['같은 보스를 둘이 상대하면?','손님 사인 → 호스트 확인 → 소환','실제 협력 전투 · 서로 다른 위치','호스트 정면 접근 · 손님 측면 이동','동료의 움직임이 내 선택에도 영향']
            first=[a(1,'먼저',0),a(1,'손님이 소환 사인을',.12),a(1,'남기고',.24,'end'),a(1,'호스트가 도구로',.30),a(1,'그 사인을 확인한 뒤',.50,'end'),a(1,'선택합니다',.70,'end'),a(1,'두 캐릭터를',.76),a(1,'같은 공간에 모읍니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.08),a(3,'호스트가 정면으로',.25),a(3,'손님은 옆으로 움직입니다',.68,'end'),a(3,'서로의 위치를 보며',.78),a(3,'행동을 맞추는 겁니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'행동을 맞추는 겁니다','end');nl=[['손님: 자기 세계에서 사인 남김','호스트: 도구로 확인 후 선택','손님 소환 뒤 같은 공간'],['둘이 연결된 같은 전장','정면과 측면으로 접근','동료 위치를 보며 각자 행동']];phases=[[0,3,6],[0,2,4]];pilots=[[2,5,7],[1,3,5]]
        else:raise ValueError(n)
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,
            native={'1':native(first,nl[0],phases[0],pilots[0],desc),'3':native(verify,nl[1],phases[1],pilots[1],desc)},
            selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=lock['footageEvidence']),
            gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
            beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
