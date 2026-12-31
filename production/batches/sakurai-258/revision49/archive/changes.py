"""Spoken replacements and the Korean/English cut list, keyed to the older review copies."""
import json
from pathlib import Path

BASE=Path("D:/YamyamProduction/sakurai-revision49")
# Start, end, narration and translation. Timing will be adjusted to each actual take.
LINES={
'C03':[
(268.92,272.64,'가방까지 몇 골드 남았는지, 필요할 때 바로 찾을 수 있나요?','Can you quickly find how much more gold you need for the backpack?'),
(272.73,276.12,'삼백 골드라고 보이면, 뭘 팔지 고민하게 되죠.','Seeing “300 gold to go” gets you thinking about what to sell.')],
'C05':[
(131.44,134.89,'전투 거리를 좁히거나 배경과 다른 색을 주면,','Move the fight closer or use a color that stands out.'),
(134.91,137.72,'적의 다음 동작을 읽기 쉬워집니다.','Now it’s easier to read the enemy’s next move.'),
(137.92,140.66,'가까운 쪽의 팔을 한번 보세요.','Look at the arm of the nearer figure.')],
'C08':[
(432.11,435.87,'가는 길에 뭘 골랐고, 배달로 뭐가 바뀌었나요?','Which route did you choose? What changed after the delivery?'),
(435.94,439.97,'다리를 건너 돌아오면서 새로 발견한 건요?','What did you discover on your way back across the bridge?')],
'C10':[
(316.59,320.21,'첫 실패 뒤에 다음 행동을 바꿀 단서가 보이나요?','After your first failure, can you tell what to try next?'),
(320.29,323.15,'같은 추위에 체력이 줄어도,','Imagine losing health in the same freezing weather.'),
(323.21,326.26,'온도계가 보이면 따뜻한 옷을 찾게 되죠.','With the thermometer in sight, you know to look for warmer clothes.')],
'C11':[
(503.74,507.22,'방패로 막은 직후, 방어 성공이 보이나요?','Can you see the success message as soon as you block?'),
(507.34,510.07,'다음 공격까지 가리진 않나요?','Does it block your view of the next attack?')],
'C19':[
(520.64,523.71,'벽에서 바닥으로 함정을 옮겨 볼게요.','Let’s move a trap from the wall to the floor.'),
(523.82,527.31,'직접 지켜야 할 길은 어디로 바뀔까요?','Which route do you now have to defend yourself?'),
(527.39,529.43,'먼저 배치를 봅시다.','First, watch the placement.'),
(545.59,549.73,'바닥 쪽을 함정에 맡기면 다른 길로 눈을 돌릴 수 있죠.','With the floor trap covering this path, you can watch another route.')],
'G05':[(2.06,5.75,'하이파이 러시의 주인공 차이가 기타를 높이 듭니다.','Chai, the hero of Hi-Fi RUSH, raises his guitar high.')],
'G15':[
(143.54,146.96,'병목을 감싸는 손가락을 따라가 보세요.','Follow the fingers as they curl around the bottle.'),
(147.04,151.06,'가까운 손은 병의 굵기에 맞춰 조금씩 구부리고,','Up close, bend the fingers to fit the width of the neck.'),
(151.21,156.65,'멀리 있는 손은 미리 준비한 모양 중에서 쥔 손으로 바꿔 보죠.','For a distant hand, switch to a prepared grip pose.'),
(156.77,162.41,'손이 작아지면 어느 마디가 움직였는지보다 뭘 쥐었는지가 먼저 보입니다.','When the hand looks small, what it holds is easier to see than how each joint moves.')]}
RANGES={'C03':(68,69),'C05':(38,40),'C08':(112,113),'C10':(79,80),'C11':(127,128),'C19':(273,275),'G05':(1,1),'G15':(31,34)}
EN={'C02':{31:"Toss your cap at a Cascade Kingdom dinosaur.",32:"You become the dinosaur and smash through obstacles. You have to play it to feel it."},
    'C11':{104:'Recall the failed run.',105:'What small success can you honestly praise?'},
    'C19':{167:'Compare pre-battle and combat choices.'},
    'G02':{47:"It makes attack cues stand out",48:"even on a small screen."},
    'G05':{19:"With that in mind,"}}
if __name__=='__main__':
    (BASE/'voice-lines.json').write_text(json.dumps([dict(id=f'{c}-{i}',text=t)for c,lines in LINES.items() for i,(_,_,t,_) in enumerate(lines)],ensure_ascii=False),encoding='utf8')
