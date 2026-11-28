"""Movement, interdepartmental checks, weight and fair comparison picture beats."""
import argparse
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',default=['20','23','26','31']);args=p.parse_args()
    src=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources')
    for n in args.episodes:
        w=Words(n,n+'-r2');a=w.anchor;lock=read(w.lock);desc='독립 원리 모형 · 실제 게임의 수치나 제작 화면 아님'
        if n=='20':
            pools=[(Path(lock['footageEvidence']['observations'][0]['path']),0,16),(WORK/'sources/stormveil-uS9SiEYW6gE-647-950.mp4',163,178)];order=[0,1,1]
            title='엘든 링 · 먼 길과 눈앞의 틈은 다른 문제'
            labels=['빠르게 달리면 모든 길이 열릴까?','같은 출발과 목표 · 걷다가 기승','실제 지붕의 도약과 착지','같은 틈 · 걷기 대신 점프','기승은 거리 · 점프는 지형의 선택']
            first=[a(1,'시연에서',0),a(1,'걷다가',.25),a(1,'말을 타 봅시다',.30,'end'),a(1,'넓은 들판에서는',.36),a(1,'이동할 수 있습니다',.88,'end'),a(1,'않죠',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서도',.04),a(3,'그대로 둡니다',.24,'end'),a(3,'걸어서 멈췄던',.30),a(3,'점프하면',.46),a(3,'건너편에 착지할 수 있습니다',.80,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'건너편에 착지할 수 있습니다','end');nl=[['같은 출발과 목표','걷기에서 기승으로','넓은 거리를 이동'],['같은 지붕과 출발점','틈 앞에서 멈춤 → 점프','실제 발 위치가 지붕에 착지']];phases=[[0,2,4],[0,2,5]];pilots=[[1,3,4],[2,4,5]]
        elif n=='23':
            pools=[(src/'y7G02jp1h0I.mp4',28,48),(WORK/'sources/stormveil-uS9SiEYW6gE-647-950.mp4',230,246)];order=[0,1,1]
            title='엘든 링 · 통로 하나를 바꾸면 생기는 일'
            labels=['길 수정이 배경팀 일만일까?','통로 폭 변경 → 이동과 가림 변화','완성 게임의 공간 · 제작 중 화면 아님','이동 · 적 · 시야 · 조명 함께 확인','서로 연결된 변경을 함께 확인하기']
            first=[a(1,'시연에서',0),a(1,'통로 폭을 바꾸면',.37,'end'),a(1,'적이 지나갈 경로와',.60,'end'),a(1,'카메라가 보는 범위가',.81,'end'),a(1,'빛과 가림도',.90),a(1,'겁니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'길을 고친 뒤',.37,'end'),a(3,'이동',.39,'end'),a(3,'적',.61,'end'),a(3,'시야',.81,'end'),a(3,'조명을',.90,'end'),a(3,'확인해 보세요',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'확인해 보세요','end');nl=[['같은 통로의 폭 수정','캐릭터와 적이 이동','같은 광원과 달라진 가림'],['폭 수정','플레이어와 적 이동 확인','시야와 그림자 확인']];phases=[[0,1,4],[0,2,4]];pilots=[[0,2,4],[1,3,6]]
        elif n=='26':
            pools=[(src/'y7G02jp1h0I.mp4',54,72),(src/'-R05er9E4io.mp4',289,306.5)];order=[0,1,1]
            title='엘든 링 · 무게는 모델만으로 전해지지 않는다'
            labels=['같은 칼인데 왜 무게가 다르게 보일까?','같은 무기 · 손과 전신 동작 비교','실제 준비 → 공격 → 균형 회복','무기와 카메라 고정 · 몸의 동작만 변경','힘을 주고 받아내는 과정 보기']
            first=[a(1,'한쪽은',0),a(1,'몸을 준비시킨 뒤',.40,'end'),a(1,'돌리고',.64,'end'),a(1,'회복하게 해 봅시다',.93,'end'),a(1,'일부입니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.12),a(3,'무기와 카메라는',.40),a(3,'동작만 비교합니다',.64,'end'),a(3,'더 크게 바꾸는 것이',.93),a(3,'아닙니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'아닙니다','end');nl=[['같은 칼 · 같은 구도','손만 이동 / 몸을 돌려 공격','회복까지가 공격 동작'],['비교 조건 유지','몸의 준비와 공격','모델 확대 없이 무게 표현']];phases=[[0,1,3],[0,2,4]];pilots=[[1,2,3],[2,3,5]]
        elif n=='31':
            pools=[(src/'Xeu54vhqdSQ.mp4',181,198),(Path(lock['inputs'][1]['path']),41,60)];order=[0,1,1]
            title='엘든 링 · 성능 차이를 비교하려면'
            labels=['다른 장면의 숫자로 순위를 정해도 될까?','같은 경로라도 시야가 다르면','실제 성능 표시 · 서로 다른 시험 조건','같은 경로 · 카메라 조건도 맞추기','무엇을 같게 두었는지 먼저 확인']
            first=[a(1,'숲에는',0),a(1,'가림이 많습니다',.44,'end'),a(1,'하늘에는',.50),a(1,'보는 곳이 다르면',.65),a(1,'조건을 맞춰야 합니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서는',.04),a(3,'같은 길을 걸은 뒤',.49,'end'),a(3,'카메라를 맞춰',.50,'end'),a(3,'다시 걸어 봅니다',.94,'end'),a(3,'대상도 같아집니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'대상도 같아집니다','end');nl=[['첫 번째 시야와 경로','다른 시야에서 같은 경로','장면 조건이 섞인 비교'],['같은 경로와 첫 시야','카메라 위치와 방향 일치','화면에 들어오는 대상도 일치']];phases=[[0,2,3],[0,3,4]];pilots=[[1,2,4],[2,3,4]]
            desc='독립 비교 모형 · 실제 GPU 성능 측정 아님'
        else:raise ValueError(n)
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,
            native={'1':native(first,nl[0],phases[0],pilots[0],desc),'3':native(verify,nl[1],phases[1],pilots[1],desc)},
            selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=lock['footageEvidence'].get('sampleReview'),notes='Original real-time footage intervals, independent native models. Real game sources are not a controlled before/after experiment. No original developer tooling or benchmark measured by our diagrams.'),
            gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
            beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
