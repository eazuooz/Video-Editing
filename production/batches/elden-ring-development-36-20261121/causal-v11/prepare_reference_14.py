"""Reviewed Radahn action and explicit whole-word telegraph comparison beats."""
from pathlib import Path
from prepare_reference_edit import read,save,sha,prepare,HERE,WORK
def word(t,w,q,edge='start'):return dict(wordEdge=[t,w,edge],progress=q)
def main():
    lock=HERE/'locked/14.json';source=Path(read(lock)['inputs'][0]['path'])
    evidence=[]
    for name in ['14-attack-detail','14-extension-301-316']:
        p=WORK/'sources'/f'{name}.jpg';assert p.exists();evidence.append(str(p))
    observation='Reviewed preparation, swing and recovery at 266–272.5 and 291–305.3. The latter ends after a clearly visible raised-weapon/launch preparation; no repeated source interval. This is visual cue observation, not proof of player intent, input reading or game collision volumes.'
    cfg=dict(episode='14',lock=str(lock),compactBodyTitle='엘든 링 · 맞기 전의 단서',
      clauseEnds=[[3,7,10,15],[2,4,8,10,15,17,20,23],[6,9,11,15,17,22],[3,7,10,13,16,20,24]],
      verificationEnd=[3,16,'end'],spellingReviews={},additionalEvidence=evidence,
      selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=observation,
        inspectedIntervals=[[266,272.5],[291,305.3]],actualFirstThenSecondAttemptClaim=False),
      gameplayPools={str(i):dict(path=str(source),sha256=sha(source),start=a,observedUntil=b)
                     for i,(a,b) in enumerate([(266,272.5),(291,305.3)])},
      beats=[dict(kind='gameplay',role='question',pool=0,label='닿기 전, 무엇을 보고 피할까?',observation=observation),
        dict(kind='unity',role='problem-and-constraint',label='준비 → 진행 → 회복',observation='Same arena and attacker; show complete swing, then revisit preparation.'),
        dict(kind='gameplay',role='solution-context',pool=1,label='무기와 몸이 알려 주는 다음 위험',observation=observation),
        dict(kind='unity',role='controlled-verification',label='공격은 그대로 · 반응만 먼저',observation='Same attack, radius and start position. Change only responseAt; calculated contact changes red to aqua.'),
        dict(kind='gameplay',role='application-and-payoff',pool=1,label='맞은 순간 이전의 단서를 보기',observation=observation)],
      native={
        '1':dict(anchors=[word(1,0,0),word(1,1,.0312),word(1,3,.1677),word(1,5,.2808),word(1,8,.39,'end'),
          word(1,9,.42),word(1,14,.61,'end'),word(1,16,.6637),word(1,20,.82,'end'),dict(end=True,progress=1)],
          labels=['무기 준비 · 공격 진행 · 회복','준비 자세에 방향이 드러남','이 단서로 움직일 때를 선택'],
          phaseAnchors=[0,5,7],pilotAnchors=[1,3,7],description='독립 원리 모형 · 실제 게임의 판정 범위 아님'),
        '3':dict(anchors=[dict(localSeconds=.13,progress=0),word(3,0,.02),word(3,4,.33),word(3,7,.49,'end'),
          word(3,8,.51),word(3,11,.55),word(3,14,.72),word(3,15,.86,'end'),word(3,16,.99,'end'),dict(end=True,progress=1)],
          labels=['동일 공격 · 늦은 반응','다음에는 준비 동작부터','먼저 이동 → 공격 범위 밖'],
          phaseAnchors=[0,4,7],pilotAnchors=[2,6,7],description='독립 원리 모형 · 반응 시점 하나만 변경')})
    p=HERE/'reference-config-14.json'
    if p.exists():assert read(p)==cfg
    else:save(p,cfg)
    prepare(p)
if __name__=='__main__':main()
