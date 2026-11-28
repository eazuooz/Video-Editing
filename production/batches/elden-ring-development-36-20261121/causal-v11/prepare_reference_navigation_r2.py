"""Revised source narration, preserved whole-word edges and visible causal actions."""
import argparse
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare
from prepare_reference_17_18 import native
from semantic_reference_config import Words,independent

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',default=['02','11']);args=p.parse_args()
    src=Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4')
    for n in args.episodes:
        spelling={};key=n+'-r2'
        if n=='02':spelling={'0':[dict(wordIndex=9,recognized='사이에',caption='사이의',reviewKind='possessive-orthography',reason='Retained identical PCM and independent complete sentence; written possessive ending only.',evidence=independent(n,n,'context-02-0-reference.json'))]}
        elif n=='11':spelling={'2':[dict(wordIndex=5,recognized='네비',caption='내비',reason='Standard Korean spelling of navigation, same term and whole word.') ]}
        else:raise ValueError(n)
        w=Words(n,key,spelling);a=w.anchor
        if n=='02':
            pools=[(src,1629,1644),(src,821,837)];order=[0,1,1]
            first=[a(1,'카메라에서',0),a(1,'그어 봅시다',.20,'end'),a(1,'그 선을 따라',.24),a(1,'확인합니다',.47,'end'),a(1,'앞에서 만난',.49),a(1,'더하면',.76,'end'),a(1,'정할 수 있습니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'엘든 링은',.08),a(3,'가까운 안개를',.14),a(3,'자세히 계산하고',.52,'end'),a(3,'먼 구간은',.53,'end'),a(3,'더 단순한',.72,'end'),a(3,'이었습니다',.99,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'이었습니다','end');title='엘든 링 · 안개를 한 걸음씩 계산하기'
            labels=['가까운 바위와 먼 풍경은 왜 다르게 흐릴까?','선을 따라 안개의 효과 쌓기','거리만큼 늘어나는 확인 지점','가까운 안개와 먼 대기의 계산 나누기','안개 계산을 나눠 거리감 남기기']
            nl=[['카메라에서 바위까지 선 긋기','전진하며 안개 확인','앞의 효과 + 다음 효과'],['거리와 함께 늘어나는 점','가까운 안개는 여러 점에서','먼 구간은 단순한 대기 계산']];phases=[[0,2,4],[0,2,4]];pilots=[[1,3,6],[1,3,6]]
            desc='독립 계산 모형 · 실제 안개 밀도나 성능 수치 아님'
        else:
            pools=[(Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources/y7G02jp1h0I.mp4'),91,107),(src,1944,1960)];order=[0,1,1]
            first=[a(1,'플레이어 쪽으로',0),a(1,'바위에 막힙니다',.24,'end'),a(1,'걸을 수 있는',.36),a(1,'표시해 보세요',.48,'end'),a(1,'목표까지 이어지는',.49),a(1,'선택할 수 있습니다',.97,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'이제',.06),a(3,'플레이어를',.12),a(3,'옮겨 봅시다',.40,'end'),a(3,'이동한 위치로',.48),a(3,'목표가 바뀌면',.52,'end'),a(3,'다시 달라집니다',.97,'end'),dict(end=True,progress=1)]
            end=w.phrase(3,'다시 달라집니다','end');title='엘든 링 · 미래 대신 갈 수 있는 길'
            labels=['적이 내 미래를 아는 걸까?','막힌 직선 대신 연결된 바닥','이동 가능한 공간을 준비하는 내비메시','플레이어 이동 뒤 새 경로 찾기','미래 입력이 아닌 공간을 준비하기']
            nl=[['직진하면 바위에 막힘','걸을 수 있는 바닥과 연결','연결된 바닥으로 우회'],['현재 목표로 가는 길','플레이어가 실제로 이동','이동 뒤 목표 갱신 → 새 경로']];phases=[[0,2,4],[0,2,4]];pilots=[[1,3,5],[1,3,6]]
            desc='독립 경로 탐색 모형 · 게임의 실제 내비메시 아님'
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,
            native={'1':native(first,nl[0],phases[0],pilots[0],desc),'3':native(verify,nl[1],phases[1],pilots[1],desc)},
            selectionReview=dict(sampleReview=True,continuousPlayback=False,observation='Retained independently observed original FHD footage; internal algorithms are the cited explanation and authored model, not measurements derived from these frames.'),
            gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
            beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
if __name__=='__main__':main()
