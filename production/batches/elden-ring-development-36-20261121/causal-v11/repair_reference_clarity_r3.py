"""Resolve four independently repeated wording ambiguities with clearer sentences."""
from copy import deepcopy
from prepare_reference_edit import HERE,WORK,read,save,sha

EDITS={
 '04':('04','04-r2',2,
  '이 풍경에는 먼 윤곽과 중간 규모의 건물, 가까운 입구처럼 서로 다른 거리에서 읽히는 단서가 있습니다. 가까워질수록 새 정보가 보이니, 그냥 지나갈지 안으로 들어갈지 판단할 수 있죠.',
  'This landscape contains clues at different distances: distant silhouettes, nearby buildings and close entrances. New information appears as we approach, helping us decide whether to pass by or enter.'),
 '12':('12-r4','12-r5',1,
  '높은 곳에서 건너편 탑을 봅시다. 저곳에 가고 싶다면 두 탑을 잇는 길을 더해 볼 수 있죠. 제작진도 성을 직접 여러 번 탐험하면서, 두 탑을 연결하는 통로를 검토했습니다.',
  'From a high viewpoint, look at the tower across the gap. Wanting to reach it can suggest a connecting route. The developers also repeatedly explored the castle themselves and considered a passage connecting two towers.'),
 '21':('21','21-r2',2,
  '엘든 링은 장비와 전투 방식, 보조 수단을 고를 여지를 둡니다. 같은 멀기트라도 검으로 가까이 공격하거나, 마법과 소환을 활용하는 등 다른 준비와 접근을 시도할 수 있습니다.',
  'Elden Ring leaves room to choose equipment, fighting styles and assistance. Against the same Margit, players can approach with close sword attacks or prepare magic and summons.'),
 '22':('22','22-r2',0,
  '친구와 같은 게임을 했는데 왜 모험 이야기는 다를까요? 같은 장소를 보더라도 발견하는 순서는 달라질 수 있습니다.',
  'Why do friends tell different adventure stories after playing the same game? Even the same places can be discovered in a different order.')}

def main():
 for n,(old,new,index,ko,en) in EDITS.items():
  source=HERE/'locked'/f'{old}.json';prior=read(source);item=deepcopy(prior)
  item['narrationKo'][index]=ko;item['narrationEn'][index]=en
  item.update(priorLockSha256=sha(source),revisionReason='Repeated independent recognition retained substantive ambiguity. Rephrase only that take for clear meaning; unchanged speaker/reference and other takes. No phoneme/listening acceptance inferred from ASR.',reuseUnchangedVoice=[])
  for i in range(len(item['narrationKo'])):
   if i==index:continue
   wav=WORK/'voice'/n/sha(source)[:12]/'approved-voice'/f'{n}-{i}.wav'
   item['reuseUnchangedVoice'].append(dict(take=i,lock=str(source),lockSha256=sha(source),wav=str(wav),sha256=sha(wav)))
  dest=HERE/'locked'/f'{new}.json'
  if dest.exists():assert read(dest)==item
  else:save(dest,item)
  print(n,new,'new take',index)
if __name__=='__main__':main()
