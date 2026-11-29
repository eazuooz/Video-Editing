"""Prepare only the nine content revisions requested in the saved review notes."""
from pathlib import Path
import copy, json, hashlib

HERE = Path(__file__).resolve().parent
V11 = HERE.parent
def read(p): return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p): return {'path': str(Path(p)), 'sha256': sha(p)}
def save(p, value): Path(p).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n','utf-8')

SOURCES = {
 'freedom': {'url':'https://blog.ja.playstation.com/2022/01/29/20220129-eldenring/', 'fact':'Miyazaki describes player-selected pace/routes, options for overcoming difficulty, and leaving a blockage to return later.', 'limit':'Does not state that a specific Tree Sentinel placement was measured to force a particular detour.'},
 'communication': {'url':'https://www.gamesradar.com/elden-ring-fromsoftware-hidetaka-miyazaki-interview/', 'fact':'Direct Edge interview: staff built new infrastructure; existing remote communication by email, phone and video calls expanded across the company during the pandemic.', 'limit':'No invented named project-management software or claimed measured production gain. Corridor handoff is our explanatory example.'},
 'employment': {'url':'https://www.pcgamer.com/gaming-industry/fromsoftware-boss-addresses-gaming-industry-layoffs-as-long-as-this-companys-my-responsibility-i-would-not-let-that-happen/', 'fact':'Direct June 2024 Miyazaki interview: opposes layoffs, invokes Iwata on insecurity harming good work; says he would not allow it while responsible, without guaranteeing the future.', 'limit':'Elden Ring did not fail. Not a report that a failed Elden Ring team was dissolved, nor a current perpetual job guarantee.'},
 'experience': {'url':'https://www.gamespot.com/articles/hidetaka-miyazaki-on-bringing-elden-ring-to-a-close-and-the-future-of-from-software/1100-6524337/', 'fact':'Direct interview describes growth of directors, designers and planners through development experience.', 'limit':'Our reusable failure-note example is not footage of an actual FromSoftware internal process.'},
 'depth': {'url':'https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@14.0/manual/writing-shaders-urp-reconstruct-world-position.html', 'fact':'Screen UV, scene depth and inverse view-projection reconstruct a visible world-space point.', 'limit':'Demonstration teaches this general rendering method, not a verified proprietary Elden Ring shader.'},
 'pvp': {'url':'https://en.bandainamcoent.eu/elden-ring/news/elden-ring-patch-notes-107', 'fact':'Historical 1.07 adds separate PvP damage scaling; changes within this feature do not affect single-player or cooperative play; general changes may affect both.', 'limit':'Different human/monster needs explain the design benefit; do not attribute unquoted intent or invent numerical patch values.'},
 'blessing': {'url':'https://en.bandainamcoent.eu/elden-ring/news/elden-ring-calibration-update-1122', 'fact':'Historical 1.12.2 increases attack and damage-negation benefit in the first half, makes later growth more gradual and slightly raises the final level.', 'limit':'Official stated goal is expansion balance. Greater help before maximum level is a consequence, not evidence that all players needed a particular number of fragments.'},
 'ai': {'url':'https://github.com/zoloypzuo/EldenRingAI/blob/master/301000_battle.dec.lua', 'fact':'Community-extracted LostKnight sword/shield behavior artifact checks distance, direction and state, changes action weights and uses random branches.', 'limit':'Not official released source; extraction version not verified. Soldier of Godrick footage shows visible behavior only and is not evidence of this exact knight script. No assertion of learning or script rewriting on each retry.'},
 'coop': {'url':'https://en.bandainamcoent.eu/elden-ring/news/elden-ring-introduction-the-multiplayer-system', 'fact':'Guest places a golden sign, host reveals and interacts with it to summon into their game; password matching helps select friends. Boss completion/death can end a session.', 'limit':'Existing actual clip begins after joining. Sign placement is demonstrated in the authored model, not falsely attributed to the clip.'},
}

DATA = {
 '19': dict(title='엘든 링은 왜 시작부터 강한 적을 보여줄까?', lines=['시작부터 강한 적을','보여주는 이유'], sources=['freedom'],
 ko=[
 '엘든 링에서 처음 만난 트리 가드가 너무 강하다면, 꼭 지금 이겨야 할까요? 옆으로 빠질 길이 있다는 점이 이 만남을 바꿉니다.',
 '시연의 빨간 적 앞에서 정면 길만 남기면 선택은 계속 싸우는 것뿐입니다. 이제 왼쪽과 오른쪽 길을 열어 보죠. 캐릭터가 적을 지나 다른 장소로 갈 수 있습니다. 강한 적이 여정 전체를 막지 않게 된 겁니다.',
 '실제로 이 게임은 막힌 곳을 나중에 다시 찾아올 자유를 줍니다. 다른 길에서 장소와 장비를 발견하고, 준비한 뒤 돌아올 수 있죠. 보스를 만나는 순서와 싸움을 시작할 때를 플레이어가 고르는 겁니다.',
 '이번에는 왼쪽 길의 동굴을 먼저 찾고, 다음에는 오른쪽 건물로 가 보세요. 같은 출발점에서도 다른 탐험이 이어집니다. 강한 적을 피하는 선택까지 다음 발견으로 연결되면, 어려움도 넓은 세계를 돌아볼 계기가 됩니다.'
 ], en=[
 'Must you beat the Tree Sentinel as soon as you meet it? An open route around it changes that encounter.',
 'With only a forward route, the model funnels you back into the enemy. Open the left and right paths: the same character can reach another destination. One tough enemy no longer blocks the entire journey.',
 'Elden Ring lets you leave a difficult encounter and return later. Discover places and equipment elsewhere, then come back prepared. You choose the order of encounters and when to engage.',
 'Visit the cave on the left, then try the building on the right. The same starting point leads to different discoveries. When a detour leads somewhere useful, difficulty can become a reason to explore.'
 ], demo=['Keep the same enemy and animated player. Closed side routes funnel approach; physically open both side paths and walk to a cave/building.', 'Reset the same stage. Follow the left route to a cave reward, return, follow the right route to a landmark. Persist route traces and endpoint highlights.']),
 '22': dict(title='엘든 링은 왜 내 마음대로 모험하는 기분이 들까?',lines=['엘든 링의 자유도가','높게 느껴지는 이유'],sources=['freedom'],
 ko=[
 '같은 엘든 링을 했는데, 친구와 처음 겪은 이야기가 왜 다를까요? 지도 크기만이 아니라 어디부터 갈지 직접 고를 수 있기 때문입니다.',
 '두 캐릭터를 같은 갈림길에 세워 보죠. 노란 캐릭터는 왼쪽 유적을 먼저 찾고, 파란 캐릭터는 오른쪽 탑부터 갑니다. 장소는 같아도 처음 얻는 정보와 다음 목적지가 달라집니다.',
 '개발진은 정해진 경로나 플레이 방식을 강요하기보다 자기 속도로 탐험하는 자유를 강조했습니다. 어려운 적을 만났다면 다른 곳을 둘러보고 돌아올 수 있습니다. 지금 할 일과 나중에 할 일을 스스로 정하는 거죠.',
 '이번에는 두 캐릭터가 반대편 장소까지 방문하게 해 보세요. 결국 같은 곳들을 봐도 발견 순서는 서로 다릅니다. 선택한 길이 내가 겪는 순서를 바꾸니, 지시를 따라간 여행보다 내가 만든 모험처럼 느껴지는 겁니다.'
 ],en=[
 'Why can two friends have different first experiences in the same Elden Ring world? Beyond map size, they choose where to go first.',
 'Start two characters at the same fork. Yellow visits the left ruins; blue goes to the right tower. The locations stay fixed, but their first information and next destinations differ.',
 'The developers emphasized exploring at your own pace rather than enforcing a route or play style. Leave a tough enemy, explore elsewhere and return. You decide what to do now and what to postpone.',
 'Now have each character visit the other destination. Both see the same places in a different order. When your route changes your sequence of discoveries, the adventure feels authored by your choices.'
 ],demo=['Existing two animated players choose opposite landmark order on the same stage; show their visited destinations beside their own trail.', 'Continue each journey to the remaining landmark, visibly compare the two ordered discovery traces; no random reshuffling of the world.']),
 '23': dict(title='엘든 링 개발진은 떨어져서 어떻게 함께 작업했을까?',lines=['떨어져 작업한 개발진','소통을 어떻게 바꿨을까?'],sources=['communication'],
 ko=[
 '벽 하나를 옮겼는데 캐릭터가 끼고, 카메라까지 막힌다면 어떨까요? 큰 게임에서는 한 사람이 고친 내용이 다른 사람의 작업에도 영향을 줍니다.',
 '시연에서 통로를 넓히자 캐릭터의 이동과 적의 접근이 함께 달라집니다. 바뀐 벽만 확인하면 끝이 아니죠. 이동 담당과 카메라 담당도 같은 변경을 알고, 실제로 지나가며 다시 확인해야 합니다.',
 '엘든 링 개발 중에는 멀리 떨어진 사람들이 어떻게 소통했을까요? 개발진은 이미 쓰던 이메일과 전화, 화상 대화를 회사 전체로 확대하고 필요한 기반을 마련했다고 설명했습니다. 연락할 수 있는 방법을 팀 전체에 갖춘 겁니다.',
 '이걸 작업 예시로 바꿔 보죠. 변경 내용을 보내고, 같은 화면을 보며 문제 위치를 짚습니다. 그다음 캐릭터를 다시 이동시켜 카메라까지 확인합니다. 메시지를 보냈다는 사실보다, 서로 같은 변경을 이해하고 결과를 확인하는 것이 핵심입니다.'
 ],en=[
 'What if moving one wall traps the character and blocks the camera? In a large game, one person’s change can affect another person’s work.',
 'Widen the model corridor: both player movement and enemy approach change. Checking the wall alone is insufficient. Movement and camera work must share the change and test the passage again.',
 'How did Elden Ring’s developers communicate while working apart? They described extending existing email, phone and video communication across the company and establishing the needed infrastructure.',
 'Here is an illustrative workflow: send the change, point to the same problem on a shared view, then walk the character through and check the camera. Communication matters when people understand the same change and verify its effect.'
 ],demo=['Retain corridor widening and animated actor/occlusion test. Highlight distinct movement/camera checks on one changed wall.', 'Move a change marker from author to two reviewers; show shared corridor outline matching the stage, then animate a traversal and camera ray after review. This is an explanatory example, not their internal software.']),
 '25': dict(title='엘든 링 제작자에게 배우는 실패해도 팀을 지켜야 하는 이유',lines=['실패했다고 팀을 없애면','함께 사라지는 것'],sources=['employment','experience'],
 ko=[
 '게임에서 실패한 시도를 했다고 팀까지 없애면, 무엇이 사라질까요? 엘든 링 제작자의 생각에는 사람이 쌓은 경험과 다시 시도할 여유가 중요하게 등장합니다.',
 '간단한 제작 예시를 보죠. 캐릭터가 좁은 틈에 걸렸고, 팀이 통로를 넓혀 해결했습니다. 완성된 모양만 남기면 왜 이 폭이 필요한지 알기 어렵습니다. 실패한 이유와 해결 과정을 아는 사람이 다음 작업에 그 경험을 가져갑니다.',
 '미야자키는 이천이십사 년 인터뷰에서 해고에 반대하는 입장을 밝히며, 일자리를 잃을까 두려운 환경에서는 좋은 것을 만들기 어렵다는 생각에 공감했습니다. 개발을 거치며 담당자들이 성장했다는 설명도 했습니다.',
 '같은 좁은 통로를 다시 만들 때, 이전 기록과 경험이 남은 팀은 걸렸던 지점을 바로 시험할 수 있죠. 실패를 반복하자는 뜻이 아닙니다. 실패에서 배운 것을 다음 시도에 쓸 수 있어야 한다는 겁니다. 팀을 지킨다는 말에는 그 배움도 지킨다는 의미가 있습니다.'
 ],en=[
 'If a failed attempt leads to dismantling the team, what disappears with it? The Elden Ring creator’s comments highlight accumulated experience and room to try again.',
 'In this development example, a character gets stuck in a gap and the team widens it. The final shape alone does not explain the needed clearance. People who understand the failure can carry that lesson forward.',
 'In a 2024 interview Miyazaki opposed layoffs and agreed that fear of losing employment makes good creative work harder. He has also described staff growing through development experience.',
 'When another narrow passage is built, retained experience and notes identify what to test. The point is to use a failed attempt to improve the next one. Preserving a team can also preserve what it learned.'
 ],demo=['Same animated tester gets physically blocked at narrow passage; widen the gap, pass through and store a small diagram of failing/successful clearances.', 'Bring the stored comparison to a second matching passage; tester checks the known pinch point, widening reproduces passage. No fabricated employment statistics or failed Elden Ring claim.']),
 '29': dict(title='엘든 링 같은 바닥 자국은 화면이 돌아도 어떻게 붙어 있을까?',lines=['카메라가 돌아도','바닥 자국이 붙어 있는 원리'],sources=['depth'],
 ko=[
 '카메라를 돌려도 눈 위의 붉은 자국은 같은 곳에 남아 있습니다. 화면에 그림을 붙인 것처럼 보이는데, 왜 바닥에서 미끄러지지 않을까요?',
 '스크린 스페이스 데칼의 한 방법을 보죠. 화면의 한 점이 어느 바닥을 보고 있는지 먼저 찾아야 합니다. 그 점에 저장된 깊이 정보를 읽으면, 카메라에서 표면까지의 위치를 되짚을 수 있습니다. 그림을 붙일 실제 공간의 점을 찾는 겁니다.',
 '깊이만으로는 자국의 모양이 나오지 않습니다. 찾아낸 점이 자국을 찍을 상자 안에 있는지도 검사합니다. 안쪽이면 그 위치에 맞는 그림 색을 읽고, 바깥이면 건너뜁니다. 화면 전체가 아닌 원하는 표면에만 무늬가 나타나죠.',
 '시연에서 카메라를 옮겨 보세요. 화면의 점은 달라져도 다시 찾은 바닥 위치에는 같은 무늬가 남습니다. 화면 위치에서 시작해 깊이로 공간을 찾는 것이 핵심입니다. 엘든 링의 자국을 관찰하며 이해한 일반 원리이지, 이 장면의 내부 구현을 확인했다는 뜻은 아닙니다.'
 ],en=[
 'The red marks stay on the same snowy ground as the camera turns. If this looks like a picture on a screen, why does it not slide?',
 'Consider one screen-space decal method. First find the surface seen by a screen pixel. Read its stored depth and reconstruct that point in space using the camera. This identifies a surface location for the mark.',
 'Depth alone does not give the mark its shape. Test whether the reconstructed point lies inside the decal box. Inside, sample the image at the corresponding location; outside, skip it. Only the selected surface receives the pattern.',
 'Move the demonstration camera. Screen coordinates change, yet the reconstructed ground location keeps the same mark. The key is finding space from screen coordinates and depth. This is a general method illustrated alongside Elden Ring, not proof of the clip’s internal shader.'
 ],demo=['Physical camera, small screen pixel, ray and ground point; reveal sampled depth segment, reconstruct point, then outline decal volume and surface intersection.', 'Use camera orbit with actual mathematical ray/plane reconstruction in the teaching model; move decal box as a controlled input, show inside sample colored and outside discarded. Explicitly distinguish CPU ray teaching aid from GPU depth sampling.']),
 '32': dict(title='엘든 링은 왜 사람끼리 싸울 때 공격력을 따로 조절할까?',lines=['사람끼리 싸울 때만','공격력을 따로 조절한 이유'],sources=['pvp'],
 ko=[
 '사람끼리 싸울 때 너무 강한 기술을 약하게 만들면, 보스를 잡던 사람도 갑자기 손해를 볼 수 있습니다. 이 두 문제를 같은 숫자 하나로 해결해야 할까요?',
 '같은 공격이 파란 플레이어와 빨간 몬스터를 때리는 예시입니다. 공통 공격력을 낮추면 두 대상의 피해가 함께 줄어듭니다. 사람끼리의 전투만 고치려 했는데 몬스터와 싸우는 방식도 바뀐 거죠.',
 '엘든 링의 일 점 영 칠 업데이트는 사람끼리의 전투에 별도 피해 조정을 도입했습니다. 이 기능에 속한 조정은 혼자 하거나 협력하는 전투에 영향을 주지 않습니다. 모든 수정이 분리된다는 뜻은 아니고, 공통 변경은 양쪽에 적용될 수 있습니다.',
 '이제 같은 공격에서 파란 플레이어에게 주는 피해만 낮춰 보세요. 빨간 몬스터의 피해 막대는 그대로입니다. 상대가 사람인지 몬스터인지에 따라 필요한 균형이 다르니, 조절 장치도 나눠 서로의 재미를 덜 건드리게 한 겁니다.'
 ],en=[
 'Nerfing a skill that dominates human opponents can also hurt players fighting bosses. Must one number solve both problems?',
 'The same attack hits a blue player and a red monster. Lower the shared damage and both lose less health. A change intended for duels also changes fighting monsters.',
 'Elden Ring update 1.07 introduced separate PvP damage scaling. Changes within this feature do not affect solo or cooperative play. General changes can still apply to both.',
 'Now reduce damage against the blue player alone. The monster’s damage bar stays unchanged. Separate controls let different combat needs be tuned with less interference.'
 ],demo=['Retain same two attackers, player and monster lanes. Show both health losses shrinking after the shared control changes.', 'Repeat identical attacks and timing; change only player damage control, monster bar remains byte-equivalent by model logic. Values are illustrative, not patch measurements.']),
 '34': dict(title='엘든 링 DLC는 왜 초반 가호 효과를 더 키웠을까?',lines=['최대 강화 전에도','탐험이 도움이 되게 만든 이유'],sources=['blessing'],
 ko=[
 '엘든 링 확장팩에서 강해지려면 조각을 모으는데, 처음 몇 개를 찾아도 도움이 적다면 어떨까요? 막힌 플레이어에게 지금 필요한 것은 끝까지 모은 뒤의 보상만은 아닙니다.',
 '같은 조각 수를 모으는 두 예시를 보세요. 왼쪽은 효과가 뒤쪽에 몰리고, 오른쪽은 초반부터 더 커집니다. 아직 적게 모은 캐릭터도 오른쪽에서는 공격과 방어에 더 큰 도움을 받습니다.',
 '실제 업데이트는 그림자 나무의 가호가 초반 절반에서 주는 공격과 방어 효과를 높였습니다. 후반 상승은 더 완만하게 하고 마지막 단계도 조금 높였죠. 확장팩의 균형을 조정한 변경입니다.',
 '이번에는 두 캐릭터가 같은 수의 조각을 가진 상태를 비교해 보세요. 초반 효과가 큰 쪽은 최대 단계까지 기다리지 않아도 도움이 생깁니다. 잠시 탐험해 조각을 찾고 다시 도전하는 선택에, 더 일찍 보상이 돌아오는 겁니다.'
 ],en=[
 'What if the first fragments you find in Elden Ring’s expansion offer little help? A player stuck now needs more than a reward at maximum upgrade level.',
 'Compare two illustrative progressions with the same fragment count. One saves more benefit for later; the other gives more early. The latter helps attack and protection sooner.',
 'Calibration 1.12.2 increased Scadutree Blessing attack and damage-negation benefits in the first half, made later growth more gradual, and slightly increased the final level to adjust expansion balance.',
 'Compare characters with the same early fragment count. Greater early benefits help before the maximum level. Exploring for fragments before another attempt therefore pays back sooner.'
 ],demo=['Retain explicitly illustrative early/late gain curve, two animated actors and matching fragment counts; activate equal collection steps together.', 'Freeze both at same low count, compare attack/protection bars. No exact game patch numbers or controlled-gameplay damage claim.']),
 '35': dict(title='엘든 링의 같은 적은 왜 다시 싸우면 다른 공격을 할까?',lines=['다시 싸우는 같은 적','공격이 달라지는 이유'],sources=['ai'],
 ko=[
 '다시 도전했는데 같은 적이 아까와 다른 공격을 합니다. 죽을 때마다 공격 순서를 새로 만드는 걸까요? 먼저 달라진 거리와 위치를 살펴보세요.',
 '시연의 적은 가까우면 짧게 베고, 멀면 다가와 공격하도록 만들었습니다. 같은 적 앞에서 캐릭터만 뒤로 물리자 선택한 행동이 바뀝니다. 순서를 외워도 내가 선 위치가 달라지면 같은 장면이 되지 않는 거죠.',
 '공개된 적 행동 분석에는 거리와 방향, 현재 상태에 따라 선택지가 달라지고 확률도 쓰이는 사례가 있습니다. 모든 적이 같은 규칙은 아니지만, 정해진 공격을 언제 고를지에 여러 조건이 관여하는 겁니다.',
 '이번에는 같은 거리에서 두 행동을 후보로 두고 선택만 달리해 보죠. 조건이 같아도 확률 선택이 있으면 다음 행동은 달라질 수 있습니다. 무조건 예측할 수 없는 것이 아니라, 공격 순서보다 현재 거리와 준비 동작을 읽는 것이 중요한 이유입니다.'
 ],en=[
 'The same enemy uses a different attack on your next attempt. Does dying rewrite its attack sequence? First look at your changed distance and position.',
 'Our model uses a short strike nearby and an approaching attack farther away. Move only the player back and the chosen behavior changes. A different position does not reproduce the same encounter state.',
 'Publicly extracted enemy behavior examples use distance, direction, current state and random choices. Enemies have different rules, but several conditions can influence which prepared action is selected.',
 'Now keep the distance and offer two valid actions, demonstrating two different selections. Random choice can vary the next action even under matching conditions. Reading current spacing and preparation matters more than memorizing one sequence.'
 ],demo=['Same two animated rigs on persistent ground: near trial short wrist-linked sweep, reset, far trial approach/leap. Distance line and active branch respond to actual positions.', 'Keep distance equal for two illustrative candidate selections, show selector choose each and physically animate different strike movements. Deterministic demonstration of two possible draws, not a random gameplay test.']),
 '36': dict(title='엘든 링에서 친구가 같은 장소에 있는데 왜 안 보일까?',lines=['같은 장소에 있는 친구','왜 내 화면에는 안 보일까?'],sources=['coop'],
 ko=[
 '친구와 엘든 링의 같은 장소에 도착했는데 서로 보이지 않습니다. 그런데 황금빛 동료로는 함께 싸울 수 있죠. 그 사이에 무슨 과정이 필요한 걸까요?',
 '시연에서 두 캐릭터가 같은 모양의 장소에 서 있어도 각자의 세계에 있습니다. 도와줄 쪽이 바닥에 소환 사인을 남기고, 불러들일 쪽이 아이템으로 그 사인을 보이게 합니다. 보이는 사인을 선택해야 친구가 내 세계에 들어옵니다.',
 '그래서 같은 장소에 서는 것만으로 협력이 시작되지는 않습니다. 친구끼리 비밀번호를 맞추면 서로의 사인을 찾는 데 도움이 됩니다. 실제 전투 장면의 황금빛 동료는 이렇게 합류한 뒤 함께 움직이는 상태입니다.',
 '두 세계를 이어 보세요. 사인이 보이고, 선택되고, 캐릭터가 한 공간에 모입니다. 이제 서로 다른 방향에서 적에게 접근할 수 있죠. 만나야 하는 것은 지도 위의 위치만이 아니라, 상대의 세계로 들어오는 소환 과정이었던 겁니다.'
 ],en=[
 'You and a friend reach the same place in Elden Ring but cannot see each other. Yet golden cooperators can fight together. What must happen in between?',
 'The model places each character in a separate copy of the location. The guest leaves a summon sign; the host uses an item to reveal it, then selects it to bring the friend into their world.',
 'Standing at matching coordinates does not start cooperation. A shared password helps friends find each other’s signs. The golden cooperator in the actual combat clip has already joined.',
 'Connect the two worlds: reveal the sign, select it and bring the characters into one space. They can now approach the enemy from different directions. Matching map locations also requires the summoning process that joins their worlds.'
 ],demo=['Show separated duplicate locations with one animated player each; guest sign transfers as a marker, host reveals/selects, guest moves into host stage.', 'Replay process as deliberate verification with separate visibility and selection states, then keep both rigs moving toward opposite enemy sides. No claim actual source shows sign placement.']),
}

def main():
    save(HERE/'source-review.json', {'version':'saved-notes-source-review-v1','reviewedDateKst':'2026-11-29','sources':SOURCES,'scope':'New explanation facts; no article image or audio reused.'})
    save(HERE/'scene-and-script-plan.json',DATA)
    for n,d in DATA.items():
        cfg=read(V11/f'reference-config-{n}.json'); prior=Path(cfg['lock']);lock=copy.deepcopy(read(prior))
        lock.update(version='causal-v11-saved-notes-20261129',narrationKo=d['ko'],narrationEn=d['en'],title=d['title'],
            claimEvidence=[SOURCES[k] for k in d['sources']],demonstration={'nativeProject':'unity/VideoEditing','classification':'independent explanatory model','sceneActions':d['demo'],'finalVoiceTimedCapture':False})
        lock.pop('reuseUnchangedVoice',None)
        lock['inputs'] += [pin(HERE/'user-notes.json'),pin(HERE/'source-review.json'),pin(HERE/'scene-and-script-plan.json'),pin(prior)]
        lock['originalVoicePreserved']=True
        lock['reuseUnchangedVoice']=[]
        root=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11/voice')/n/sha(prior)[:12]
        for i,t in enumerate(d['ko']):
            if t == read(prior)['narrationKo'][i]:
                wav=root/'approved-voice'/f'{n}-{i}.wav'
                lock['reuseUnchangedVoice'].append(dict(lock=str(prior),lockSha256=sha(prior),take=i,wav=str(wav),sha256=sha(wav)))
        save(HERE/f'lock-{n}.json',lock)
    print('Nine source-mapped scene/script plans and voice locks prepared.')

if __name__ == '__main__': main()
