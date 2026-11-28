"""Observed field/dungeon and history/present examples with separate picture beats."""
from pathlib import Path
from prepare_reference_edit import read,save,sha,prepare,HERE,WORK
def word(t,w,q,edge='start'):return dict(wordEdge=[t,w,edge],progress=q)
def native(anchors,labels,phases,pilots,description):
    return dict(anchors=anchors,labels=labels,phaseAnchors=phases,pilotAnchors=pilots,description=description)
def main():
    for n in ['17','18']:
        lock=HERE/'locked'/f'{n}.json';d=read(lock)
        source=[Path(d['inputs'][i]['path']) for i in [0,1]]
        if n=='17':
            pools=[(source[0],0,10),(source[1],224,237)]
            clauses=[[3,8,11,15],[4,8,12,15,19,24],[3,8,13,18,20],[5,8,11,14,18,23]]
            observation='Opening: riding out into an open field. Later contiguous 224–237 local-source seconds: descending a tower ladder, turning toward the roof edge and looking down at the lower route. No assertion about the recorder intention. Unity is a continuous field-to-castle route with grounded descent, not a reconstruction of that exact castle map.'
            evidence=[str(WORK/'sources/17-rooftop-selection.json'),str(WORK/'sources/stormveil-provenance.json')]
            labels=['멀리 갈 방향 · 가까운 발판','성에 들어가며 판단 범위가 바뀜','실제 높은 길에서 아래 경로 살피기','같은 캐릭터 · 이어지는 동선','자유로운 탐험과 세밀한 공략']
            desc='독립 원리 모형 · 실제 성 지도의 복제 아님'
            natives={
              '1':native([word(1,0,0),word(1,4,.20),word(1,8,.30,'end'),word(1,9,.32),word(1,12,.54,'end'),
                 word(1,16,.66),word(1,19,.80,'end'),word(1,24,.97,'end'),dict(end=True,progress=1)],
                 ['먼 목표와 방문 순서','성 안의 가까운 경로','발밑과 아래 경로 확인'],[0,3,5],[1,4,6],desc),
              '3':native([dict(localSeconds=.13,progress=0),word(3,0,.08),word(3,4,.30),word(3,6,.32),word(3,8,.54,'end'),
                 word(3,10,.63),word(3,13,.80),word(3,14,.99,'end'),dict(end=True,progress=1)],
                 ['두 목적지 중 성을 선택','성 안으로 진입','위아래 길과 발판을 확인'],[0,3,5],[2,4,6],desc)}
            end=14;title='엘든 링 · 들판과 던전의 선택'
        else:
            pools=[(source[0],143,153),(source[1],38,51)]
            clauses=[[2,6,8,13,16],[4,9,12,15,19,25],[2,4,9,13,16,19],[2,4,7,9,14,18,22]]
            observation='Opening is the original in-game introduction cinematic, not playable action. Later Godrick encounter shows the completed present character. The teaching relationship and recurring emblem are invented examples; no claim about an unpublished Martin manuscript or a specific invented lore event.'
            evidence=[str(HERE/'retained-source-observations.json')]
            labels=['과거의 신화는 현재의 보스와 어떻게 이어질까?','같은 장소 · 과거의 관계에서 현재 모습으로','완성된 게임에서 만나는 인물','관계 → 현재 모습 → 발견하는 흔적','이야기를 만나고 관찰할 대상으로']
            desc='독립 설명용 이야기 · 실제 엘든 링 설정 아님'
            natives={
              '1':native([word(1,0,0),word(1,6,.25),word(1,9,.39,'end'),word(1,10,.40),word(1,15,.60),
                 word(1,19,.83,'end'),word(1,25,.99,'end'),dict(end=True,progress=1)],
                 ['과거 인물과 관계','현재의 인물 · 같은 장소','이전의 표식이 현재에도 남음'],[0,3,5],[1,4,6],desc),
              '3':native([dict(localSeconds=.13,progress=0),word(3,0,.03),word(3,1,.18),
                 word(3,3,.40),word(3,5,.61),word(3,7,.82),word(3,9,.99,'end'),dict(end=True,progress=1)],
                 ['과거 관계의 바탕','현재의 인물과 장소','플레이어가 같은 표식을 발견'],[0,3,4],[2,3,6],desc)}
            end=9;title='엘든 링 · 신화에서 게임의 흔적으로'
        cfg=dict(episode=n,lock=str(lock),clauseEnds=clauses,spellingReviews={},compactBodyTitle=title,
          verificationEnd=[3,end,'end'],selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=observation),
          additionalEvidence=evidence,native=natives,
          gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=a,observedUntil=b) for i,(p,a,b) in enumerate(pools)},
          beats=[dict(kind=kind,role=role,label=labels[i],observation=observation,**({'pool':pool} if kind=='gameplay' else {}))
             for i,(kind,role,pool) in enumerate([('gameplay','question',0),('unity','problem-and-constraint',None),
                ('gameplay','solution-context',1),('unity','controlled-verification',None),('gameplay','application-and-payoff',1)])])
        if n=='18':cfg['beats'][0]['label']='실제 게임 도입 영상 · 과거와 현재'
        p=HERE/f'reference-config-{n}.json'
        if p.exists():assert read(p)==cfg
        else:save(p,cfg)
        prepare(p)
if __name__=='__main__':main()
