"""Use observed failed dodges without inventing a successful game trial."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
    source=Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4')
    parent=read(HERE/'locked/02.json')
    rights=next(x for x in parent['footageEvidence']['retainedRights'] if 'xGMXMs1rVns' in x['url'])
    assert sha(source)==rights['sha256']
    ko=[
      '굴렀는데도 체력이 줄었습니다. 같은 적에게 다시 도전할 때는 무엇부터 바꿔야 할까요?',
      '먼저 맞은 순간보다 앞을 봅시다. 적이 몸을 낮추고 무기를 올린 다음 뛰어들어 칩니다. 시연에서는 이 공격을 그대로 두고, 플레이어가 피하기 시작하는 순간만 바꿉니다.',
      '실제 전투에서는 구르는 모양만 보고 성공했다고 생각하기 쉽습니다. 준비 동작부터 충돌 뒤 체력까지 이어서 봐야, 피하는 시점과 방향을 다시 살펴볼 수 있습니다.',
      '시연에서 늦게 피하면 맞고, 준비를 보고 먼저 옆으로 움직이면 범위를 벗어납니다. 재도전은 같은 행동의 반복이 아니라, 실패에서 찾은 단서로 다음 행동을 고치는 과정입니다.'
    ]
    en=[
      'The player rolled, but health still fell. What should we change when trying the same enemy again?',
      'Look before the hit. The enemy lowers their body, raises their weapon, then leaps forward to strike. Our demonstration keeps that attack unchanged and changes only when the player starts evading.',
      'In actual combat, the rolling pose alone can look like success. Watch from the preparation through contact and the health change to reconsider the timing and direction of the dodge.',
      'In our model, a late response is hit. Moving sideways earlier from the preparation cue leaves the attack region. A retry is not simply repeating an action: it changes the next action using a clue from the failure.'
    ]
    observation=WORK/'sources/35-failed-roll-context.json'
    reference=Path('D:/Github/VideoEditing/projects/shorts-mario-one-action/production/local/tts-execution.json')
    result=dict(id='35',version='causal-v11',scriptLockedForVoice=True,narrationKo=ko,narrationEn=en,
      claimEvidence=[dict(url='https://blog.ja.playstation.com/2022/01/29/20220129-eldenring/',reviewed='2026-11-28',scope='Direct Miyazaki interview: remembering events, learning from mistakes and enjoying the repeated challenge. Specific attack and health changes are our observed footage analysis, not claims about internal hitbox or input timing.')],
      footageEvidence=dict(retainedRights=[dict(rights,path=str(source),candidateLocalRanges=[[1110,1118],[1158,1173]])],
        sampleReview='Soldier of Godrick: preparation, forward leap, player roll and visible health loss. Neither selected attempt establishes a successful same-attack dodge. Later death banner excluded. Actual input, invulnerability windows and precise cause of each hit are not measured.',
        contactSheet=str(observation.with_suffix('.jpg')),continuousPlaybackReviewed=False,audioUse='video only',timedFinalSelection='After measured voice timing, retain chronological source windows without replay or speed changes.'),
      demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod='CausalRetryReference',classification='independent illustrative geometric model, not the game hitbox or invulnerability implementation',
        persistentObjects=['same foot attacker','same player starting position','same arena','same attack trajectory and contact time'],variable='Only start time of identical sideways response',
        before='Late response overlaps attack region at contact.',action='Repeat own model with earlier response from visible preparation cue.',after='Player is outside the unchanged region at contact.',finalVoiceTimedCapture=False),
      inputs=[dict(path=str(p),sha256=sha(p)) for p in [source,HERE/'locked/02.json',observation,reference,HERE/'reference-adoption-20261128.json']],humanReview='pending',finalRenderComplete=False)
    dest=HERE/'locked/35.json'
    if dest.exists():assert read(dest)==result
    else:save(dest,result)
    print('35',sha(dest))
if __name__=='__main__':main()
