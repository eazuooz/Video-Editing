"""Lock standard player cooperation using observed host/guest combat, not modded summons."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
 source=WORK/'sources/coop-hhdLS_wJNt8-0-105.mp4';provenance=source.with_suffix('.provenance.json');proof=read(provenance)
 assert proof['sha256']==sha(source) and proof['sourceSize']==[1920,1080]
 assert 'Creative Commons Attribution' in proof['license']
 observation=WORK/'sources/36-standard-coop-final-context.json'
 ko=[
 '같은 보스를 다른 플레이어와 함께 상대하면 무엇이 달라질까요? 실제 전투에서는 두 사람이 서로 다른 방향에서 보스에게 접근합니다.',
 '먼저 함께 싸울 상대를 연결해야 합니다. 손님이 소환 사인을 남기고, 호스트가 도구로 그 사인을 확인한 뒤 선택합니다. 시연에서도 이 순서를 거친 다음 두 캐릭터를 같은 공간에 모읍니다.',
 '실제 협력 전투에서는 한 사람이 공격하는 동안 다른 사람은 거리를 바꾸거나 다음 공격을 준비할 수 있습니다. 누가 보스 가까이에 있고 누가 떨어져 있는지 함께 보세요.',
 '시연에서 호스트가 정면으로 접근하면 손님은 옆으로 움직입니다. 두 사람이 같은 장소에 있는 것에서 끝나지 않고, 서로의 위치를 보며 행동을 맞추는 겁니다. 협력은 혼자 하던 선택에 동료의 움직임이라는 변수를 더합니다.'
 ]
 en=[
 'What changes when another player joins you against the same boss? In this actual fight, the two players approach from different directions.',
 'First connect the players. A guest leaves a summon sign. The host uses the required item to see that sign and selects it. Our model follows this sequence before bringing both characters into one space.',
 'In actual cooperation, while one player attacks, the other can change distance or prepare another action. Watch who is near the boss and who is farther away.',
 'In the demonstration, the host approaches from the front while the guest moves to the side. Sharing a space is only the beginning: the players coordinate with each other’s positions. Cooperation adds a teammate’s movement to the choices made alone.'
 ]
 reference=Path('D:/Github/VideoEditing/projects/shorts-mario-one-action/production/local/tts-execution.json')
 item=dict(id='36',version='causal-v11',scriptLockedForVoice=True,narrationKo=ko,narrationEn=en,
  claimEvidence=[dict(url='https://en.bandainamcoent.eu/elden-ring/news/elden-ring-introduction-the-multiplayer-system',reviewed='2026-11-28',scope='Official guide: guest places sign with Tarnished Furled Finger; host reveals signs with Furlcalling Finger Remedy and selects a sign. The footage shows the resulting standard player fight, not the joining steps. Tactical observations are explanatory interpretation, not a claim about internal enemy targeting.')],
  footageEvidence=dict(retainedRights=[dict(path=str(source),url=proof['url'],recorder=proof['creator'],rights=proof['license'],sha256=sha(source),size=proof['sourceSize'],start=48,end=80)],
   sampleReview='Golden cooperator viewpoint with Host of Fingers Rusu MorningStar name and host HUD. Two player characters approach Beastman of Farum Azula, change distance, defend and attack. No cooperative Torrent, multiplied hosts, or modified spirit-ash claims. Selected actual footage begins after joining and is not presented as sign-placement footage.',
   contactSheet=str(observation.with_suffix('.jpg')),continuousPlaybackReviewed=False,audioUse='video only',timedFinalSelection='Within local48–80s, chronological fragments without replay or speed changes.'),
  demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod='CausalCooperation',classification='independent explanatory model, not the official multiplayer networking implementation',
   before='A sign is placed; host has not yet selected it.',action='Host reveals and selects the sign; guest appears. Then host and guest move to different approach positions.',after='Both players are positioned around the same opponent; each visibly performs an action.',finalVoiceTimedCapture=False),
  rejectedSources=[dict(id='iN2DSxMCOfc',reason='Modded spirit-ash army; not player cooperation.'),dict(id='J2HSY8cQLMg',reason='Modified session with multiple hosts and cooperative Torrent.'),dict(id='KwUY1LrcnNE',reason='2021 publisher preview excerpt; not adopted as independent retail gameplay.')],
  inputs=[dict(path=str(f),sha256=sha(f)) for f in [source,provenance,observation,reference,HERE/'reference-adoption-20261128.json']],humanReview='pending',finalRenderComplete=False)
 dest=HERE/'locked/36.json';assert not dest.exists();save(dest,item);print('36',sha(dest))
if __name__=='__main__':main()
