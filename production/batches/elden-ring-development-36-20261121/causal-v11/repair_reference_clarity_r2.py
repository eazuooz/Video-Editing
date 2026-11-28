"""Change only unresolved sentences; reuse all unaffected approved raw takes."""
from copy import deepcopy
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha

EDITS={
'02':('02','02-r2',{2:(
'이렇게 선을 따라 여러 지점을 확인하는 방식이 레이 마칭입니다. 멀리 있는 풍경까지 촘촘하게 확인하면, 거리가 늘어난 만큼 계산할 지점도 많아집니다.',
'Checking several points along a line is ray marching. Sampling densely all the way to distant scenery increases the number of points as distance grows.')}),
'11':('11','11-r2',{3:(
'이제 플레이어를 다른 쪽으로 옮겨 봅시다. 이동한 위치로 목표가 바뀌면, 적이 따라갈 경로도 다시 달라집니다. 미리 준비한 정보는 우리의 미래 행동이 아니라 걸을 수 있는 공간입니다. 그 정보로 현재 목표에 접근할 길을 찾는 거죠.',
'Move the player to the other side. After the target position changes, the route changes too. The prepared information describes walkable space, not our future input. It helps find a path to the current target.')}),
'12':('12-r3','12-r4',{1:(
'탑에 올라 옆 탑을 봅시다. 저곳에 가고 싶다면 두 탑을 잇는 길을 더해 볼 수 있죠. 제작진도 성을 직접 여러 번 탐험하면서, 두 탑을 연결하는 통로를 검토했습니다.',
'Climb a tower and look at the next one. Wanting to reach it can suggest a connecting route. The developers also repeatedly explored the castle themselves and considered a passage connecting two towers.')}),
'20':('20','20-r2',{1:(
'시연에서 출발점과 목표를 그대로 두고, 걷다가 말을 타 봅시다. 넓은 들판에서는 기승으로 더 빨리 이동할 수 있습니다. 하지만 속도가 빨라진다고 모든 길이 열리지는 않죠.',
'Keep the same start and destination, then compare walking with riding. Riding crosses an open field faster, but greater speed does not open every route.')}),
'23':('23','23-r2',{0:(
'통로를 넓히는 수정은 배경팀 작업만으로 끝날까요? 게임에서는 통로의 모양이 이동과 전투, 카메라와 조명에도 연결돼 있습니다.',
'Is widening a passage only an environment-team task? Its shape also connects to movement, combat, cameras and lighting.')}),
'26':('26','26-r2',{2:(
'실제 전투에서도 공격 준비부터 끝난 뒤 자세까지 이어서 보세요. 무기를 들어 올리고 몸을 돌린 다음, 휘두른 무게를 받아 내며 다시 균형을 잡습니다. 이 과정 전체가 무기의 사용법과 무거운 느낌을 전합니다.',
'Watch the actual attack from preparation through recovery. The body raises the weapon, turns, then receives its momentum and regains balance. This complete process communicates its use and a sense of weight.')}),
'31':('31','31-r2',{
1:('숲에는 그릴 물체와 가림이 많습니다. 하늘에는 상대적으로 적을 수 있죠. 보는 곳이 다르면, 카드와 장면 중 무엇이 성능 차이를 만들었는지 나누기 어렵습니다. 먼저 비교 조건을 맞춰야 합니다.',
'A forest contains many objects and occlusions, while the sky can contain fewer. With different views, it is difficult to separate the card from the scene as a cause of performance differences. Match the comparison conditions first.'),
2:('실제 초기 성능 실험에서는 엘레라는 교회를 출발해 작은 숲으로 가는 경로를 반복했습니다. 맑은 아침으로 날씨와 시간도 맞추고, 해상도와 그래픽 설정을 함께 밝혔죠.',
'An early performance test repeatedly traveled from the Church of Elleh to a small forest. It used a clear morning to align weather and time, and reported the resolution and graphics settings.')}),
'34':('34','34-r2',{
0:('확장팩의 초반 강화 효과가 더 커졌습니다. 마지막에 얼마나 강해지는지뿐 아니라, 초반 상승폭도 왜 중요할까요?',
'The expansion increased the effect of its early upgrades. Why does early progression matter as well as the final strength?'),
1:('시연의 두 그래프에서 같은 초반 단계를 비교해 봅시다. 앞쪽 단계가 더 많이 오르면, 비슷한 양을 탐험한 플레이어도 전투 준비에 더 큰 도움을 받습니다.',
'Compare the same early step in the two illustrative graphs. A larger early increase provides more help preparing for combat after a similar amount of exploration.')})}

def main():
 for n,(old,new,edits) in EDITS.items():
    path=HERE/'locked'/f'{old}.json';prior=read(path);item=deepcopy(prior);root=WORK/'voice'/n/sha(path)[:12]
    for i,(ko,en) in edits.items():item['narrationKo'][i]=ko;item['narrationEn'][i]=en
    item.update(priorLockSha256=sha(path),revisionReason='Independent complete contexts retained substantive ambiguities. Clarify wording while preserving source claims, explanation order and approved speaker; do not pronounce ambiguous audio approved.',reuseUnchangedVoice=[])
    for i in range(len(item['narrationKo'])):
        if i in edits:continue
        wav=root/'approved-voice'/f'{n}-{i}.wav'
        item['reuseUnchangedVoice'].append(dict(take=i,lock=str(path),lockSha256=sha(path),wav=str(wav),sha256=sha(wav)))
    target=HERE/'locked'/f'{new}.json';assert not target.exists();save(target,item);print(n,new,'new',list(edits))
if __name__=='__main__':main()
