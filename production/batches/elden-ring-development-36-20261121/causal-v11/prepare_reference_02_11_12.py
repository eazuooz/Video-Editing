"""Word-anchored fog integration, current-target navigation and same-route testing."""
from pathlib import Path
from prepare_reference_edit import read,save,sha,prepare,HERE,WORK
from prepare_reference_17_18 import word,native

def context(n,key,request):
    lp=HERE/'locked'/f'{key}.json'
    return str(WORK/'voice'/n/sha(lp)[:12]/'independent-context'/sha(HERE/request)[:12]/'review.json')

def spelling(index,recognized,caption,reason,evidence=None):
    return dict(wordIndex=index,recognized=recognized,caption=caption,reason=reason,**({'evidence':evidence} if evidence else {}))

def main():
    for n,key in [('02','02'),('11','11'),('12','12-r3')]:
        lock=HERE/'locked'/f'{key}.json';d=read(lock);src=Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4')
        if n=='02':
            clauses=[[2,7,10,14],[1,5,10,14,18,22,25,28],[3,8,14,16,19],[3,5,9,12,16,21]]
            pools=[(src,1629,1644),(src,821,837)]
            reviews={'0':[spelling(9,'사이에','사이의','Independent complete sentence; same observed word edge.',context(n,key,'context-02-0-reference.json'))],
                '2':[spelling(11,'상까지','산까지','Independent complete sentence, not an alias.',context(n,key,'context-02-2-reference.json'))],
                '3':[spelling(0,'Elden','엘든','Official title transliteration.'),spelling(1,'Ring은','링은','Official title transliteration.')]}
            desc='독립 계산 모형 · 실제 안개 밀도나 성능 수치 아님'
            natives={
              '1':native([word(1,0,0),word(1,5,.20,'end'),word(1,6,.24),word(1,14,.47,'end'),word(1,15,.49),word(1,22,.76,'end'),word(1,28,.99,'end'),dict(end=True,progress=1)],
                  ['카메라에서 바위까지 선 긋기','앞으로 전진하며 안개 확인','앞의 효과 + 다음 효과 → 바위가 흐려짐'],[0,2,4],[1,3,6],desc),
              '3':native([dict(localSeconds=.13,progress=0),word(3,0,.08),word(3,2,.14),word(3,5,.52,'end'),word(3,6,.53),word(3,9,.72),word(3,12,.99,'end'),dict(end=True,progress=1)],
                  ['멀리 갈수록 확인할 점 증가','가까운 안개는 여러 점에서','먼 구간은 단순한 대기 계산으로 연결'],[0,2,4],[1,3,6],desc)}
            end=12;title='엘든 링 · 안개를 한 걸음씩 계산하기'
            labels=['가까운 바위와 먼 풍경은 왜 다르게 흐릴까?','선을 따라 안개의 효과를 쌓기','거리만큼 늘어나는 확인 지점','근거리의 세밀함 + 원거리의 단순한 계산','안개 계산을 나눠 풍경의 거리감 남기기']
            observation='Near rock, far trees and cave opening are sampled actual appearances. Internal sampling, integration and near/far division come from cited technical material; no game-buffer or runtime-performance measurement is asserted.'
            evidence=[]
        elif n=='11':
            clauses=[[3,6,10,14,19,23],[3,6,10,14,18,22,25],[3,6,11,15,19,25],[5,10,16,20,24,28]]
            pools=[(Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources/y7G02jp1h0I.mp4'),91,107),(src,1944,1960)]
            reviews={'2':[spelling(0,'Elden','엘든','Official title transliteration.'),spelling(1,'Ring의','링의','Official title transliteration.'),spelling(5,'네비','내비','Standard Korean spelling of navigation; same technical term.')],
              '3':[spelling(0,'시연해서','시연에서','Independent complete first sentence.',context(n,key,'context-11-3-reference.json'))]}
            desc='독립 경로 탐색 모형 · 게임의 실제 내비메시 아님'
            natives={
              '1':native([word(1,0,0),word(1,6,.24,'end'),word(1,7,.36),word(1,14,.48,'end'),word(1,15,.49),word(1,25,.97,'end'),dict(end=True,progress=1)],
                  ['직진하면 바위에 막힘','걸을 수 있는 바닥과 연결','연결된 바닥을 따라 우회'],[0,2,4],[1,3,5],desc),
              '3':native([dict(localSeconds=.13,progress=0),word(3,0,.06),word(3,1,.12),word(3,3,.40,'end'),word(3,5,.48,'end'),word(3,6,.52),word(3,10,.97,'end'),dict(end=True,progress=1)],
                  ['현재 위치로 가는 길','플레이어가 실제로 이동','이동 뒤 목표 갱신 → 새 경로'],[0,2,4],[1,3,6],desc)}
            end=10;title='엘든 링 · 미래 대신 갈 수 있는 길'
            labels=['적이 내 미래를 아는 걸까?','막힌 직선 대신 연결된 바닥','이동 가능한 공간을 준비하는 내비메시','플레이어 이동 뒤에 경로를 바꾸기','미리 준비하는 것은 미래 입력이 아닌 공간']
            observation='Mounted and human-scale enemies move around terrain. Their exact internal replan timing is not visible. The native model computes BFS over connected ground after target movement, with fixed obstacle and grounded actors.'
            evidence=[]
        else:
            clauses=[[2,8,12,16],[4,7,11,14,20,25],[4,8,12,17,20,24,29],[3,9,13,16,22,29]]
            source=WORK/'sources/stormveil-uS9SiEYW6gE-647-950.mp4';pools=[(source,208,225),(source,230,248)]
            proof=context(n,key,'context-12-r3-1-reference.json')
            reviews={'0':[spelling(0,'엘덴','엘든','Standard proper-name spelling.')],
                '1':[spelling(22,'사이에','사이의','Independent whole sentence; spoken possessive.',proof),spelling(23,'세','새','Independent whole sentence concerns a new route, not three routes.',proof)]}
            desc='독립 검수 모형 · 실제 개발 도구와 측정값 아님'
            natives={
              '1':native([word(1,0,0),word(1,2,.20),word(1,5,.28),word(1,8,.44),word(1,12,.55),word(1,14,.75,'end'),word(1,25,.97,'end'),dict(end=True,progress=1)],
                  ['탑에 올라 옆 탑을 봄','두 탑을 잇는 길 추가','직접 걸어 보고 탐험 판단'],[0,2,4],[1,3,6],desc),
              '3':native([dict(localSeconds=.13,progress=0),word(3,0,.02),word(3,4,.06),word(3,9,.48,'end'),word(3,10,.53),word(3,11,.56),word(3,16,.97,'end'),dict(end=True,progress=1)],
                  ['사람: 새 길을 걸어 보고 판단','자동 검사: 같은 경로 이동','시연용 장애물에 막힌 위치 기록'],[0,4,6],[3,5,6],desc)}
            end=16;title='엘든 링 · 사람이 탐험하고 도구가 검사하기'
            labels=['재미있는 탐험길은 어떻게 다듬을까?','탑에 올라 보고 새 길을 직접 시험','사람의 판단과 자동 검사는 다른 일','같은 다리 · 사람이 걷고 자동 검사도 걷기','탐험의 선택은 사람이 · 기술 문제는 반복 검사로']
            observation='Actual tower ascent and high ledges show completed playable space, not developer test tooling. Native bridge connection is tested on foot; a separate automated actor encounters an explicitly injected obstacle on the same bridge and marks the collision position.'
            evidence=[str(WORK/'sources/stormveil-provenance.json')]
        cfg=dict(episode=n,lock=str(lock),compactBodyTitle=title,clauseEnds=clauses,spellingReviews=reviews,
          verificationEnd=[3,end,'end'],native=natives,additionalEvidence=evidence,
          selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=observation),
          gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=a,observedUntil=b) for i,(p,a,b) in enumerate(pools)},
          beats=[dict(kind=kind,role=role,label=labels[i],observation=observation,**({'pool':pool} if kind=='gameplay' else {}))
             for i,(kind,role,pool) in enumerate([('gameplay','question',0),('unity','problem-and-constraint',None),('gameplay','solution-context',1),('unity','controlled-verification',None),('gameplay','application-and-payoff',1)])])
        p=HERE/f'reference-config-{n}.json'
        if p.exists():assert read(p)==cfg
        else:save(p,cfg)
        prepare(p)
if __name__=='__main__':main()
