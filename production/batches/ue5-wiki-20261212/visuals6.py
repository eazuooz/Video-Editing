"""UE5 6.2–6.4. Areas use original capture pixels. Hold cues follow spoken steps.
Public entry points: steps(key,n,scene), render(key,n,scene,u,src,base).
Video overlays use decoded source indices, independent of timeline retiming.
"""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

BG='#0D1318'; CARD='#172029'; PAPER='#F4F7F5'; DIM='#ADC0CC'
GOLD='#FFD65D'; MINT='#69E6C0'; BLUE='#80CBFE'; INK='#101926'
EDGE='#344953'; SOFT='#202F3A'; ORANGE='#FF995B'

# First cue starts with the scene. Each next cue has a narration fraction,
# a short action, the meaning and the source rectangle (x, y, w, h).
BALL={
2: ('MyMap4', (0,'MyMap4','지난 시간에 만든 레벨',0,0,0,0),(.38,'공 밑의 타일 하나','그림자가 놓인 칸을 기억하세요',0,0,0,0),(.58,'공  →  카메라','무엇이 움직였는지 이 타일로 구분',0,0,0,0)),
3: ('프레임마다 반복', (0,'Event Tick','레벨에서 매 프레임 호출',40,44,125,28),(.59,'흰 실행 핀','다음 동작을 시작',129,74,31,28)),
4: ('이동 노드 찾기', (0,'빈 곳 우클릭  →  local offset 검색','안 보이면 Context Sensitive 끄기',0,0,0,0),(.22,'Add Actor Local Offset','검색 결과에서 선택',430,28,312,72),(.51,'Local','공 자체의 축을 기준으로 이동',534,46,36,23)),
5: ('이동에 필요한 두 값', (0,'Target','옮길 액터',46,119,110,31),(.42,'Delta Location','이번에 더할 X, Y, Z',47,159,181,43)),
6: ('이번 실습은 둘 다 끄기', (0,'Sweep','경로에 막히는 곳이 있나?',47,209,97,30),(.34,'Teleport','기존 물리 속도를 유지할까?',47,243,104,30),(.78,'두 칸 모두 해제','구를 움직이는 기본 설정',112,209,35,63)),
7: ('레벨에 있는 공 하나', (0,'Outliner  →  Sphere','레벨 에디터에서 그래프 빈 곳으로 드래그',0,0,0,0),(.29,'Sphere','레벨에 있는 구를 가리키는 참조',39,242,177,46),(.63,'참조','여러 번 꺼내도 구는 하나',177,251,28,27)),
8: ('실행 순서와 대상', (0,'흰색  ·  실행','Tick에서 이동 노드로',130,74,355,42),(.35,'파란색  ·  대상','Sphere에서 Target으로',449,119,95,30),(.68,'Sphere','이 구가 프레임마다 이동',37,241,179,47)),
9: ('한 번 실행할 때', (0,'X = 1    Y = 0    Z = 0','앞으로 1 cm 이동',462,153,175,48),(.421,'Compile  →  Play','매 틱 같은 거리만큼 이동',0,0,0,0)),
10: ('그림자가 기준', (0,'처음 고른 타일','그림자가 타일에서 멀어집니다',0,0,0,0),(.28,'작아 보이는 공','카메라와 거리가 벌어진 결과',0,0,0,0),(.64,'틱이 두 배로 자주 오면?','한 틱에 1 cm씩 더할 때',0,0,0,0)),
11: ('한 틱의 이동 거리', (0,'같은 거리를 더하면','틱 수가 두 배면 거리도 두 배',41,41,127,32),(.34,'초당 속도 × 경과 시간','예시 속도는 100 cm/s',353,122,83,31),(.66,'Delta Seconds','지난 틱부터 흐른 시간(초)',39,101,130,35)),
12: ('세 축을 하나로', (0,'Delta Location','왼쪽 노란 핀에서 선 빼기',745,151,119,33),(.42,'Make Vector','X, Y, Z로 이동 벡터 만들기',370,289,206,136),(.65,'X','앞으로 갈 거리를 받을 핀',375,320,78,28)),
13: ('이동 거리 계산 준비', (0,'Delta Seconds','초록색 출력 핀에서 시작',45,101,120,34),(.36,'*  →  Multiply','선을 놓은 자리의 검색 창에 * 입력',102,279,156,69),(.72,'첫 번째 입력','경과 시간 연결 확인',99,280,51,31)),
14: ('속도의 단위', (0,'두 번째 입력 = 10','1초에 10 cm 이동',106,311,83,34),(.56,'한 틱의 거리','10에 경과 시간을 곱한 값',225,296,34,35)),
15: ('곱한 값을 X로', (0,'Multiply  →  X','이번 틱의 이동 거리',393,231,152,39),(.33,'시간이 짧으면','한 번에 가는 거리도 짧게',256,211,178,75),(.72,'실행과 대상은 유지','Tick과 Sphere의 연결 확인',781,84,117,66)),
16: ('같은 시간 뒤에', (0,'속도 10','출발 위치는 처음 고른 타일',0,0,0,0),(.235,'속도 100','곱셈의 두 번째 칸에 입력',350,119,92,40),(.43,'같은 시간 뒤','왼쪽은 10  ·  오른쪽은 100',0,0,0,0)),
17: ('새 컨트롤러 만들기', (0,'Content Drawer  →  Add  →  Blueprint Class','레벨 에디터 왼쪽 아래에서 시작',5,690,125,28),(.3,'Pick Parent Class  →  Player Controller','새 클래스의 부모',1100,27,169,27),(.55,'MyController1','만든 클래스의 이름',64,25,137,32),(.76,'Class Defaults','포인터의 기본 설정 열기',663,57,133,40)),
18: ('플레이 중 포인터', (0,'Show Mouse Cursor','체크해서 포인터 표시',15,67,338,25),(.48,'Default Mouse Cursor','목록에서 Hand 선택',16,93,447,26),(.78,'Compile  →  Save','두 설정을 함께 저장',316,65,149,58)),
19: ('월드 세팅  ·  MyGameMode1', (0,'World Settings  →  Game Mode','GameMode Override는 MyGameMode1',312,72,172,61),(.2,'Player Controller Class','Selected GameMode 아래에서 찾기',34,200,128,26),(.36,'MyController1','목록에서 선택',326,200,130,26),(.57,'손 모양이 안 보이면','이 칸의 클래스부터 확인',326,200,130,26)),
20: ('자동 이동 멈추기', (0,'선택한 노드만 삭제','Tick, 곱셈, 벡터, 이동',43,40,130,101),(.54,'Sphere 참조는 유지','회전에 쓸 공입니다',325,137,183,51),(.76,'시작 처리도 유지','BeginPlay 쪽은 그대로',325,137,183,51)),
21: ('Left Mouse Button', (0,'Pressed','누른 순간 한 번',124,73,85,31),(.51,'Released','놓은 순간 한 번',124,105,85,31)),
22: ('Add Actor Local Rotation', (0,'Pressed','누른 순간 회전 실행',128,73,117,33),(.26,'Target  ←  Sphere','공을 회전 대상으로 지정',456,116,104,34),(.49,'로컬 X = 10°','Y와 Z는 0으로 둡니다',490,176,54,18),(.73,'꾹 눌러도 한 번','Pressed는 누른 순간에만 실행',0,0,0,0)),
23: ('연결을 바꿀 준비', (0,'Pressed 우클릭  →  Break All Pin Links','두 흰 핀 사이의 선만 끊기',242,76,188,24),(.62,'Target 연결 유지','공으로 이어지는 파란 선',456,126,96,22)),
24: ('Boolean 변수  ·  flag', (0,'My Blueprint  →  VARIABLES +','새 변수의 이름은 flag',8,331,184,25),(.2,'Variable Type  →  Boolean','Details 패널에서 확인',962,100,155,28),(.368,'flag를 그래프로 드래그','Get flag와 Set flag 선택',0,0,0,0),(.644,'Set flag','상태를 기록  ·  노드에는 Flag로 표시',339,43,157,87),(.8,'Get flag','저장된 상태를 읽기',38,71,139,45)),
25: ('초기값은 거짓', (0,'누르면 참','Pressed에서 위쪽 Set 실행',390,44,154,87),(.6,'놓으면 거짓','Released에서 아래쪽 실행',389,183,156,90)),
26: ('Branch  ·  조건 검사', (0,'Tick  →  Branch','흰 선으로 매 틱 실행',128,412,305,27),(.4,'Get flag','현재 버튼 상태 읽기',94,514,139,43),(.59,'Condition','빨간 핀으로 참과 거짓 판단',387,443,113,34)),
27: ('버튼을 누르는 동안', (0,'True  →  회전','거짓이 되면 현재 각도 유지',502,381,320,45),(.4,'X = 10° / 틱','초당 틱 수에 따라 달라집니다',809,461,172,51),(.63,'일정한 회전 속도','초당 각도 × Delta Seconds',789,461,192,51)),
28: ('방향키 네 개', (0,'Right  ·  Left','카메라를 좌우로 이동',37,42,404,39),(.38,'Up  ·  Down','카메라를 앞뒤로 이동',36,245,407,34),(.63,'Pressed','누를 때마다 한 걸음',48,72,81,31)),
29: ('Right  ·  오른쪽 한 걸음', (0,'Pressed','이동 노드로 흰 선 연결',56,78,334,26),(.4,'Outliner에서 CameraActor','그래프로 끌어와 Target에 연결',36,252,186,47),(.79,'Y = 10','오른쪽으로 10 cm 이동',486,177,47,16)),
30: ('카메라의 로컬 축', (0,'좌우  ·  Y','왼쪽 -10  /  오른쪽 +10',1064,144,243,62),(.3,'앞뒤  ·  X','앞 +10  /  뒤 -10',366,465,243,61),(.71,'Target  ←  CameraActor','네 곳 모두 같은 카메라',757,533,203,60)),
31: ('카메라가 오른쪽으로', (0,'뷰포트 클릭','플레이 화면이 키 입력을 받게 하기',0,0,0,0),(.311,'오른쪽 키 세 번','공과 타일이 함께 왼쪽으로',0,0,0,0),(.601,'왼쪽 키 세 번','처음 자리로 돌아옵니다',0,0,0,0)),
32: ('카메라가 앞으로', (0,'위쪽 키  ·  카메라 전진','한 번에 10 cm씩 앞으로',0,0,0,0),(.31,'함께 커지는 바닥 칸','공만 다가온 것이 아닙니다',0,0,0,0),(.52,'공 밑의 타일은 그대로','공은 바닥 위에서 움직이지 않았습니다',0,0,0,0)),
34: ('한 번과 반복의 차이', (0,'Pressed','누른 순간에 한 걸음',42,70,94,35),(.29,'flag  +  Tick','누르는 동안 매 틱 확인',350,38,355,245),(.58,'다음 실습  ·  위젯','화면 한쪽에 고정된 글자',63,223,188,52)),
}


WIDGET={
2: ('HUD  ·  게임 위의 정보', (0,'게임 속 물체','카메라에 따라 위치가 변함',783,399,169,166),(.28,'화면 위의 글자','점수나 체력을 보이는 자리',34,24,290,84)),
3: ('UMG  ·  UI 제작 도구', (0,'UMG','위젯 블루프린트를 만들면 열리는 에디터',210,120,726,566),(.42,'Content Drawer → Add','화면 왼쪽 아래 버튼을 열어 Add 클릭',4,687,126,32),(.62,'User Interface → Widget Blueprint','Add 메뉴에서 차례로 선택',4,687,126,32)),
4: ('User Widget  ·  MyWidget1', (0,'User Widget','선택 창에서 고르면 Parent class에 표시',1100,22,176,40),(.13,'MyWidget1','에셋 이름을 정하고 더블 클릭으로 열기',60,24,216,34),(.38,'Designer','글자를 어디에 놓을까?',1034,58,132,42),(.667,'Graph','무슨 글자를 보여 줄까?',1178,58,96,42)),
5: ('Canvas Panel', (0,'Palette → PANEL → Canvas Panel','아래로 내리거나 Search Palette에 입력',6,128,186,26),(.16,'가운데 작업 영역','Canvas Panel을 끌어 놓을 자리',270,232,640,338),(.4,'Hierarchy','[Canvas Panel] 이름이 생겼는지 확인',8,452,200,36)),
6: ('부모와 자식의 관계', (0,'Palette → COMMON → Text','COMMON 목록을 아래로 내리면 Text',6,203,180,22),(.19,'캔버스 왼쪽 위','Text를 놓으면 Text Block이 생김',278,240,92,46),(.365,'Hierarchy → [Canvas Panel]','삼각형을 펼치면 한 칸 안쪽에 Text Block',14,466,186,22)),
7: ('Details  ·  디테일', (0,'Text Block 선택','캔버스나 Hierarchy에서 글자 클릭',278,240,92,46),(.2,'Details → Content','오른쪽 Details 패널에서 펼치기',5,44,146,27),(.35,'Text','텍스트 블록 입력',310,68,262,32),(.64,'캔버스의 글자','입력한 문구로 바뀌는지 확인',278,240,92,46)),
8: ('Appearance  →  Font', (0,'Appearance → Font','Details에서 Font 항목 펼치기',5,72,150,26),(.24,'Font Family  ·  Roboto','Typeface  ·  Bold',314,96,150,56),(.52,'Size  ·  48','글자 크기',314,151,141,27),(.7,'Color and Opacity','글자색은 흰색  ·  Appearance 항목',5,44,150,26)),
9: ('너비 확인용 문구', (0,'Hello Widget!','Text 칸에 넣어 너비 확인',276,232,152,56),(.27,'오른쪽으로 늘리기','선택하면 생기는 오른쪽 핸들 드래그',402,232,52,56),(.52,'Text  →  텍스트 블록','처음 문구로 되돌리기',310,68,262,32),(.68,'Compile  →  Save','툴바 왼쪽에서 차례로 클릭',10,58,196,44)),
10: ('레벨 블루프린트', (0,'시작 시 처리','레벨 블루프린트  ·  더블 클릭으로 열기',47,48,341,45),(.58,'Event BeginPlay 유지','Print String까지 흰 선이 이어진 상태',68,104,170,72),(.73,'Break All Pin Links','실행 핀 우클릭  ·  흰 선만 끊긴 상태',212,146,236,28)),
11: ('Create Widget', (0,'게임을 시작할 때','BeginPlay 뒤에 위젯 하나 생성',34,38,168,76),(.3,'우클릭 → Create Widget','검색창에 create widget 입력',320,38,314,160),(.53,'Construct NONE','제목에 NONE 표시',333,42,150,40),(.73,'Class  ·  Select Class','아직 설계도를 고르기 전',333,106,168,46)),
12: ('설계와 결과 구분하기', (0,'Class','만들 위젯의 종류를 고르는 입력',38,103,158,50),(.29,'Return Value','이번에 만들어진 위젯이 나오는 출력',225,98,112,44)),
13: ('생성할 위젯 지정', (0,'Class  →  MyWidget1','목록에서 위젯 선택',333,104,150,52),(.28,'Create My Widget 1 Widget','선택한 이름이 제목에 표시',329,42,212,34),(.45,'Owning Player','이 1인 실습에서는 비워 두기',334,157,151,31)),
14: ('Add to Viewport', (0,'Return Value','생성 결과 핀에서 선 빼기',506,100,113,41),(.25,'Add to Viewport','선을 놓고 검색창에 add to 입력',798,38,196,76),(.62,'Target','같은 위젯의 파란 선 연결',804,112,89,42)),
15: ('흰 선을 따라 실행', (0,'BeginPlay  →  Create Widget','위쪽 흰 실행 선 연결',204,74,122,28),(.185,'Create Widget  →  Add to Viewport','생성 다음에 화면 추가',636,80,190,34),(.375,'Compile  →  Save','MyWidget1과 레벨 블루프린트 각각',0,0,0,0),(.7,'Play','왼쪽 위에 텍스트 블록이 보이면 성공',0,0,0,0)),
16: ('Text  →  바인딩 생성', (0,'Details → Content → Text','지금은 입력한 문구가 그대로 표시',310,68,262,32),(.42,'Text 오른쪽 Bind → Create Binding','Designer의 Details에서 선택',8,68,742,32),(.676,'GetText_0','바인딩을 만들면 열리는 함수 그래프',34,38,138,75),(.855,'Return Value','이 값이 Text 자리에 표시',557,101,172,44)),
17: ('위젯 내부 변수', (0,'My Blueprint → VARIABLES +','새 변수 이름은 message',0,0,0,0),(.2,'Details → Variable Type → String','형식을 문자열로 변경',0,0,0,0),(.44,'message를 그래프로 드래그','메뉴에서 Get message 선택',34,208,145,50),(.66,'Get Message','분홍 출력 핀에서 저장된 문장 읽기',141,218,28,28)),
18: ('표시용 Text로 변환', (0,'String','Message에서 문자열 읽기',44,216,140,52),(.27,'To Text (String)','자동 변환 또는 직접 검색',297,200,225,71),(.52,'Return Value','표시할 Text를 함수에서 반환',571,108,130,35)),
19: ('레벨 블루프린트', (0,'MyWidget1  ·  Compile → Save','저장한 뒤 MyMap4 레벨 블루프린트로',0,0,0,0),(.145,'우클릭 → Context Sensitive 해제','message 검색 후 MyWidget1 항목 선택',0,0,0,0),(.36,'Get Message','저장된 문장을 읽는 노드',37,42,228,51),(.8,'Set Message','새 문장을 써 넣는 노드  ·  이번에 사용',397,42,185,126)),
20: ('실행선만 연결한 상태', (0,'Add to Viewport  →  SET','흰 실행 선으로 순서 연결',945,55,277,70),(.39,'Target  ·  self','어느 위젯에 쓸지 아직 정하지 않음',1195,124,118,44),(.667,'Return Value','여기서 나온 위젯을 Target에 연결할 차례',510,98,116,44)),
21: ('한 위젯을 함께 사용', (0,'Return Value','위젯을 만든 노드의 파란 출력 핀',510,98,116,44),(.22,'Return Value → SET의 Target','파란 선 하나 더 연결',1190,121,118,44),(.38,'파란 선 두 갈래','띄운 위젯과 문장을 쓸 위젯이 같음',614,106,222,40),(.63,'Message','Hello Widget! 입력',107,76,172,40)),
22: ('실행 결과', (0,'Compile  →  Save  →  Play','플레이하면 왼쪽 위에 글자 표시',50,40,450,120),(.28,'Hello Widget!','디자이너에 적은 텍스트 블록 대신 표시',50,40,450,120),(.6,'Set Message  →  GetText_0','레벨이 쓴 문장을 바인딩 함수가 읽음',50,40,450,120)),
24: ('같은 위젯인지 확인', (0,'SET  ·  Message','다른 문장을 넣고 다시 Play',107,76,172,40),(.26,'Create My Widget 1 Widget','이 노드를 두 번 만들지 않았는지 확인',319,36,318,159),(.64,'Return Value','두 Target의 파란 선이 같은 핀에서 시작',510,98,116,44)),
25: ('화면에서 거꾸로 확인', (0,'Message','글자가 비었다면 문장이 저장됐는지',43,212,145,57),(.28,'Return Value','변환한 값이 반환 노드까지 연결됐는지',572,103,129,41),(.54,'GetText_0','Designer의 Text 옆에 이 이름이 보여야 함',44,45,134,74)),
26: ('위치와 내용 분리', (0,'Canvas Panel','화면 왼쪽 위로 위치 고정',34,24,290,84),(.24,'message','같은 자리에 새 문장 표시',34,24,290,84),(.49,'다음 실습  ·  진입 횟수','숫자를 문장에 붙이기',34,24,290,84)),
}
# 6.3 borrows only the finished Set Message node of 6.4-08: the node beside it
# belongs to the next lesson. REFERENCES rects for that file are in this crop.
SET_NODE=(0,20,400,180)

TRIGGER={
2: ('결승선을 지나는 순간', (0,'지난번에 만든 위젯','화면 왼쪽 위의 Hello Widget!',57,47,435,126),(.3,'진입 횟수를 같은 자리에','공이 구역에 들어간 횟수 표시',41,32,230,72),(.47,'주황색 선','구역이 보이도록 켜 둔 표시  ·  게임에는 나오지 않음',332,131,176,219),(.83,'멈춰 있는 동안은?','한 구역 안에서는 한 번만 세기',706,143,251,201)),
3: ('MyMap4  ·  이동 대상', (0,'Level Blueprint  ·  방향키 그래프','지난 실습에서는 카메라가 이동 대상',34,38,664,238),(.29,'카메라 연결 끊기  ·  네 곳','Target 핀 우클릭 → Break All Pin Links',360,118,80,32),(.6,'아웃라이너에서 끌어오기','Outliner의 Sphere를 그래프에 놓기',20,196,236,112)),
4: ('로컬 축 고정', (0,'Sphere  →  Target','네 이동 노드에 같은 공 연결',280,510,203,61),(.38,'로컬 축','공이 돌면 앞쪽도 회전',647,635,175,52),(.58,'회전 쪽 실행선 분리','Tick 실행 핀 우클릭 → Break All Pin Links',280,510,203,61)),
5: ('방향키 한 번에 10 cm', (0,'좌우 키  ·  Delta Location','오른쪽 Y 10.0  /  왼쪽 Y -10.0',650,150,290,62),(.2,'앞뒤 키  ·  Delta Location','위쪽 X 10.0  /  아래쪽 X -10.0',650,627,290,62),(.43,'Compile → Play → 뷰포트 클릭','플레이 화면을 한 번 클릭한 뒤 방향키',0,0,0,0),(.68,'카메라는 고정, 공만 이동','방향키를 눌러 공이 움직이는지 확인',850,620,220,225)),
6: ('구역을 감지하는 상자', (0,'추가(Add) → 기본(Basic) → Trigger Box','툴바의 + 버튼에서 선택',286,56,51,41),(.53,'TriggerBox0','아웃라이너에서 이름 확인',44,427,187,28),(.76,'공과 간격 두기','처음부터 겹치지 않게 놓기',538,251,116,105)),
7: ('통과할 수 있는 구역', (0,'Trigger Box','막지 않고 겹침을 감지',1156,194,288,340),(.33,'박스 복사  ·  Alt + 드래그','앞뒤로 두 개씩, 모두 네 개',1215,539,391,448),(.53,'중심 높이  ·  Location Z','공과 같은 100.0으로 맞추기',1165,356,112,30),(.69,'시작 위치','어느 박스에도 닿지 않게',851,420,225,252)),
8: ('공의 오버랩 설정', (0,'오버랩 (Overlap)','두 물체의 충돌 영역이 겹친 상태',706,143,251,201),(.32,'Outliner  →  Sphere 선택','박스가 아니라 공을 먼저 선택',48,410,180,21),(.51,'Details  →  Overlap 검색','검색 칸에 Overlap 입력',11,30,330,26),(.71,'Generate Overlap Events','공에서 이벤트 발생 켜기',14,86,346,30)),
9: ('박스 네 개 모두 확인', (0,'Generate Overlap Events','박스 네 개도 각각 체크',17,87,343,29),(.28,'Collision Presets  =  Trigger','검색을 지우고 Collision 항목에서 확인',20,62,150,26),(.57,'공과 박스 모두','Collision Enabled가 꺼지면 감지 못 함',20,62,150,26)),
10: ('화면에 올린 위젯 찾기', (0,'mywidget','레벨 블루프린트 변수 추가',11,381,179,29),(.54,'My Widget 1','변수 형식에서 위젯 선택',1092,216,161,32),(.74,'Object Reference','실제로 만든 객체를 가리킴',1092,216,161,32)),
11: ('무엇을 저장할까?', (0,'Set Message','인사말 문장을 저장',94,49,246,111),(.45,'Set mywidget','그 문장을 표시할 위젯 저장',422,48,254,111)),
12: ('한 객체에서 세 곳으로', (0,'Set Message  →  Set','흰 선으로 차례대로 실행',1390,54,173,35),(.3,'Return Value','처음 만든 위젯의 파란 핀',515,99,107,38),(.52,'Set mywidget','같은 위젯의 참조 저장',1512,80,155,42)),
13: ('박스를 먼저 선택', (0,'Outliner  →  TriggerBox0 선택','이벤트를 받을 박스부터 선택',35,429,215,26),(.23,'그래프 빈 곳 우클릭','선택한 박스의 이벤트 메뉴 열기',390,60,130,120),(.443,'Add Event for Trigger Box 0','Collision → Add On Actor Begin Overlap',390,60,130,120),(.73,'On Actor Begin Overlap','겹치기 시작할 때 실행되는 노드',40,39,176,35)),
14: ('누가 누구와 겹쳤을까?', (0,'Overlapped Actor','이벤트를 받은 박스',184,104,132,30),(.32,'Other Actor','구역에 들어온 물체',212,134,104,30),(.63,'공 이외의 액터도 가능','필요하면 비교 조건 추가',212,134,104,30)),
15: ('진입 횟수의 시작값', (0,'counter','레벨에 변수 추가',13,405,173,32),(.34,'Integer','진입 횟수를 정수로 보관',1086,212,169,38),(.72,'Default Value  ·  0 그대로','Compile 후 Details 맨 아래에 표시',962,648,100,22)),
16: ('counter  ·  하나의 변수', (0,'Get counter','지금까지 센 횟수 읽기',36,173,143,51),(.56,'Set counter','새로 계산한 횟수 저장',402,42,184,90)),
17: ('게임 시작 때 만든 위젯', (0,'Set Message 하나 더','BeginPlay 쪽 노드 복사 (Ctrl+C, Ctrl+V)',1180,40,252,122),(.39,'Get mywidget','처음 저장한 참조를 다시 읽기',33,220,146,49),(.55,'Target','같은 위젯의 표시 내용 변경',427,119,80,38)),
18: ('값을 하나씩 누적', (0,'Get counter  →  +','현재 횟수 읽기',33,173,139,47),(.33,'두 번째 입력 = 1','한 번 진입할 때 1 더하기',270,186,75,42),(.56,'Set counter','더한 값을 다시 저장',555,40,164,91)),
19: ('Append  ·  문자열 연결', (0,'Append','두 문자열을 순서대로 연결',540,38,243,108),(.4,'Set counter 출력','저장한 정수 가져오기',157,82,46,43),(.58,'B에 연결','정수에서 문자열로 자동 변환',315,94,145,54)),
20: ('값을 저장한 뒤 표시', (0,'A  →  Count:','고정 문구 뒤에 숫자 붙이기',827,172,117,45),(.26,'Return Value  →  Message','합친 문장을 위젯에 저장',1150,79,152,52),(.48,'흰 선의 실행 순서','진입 → 횟수 저장 → 글자 갱신',420,34,181,96)),
21: ('네 이벤트의 공통 처리', (0,'각 박스에서 이벤트 추가','각각 다른 박스 이름 확인',39,38,283,41),(.35,'TriggerBox0 ~ 3','진입 신호가 오는 네 곳',39,546,289,50),(.57,'Set counter','같은 노드로 실행선 모으기',566,232,173,94)),
22: ('첫 진입 뒤 멈춤', (0,'Hello Widget!','실습 시작 때 저장한 문구',57,47,435,96),(.29,'왼쪽 위 구역에 진입','닿으면 Count:1 (재현은 Count:0부터)',57,47,266,85),(.54,'손을 떼고 기다리면?','안에서는 Count:1 그대로  ·  주황색 선은 관찰용 표시',57,47,266,85)),
23: ('두 번째 박스', (0,'오른쪽 위 박스로 이동','첫 박스에서 나와 다음 박스에 닿을 때까지',706,143,251,201),(.5,'Count:2','공의 일부만 겹쳐도 진입 시작',41,32,170,54)),
25: ('같은 곳에 다시 진입', (0,'Count:3','나와도 지금까지의 횟수 유지',57,47,266,85),(.38,'완전히 빠져나오기','겹침이 끝나야 합니다',57,47,266,85),(.62,'다시 겹치기 시작하면','새 진입이므로 Count:4',57,47,266,85)),
26: ('진입 이벤트 점검', (0,'Set counter 우클릭 → Add Breakpoint','실행이 이 노드에 오면 멈춤',540,222,214,150),(.37,'멈추지 않는다면','빨간 표시가 중단점 (6.1 실습 화면)',296,14,80,62),(.53,'이벤트 연결','해당 박스의 실행선이 Set counter까지',330,150,205,220),(.72,'위치와 오버랩','높이와 양쪽의 감지 설정 확인',34,207,300,135)),
27: ('화면 갱신 점검', (0,'Set Message  ·  Target','어느 위젯에 쓰고 있나요?',1158,116,101,38),(.41,'mywidget','처음 저장한 위젯인가요?',819,344,145,54),(.67,'Append  ·  B','새 숫자가 넘어왔나요?',819,212,72,36)),
28: ('응용  ·  공만 세기', (0,'Other Actor == Sphere','들어온 액터가 공인지 비교',213,133,100,30),(.42,'Branch  ·  Condition','비교한 결과로 경로 선택',213,133,100,30),(.68,'True  →  Set counter','공일 때만 1 증가',213,133,100,30)),
29: ('이벤트와 화면의 연결', (0,'겹치기 시작한 순간','그때만 횟수를 1 늘리기',706,143,251,201),(.22,'같은 위젯에 표시','Count: 뒤에 횟수 붙이기',41,32,230,72),(.38,'직접 놓은 공','레벨의 Sphere를 참조',845,424,233,244),(.7,'다음 실습  ·  삼인칭','캐릭터는 누가 어디에 놓을까요?',0,0,0,0)),
}


DATA={'6.2':BALL,'6.3':WIDGET,'6.4':TRIGGER}
# Prior and follow-on steps in the same lab. In particular, the unoccluded
# Message field in 6.4-09 is legible where 6.3-19 has an old red outline.
REFERENCES={
    ('6.2',11,0):('6.2-09.png',(471,154,110,59)),
    ('6.2',17,0):('6.1-02.png',(5,690,125,28)),
    ('6.2',20,2):('6.1-30.png',(53,48,156,98)),
    ('6.2',24,0):('6.1-12.png',(8,331,184,25)),
    ('6.2',24,1):('6.1-12.png',(962,100,155,28)),
    ('6.2',34,1):('6.2-39.png',(35,346,548,200)),
    ('6.2',34,2):('6.3-01.png',(39,30,279,59)),
    ('6.3',5,0):('6.3-02.png',(6,128,186,26)),
    ('6.3',5,1):('6.3-02.png',(270,232,640,338)),
    ('6.3',5,2):('6.3-03.png',(8,452,200,36)),
    ('6.3',6,0):('6.3-03.png',(6,203,180,22)),
    ('6.3',6,1):('6.3-04.png',(278,240,92,46)),
    ('6.3',7,0):('6.3-04.png',(278,240,92,46)),
    ('6.3',7,1):('6.3-05.png',(5,44,146,27)),
    ('6.3',7,3):('6.3-04.png',(278,240,92,46)),
    ('6.3',9,2):('6.3-05.png',(310,68,262,32)),
    ('6.3',9,3):('6.3-07.png',(10,58,196,44)),
    ('6.3',10,0):('6.1-30.png',(53,48,156,98)),
    ('6.3',10,1):('6.1-27.png',(68,104,170,72)),
    ('6.3',10,2):('6.3-08.png',(212,146,236,28)),
    ('6.3',16,0):('6.3-05.png',(310,68,262,32)),
    ('6.3',16,1):('6.3-05.png',(8,68,742,32)),
    ('6.3',16,2):('6.3-14.png',(34,38,138,75)),
    ('6.3',21,3):('6.4-08.png',(107,76,172,40)),
    ('6.3',24,0):('6.4-08.png',(107,76,172,40)),
    ('6.3',24,1):('6.3-19.png',(319,36,318,159)),
    ('6.4',2,0):('6.3-20.png',(57,47,435,126)),
    ('6.4',2,1):('6.4-19.png',(41,32,230,72)),
    ('6.4',2,2):('6.4-19.png',(332,131,176,219)),
    ('6.4',2,3):('6.4-19.png',(706,143,251,201)),
    ('6.4',3,0):('6.2-44.png',(34,38,664,238)),
    ('6.4',3,1):('6.2-44.png',(360,118,80,32)),
    ('6.4',4,2):('6.2-39.png',(130,382,297,34)),
    ('6.4',5,2):('6.3-20.png',(0,0,0,0)),
    ('6.4',5,3):('6.3-20.png',(850,620,220,225)),
    ('6.4',7,2):('6.4-03.png',(1165,356,112,30)),
    ('6.4',8,0):('6.4-19.png',(706,143,251,201)),
    ('6.4',8,1):('6.4-03.png',(48,410,180,21)),
    ('6.4',13,0):('6.4-03.png',(35,429,215,26)),
    ('6.4',17,0):('6.4-09.png',(1180,40,252,122)),
    ('6.4',22,0):('6.3-20.png',(57,47,435,96)),
    ('6.4',26,1):('6.1-34.png',(296,14,80,62)),
    ('6.4',26,3):('6.4-03.png',(1068,359,145,33)),
    ('6.4',29,0):('6.4-19.png',(706,143,251,201)),
    ('6.4',29,1):('6.4-19.png',(41,32,230,72)),
    ('2.3',3,1):('2.3-36.png',(150,0,60,28)),
    ('2.3',27,0):('2.3-18.png',(561,297,106,82)),
    ('2.3',27,1):('2.3-18.png',(1160,519,44,34)),
    ('2.3',28,0):('2.3-36.png',(495,285,305,165)),
    ('2.3',28,1):('2.3-36.png',(104,0,44,28)),
    ('2.3',30,0):('2.3-32.png',(301,337,643,147)),
    ('2.3',30,1):('2.3-32.png',(301,345,643,55)),
    ('2.3',30,2):('2.3-32.png',(301,428,643,56)),
    ('2.3',32,2):('2.3-36.png',(326,0,70,28)),
    ('2.3',33,0):('2.3-36.png',(56,0,48,26)),
    ('2.3',33,1):('2.3-36.png',(326,0,70,28)),
    ('2.3',33,2):('2.3-36.png',(326,0,70,28)),
    ('2.3',33,3):('2.3-36.png',(138,690,94,28)),
    ('2.3',36,0):('2.3-36.png',(0,0,0,0)),
    ('2.3',36,1):('2.3-36.png',(0,0,0,0)),
    ('2.3',36,2):('2.3-36.png',(0,0,0,0)),
}
# 6.4 scene 5: two Delta Location nodes at a time, so the values are readable.
# Scene 3: the 6.2 camera graph cut wide, so it sits in the same graph dock as the Sphere step.
CROPS64={(5,0):((1050,1032),(0,60,1050,545)),(5,1):((1050,1032),(0,535,1050,1020)),
    (3,0):((1430,676),(0,20,1430,640)),(3,1):((1430,676),(0,20,1430,640)),
    (17,0):((1739,291),(1000,0,1739,291))}  # the BeginPlay-side Set Message node, label not struck
def adjust64(n,idx,src,focus):
    size,box=CROPS64.get((n,idx),(None,None))
    if box and src.size==size:
        src=src.crop(box)
        if focus and len(focus)==4:focus=(focus[0]-box[0],focus[1]-box[1],focus[2]-box[0],focus[3]-box[1])
    return src,focus

# 6.4 scenes 22-23: the result shots play the UE take at native speed, then hold a real frame.
# (scene, step): (first take frame, last take frame, start in scene seconds or None = step start)
# Count changes at take frames 107, 271, 407. The take has no return to the start and no 3 -> 4.
PLAY64={(22,1):(26,160,None),(22,2):(160,160,None),(23,0):(165,280,3.2),(23,1):(280,280,None)}
HUD64=(49,40,322,133);BOX64={1:(498,196,762,524),2:(1168,196,1422,524)};BALL64=(1030,255,1236,462)
@lru_cache(1)
def take64():
    from course_render import Motion,source
    path,total,_=source('6.4',dict(asset=21))
    return Motion(path,total)
def play64(n,j,t,start,im,marker,green):
    a,b,at=PLAY64[n,j]
    f=max(a,min(b,a+round((t-(start if at is None else at))*60)))
    im.paste(take64().get(f),(0,0))
    count=sum(f>=q for q in (107,271,407))
    if t-start>.32:
        if (n,j)==(22,1) and not count:marker(im,BOX64[1],green)
        elif (n,j)==(23,0) and count<2:marker(im,BOX64[2],green)
        else:
            marker(im,HUD64)
            if n==23:marker(im,BALL64,green)
    return None

# 6.2 only. (scene, step): (capture, boxes). The step shows these parts of a
# real capture in the staging of the scene's own capture, so a node arrives on
# the sentence that adds it. boxes None: the whole capture, staged like the scene.
EARLIER={
    (3,0):('6.2-06.png',[(0,0,394,192)]),(3,1):('6.2-06.png',[(0,0,394,192)]),
    (4,0):('6.2-03.png',[(0,0,420,313)]),
    (7,0):('6.2-06.png',[(0,0,822,215),(290,190,822,332)]),
    (16,1):('6.2-11.png',None),
    (19,0):('6.1-03.png',None),(19,1):('6.1-03.png',None),(19,2):('6.1-03.png',None),(19,3):('6.1-03.png',None),
}
@lru_cache(2)
def reference(name):
    manifest=json.loads(Path(__file__).with_name('sources.json').read_text(encoding='utf-8-sig'))
    source=Path('D:/YamyamProduction/ue5-wiki/v1/captures')/name
    assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest[name]['sha256'],name
    with Image.open(source) as f:
        return f.convert('RGB')
LENGTH={'6.2':34,'6.3':26,'6.4':29}
VIDEO={'6.2':47,'6.3':21,'6.4':21}
CHAPTER={
'6.2':[(2,'공과 바닥'),(10,'틱마다 이동'),(16,'속도와 시간'),(20,'마우스 설정'),(27,'클릭과 회전'),(34,'카메라 이동')],
'6.3':[(2,'게임 화면과 HUD'),(9,'위젯 디자인'),(15,'생성과 표시'),(22,'문구 바인딩'),(26,'실행과 점검')],
'6.4':[(5,'공의 이동'),(9,'트리거 설정'),(12,'위젯 참조'),(17,'진입 이벤트'),(21,'카운터 갱신'),(29,'실행과 점검')]}
ANIM={'6.2':{3,9,10,11,14,15,16,21,22,25,27,31,32},'6.3':{9},'6.4':{2,7,8,18,22,23,25}}

def steps(key,n,scene):
    if scene['asset']==VIDEO[key]: return 60
    return 6 if n in ANIM[key] else 2

def frame_index(key,n,scene,u,total):
    """Playback in frame order. Open on the action in each question."""
    u=max(0.,min(1.,u))
    if key=='6.2' and n==1:
        # Isolate rightward dolly and leave the last frame up to compare tiles.
        f=150+round(40*min(1.,u/.62))
    elif key=='6.4' and n==1:
        # Follow the first contact into the pause, then begin leaving.
        f=58+round(137*u)
    else:
        f=round((total-1)*u)
    return min(total-1,max(0,f))

@lru_cache(None)
def font(px):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',px)

def text(im,x,y,s,px=32,col=PAPER,width=470,anchor='l'):
    while font(px).getlength(s)>width: px-=1
    assert px>=22,(s,px)
    d=ImageDraw.Draw(im)
    bbox=d.textbbox((0,0),s,font=font(px),anchor='lt')
    w=bbox[2]-bbox[0]
    x=round(x-{'l':0,'m':.5,'r':1}[anchor]*w)
    y=round(y-bbox[3]/2)
    assert x>=0 and y>=0 and x+w<=1920 and y+bbox[3]<905,(s,x,y,w)
    d.text((x,y),s,font=font(px),fill=col,anchor='lt')

def line(im,ps,col=EDGE,w=4):
    ImageDraw.Draw(im).line(ps,fill=col,width=w,joint='curve')

def dot(im,x,y,r,c,edge=None,w=2):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=w)

def box(im,rect,col=CARD,r=10,edge=None,w=2):
    ImageDraw.Draw(im).rounded_rectangle(rect,r,fill=col,outline=edge,width=w)

def zoom(im,src,rect,zone):
    a,b,c,d=zone
    x,y,w,h=rect
    midx=x+w/2; midy=y+h/2
    factor=min((c-a)/(w+31),(d-b)/(h+20),3.5)
    tw=min(src.width,round((c-a)/factor))
    th=min(src.height,round((d-b)/factor))
    sx=max(0,min(round(midx-tw/2),src.width-tw))
    sy=max(0,min(round(midy-th/2),src.height-th))
    crop=src.crop((sx,sy,sx+tw,sy+th))
    factor=min((c-a)/tw,(d-b)/th)
    crop=crop.resize((round(tw*factor),round(th*factor)),Image.Resampling.LANCZOS)
    im.paste(crop,((c+a-crop.width)//2,(b+d-crop.height)//2))

def brackets(im,rect,col=GOLD):
    x,y,w,h=rect
    dx=min(31,w*.29);dy=min(25,h*.32)
    for sx,i in [(x,1),(x+w,-1)]:
        for sy,j in [(y,1),(y+h,-1)]:
            pts=[(sx+dx*i,sy),(sx,sy),(sx,sy+dy*j)]
            line(im,pts,INK,10)
            line(im,pts,col,5)

@lru_cache(4)
def template(key,n,label,video):
    chapter=next(title for end,title in CHAPTER[key] if n<=end)
    im=Image.new('RGB',(1920,1080),BG)
    text(im,64,58,'얌얌코딩    /    UNREAL ENGINE 5     +     '+key,26,GOLD,880)
    text(im,1856,58,chapter+f'     /     {n:02}   ·   {LENGTH[key]}',25,DIM,630,'r')
    text(im,64,130,label,48,PAPER,1440)
    if video:text(im,1856,134,'UE 5.8   /   C++ 재현',25,BLUE,390,'r')
    box(im,(64,184,1264,885),'#10181F')
    box(im,(1300,184,1856,885))
    line(im,[(1336,292),(1820,292)],EDGE,3)
    return im

# Source shots with original red highlights sometimes show multiple pins.
# The small yellow brackets track only the currently narrated region.
def stage(im,src,focus):
    sw,sh=src.size; wide=sw/sh>2.82
    factor=min(1200/sw,680/sh,3.2)
    iw,ih=round(sw*factor),round(sh*factor)
    px=664-iw//2; py=(407 if wide else 535)-ih//2
    im.paste(src.resize((iw,ih),Image.Resampling.LANCZOS),(px,py))
    x,y,w,h=focus
    assert x>=0 and y>=0 and x+w<=sw and y+h<=sh,(focus,src.size)
    brackets(im,(round(px+x*factor)-6,round(py+y*factor)-6,round(w*factor)+12,round(h*factor)+12))
    if wide:
        box(im,(82,638,1246,866),SOFT)
        text(im,112,696,'확대',29,GOLD)
        zoom(im,src,focus,(219,649,1232,855))
    return wide

def ease(u,a,b):
    q=max(0.,min(1.,(u-a)/(b-a)))
    return q*q*(3-2*q)

def captionbar(im,s,col=MINT):
    text(im,1578,826,s,28,col,454,'m')

def ball(im,x,y,r=23):
    dot(im,x,y,r,'#A66751',PAPER,2)
    dot(im,x-r*.24,y-r*.32,r*.33,'#EDBC9C')

def diagram(im,key,n,u,step):
    # Each mini-diagram fits x=1340..1816, y=650..858.
    if key=='6.2':
        if n in (3,9,10,11,14,15,16):
            if n in (10,11,16):
                # Relative distances over one second. Slots mark endpoints.
                for j,(label,dst) in enumerate(([('10 cm/s',29),('100 cm/s',290)] if n==16 else [('30틱',145),('60틱',290)])):
                    y=679+j*72
                    text(im,1342,y,label,24,BLUE,115)
                    line(im,[(1490,y),(1780,y)],EDGE,4)
                    length=dst*ease(u,.1,.68)
                    line(im,[(1490,y),(1490+length,y)],MINT,9)
                    dot(im,1490+length,y,10,GOLD)
                captionbar(im,'같은 1초 동안의 거리' if n==16 else '예시  ·  매 틱 1 cm씩 이동')
            else:
                count=6 if n in (3,9) else 5
                width=199 if n==15 else 399
                ti=round(count*ease(u,.04,.87))
                for i in range(count+1):
                    x=1378+i*width/count
                    line(im,[(x,674 if n==3 else 697),(x,746)],GOLD if n==3 and i<=ti else EDGE,6 if n==3 else 3)
                line(im,[(1378,724),(1777,724)],DIM,3)
                if n!=3:ball(im,1378+ti*width/count,724)
                captionbar(im,{3:'매 프레임 실행',9:'틱마다 1 cm',14:'10 cm/s  ×  0.1초  =  1 cm',15:'10 cm/s  ×  0.05초  =  0.5 cm'}[n])
            return True
        if n==7:
            for j in range(2):
                y=675+j*83
                text(im,1360,y,'참조 '+str(j+1),30,BLUE)
                line(im,[(1476,y),(1645,714)],BLUE,5)
            ball(im,1682,714,36)
            captionbar(im,'참조는 둘, 실제 공은 하나')
            return True
        if n in (21,25,27):
            line(im,[(1360,765),(1430,765),(1430,691),(1716,691),(1716,765),(1790,765)],MINT,5)
            for x in (1430,1716):dot(im,x,691,9,GOLD)
            if n==27:
                for x in range(1450,1716,32):line(im,[(x,727),(x,703)],MINT,4)
            x=1360+430*u
            dot(im,x,691 if 1430<=x<=1716 else 765,10,PAPER)
            captionbar(im,'누름             유지             놓음')
            return True
        if n==22:
            for x,a in ((1460,0),(1696,10 if u>=.5 else 0)):
                dot(im,x,725,64,'#844F3F',EDGE,3)
                ang=a*pi/180
                line(im,[(x,725),(x+57*sin(ang),725-57*cos(ang))],GOLD,6)
                dot(im,x+57*sin(ang),725-57*cos(ang),8,GOLD)
            text(im,1578,720,'→',36,DIM,76,'m')
            captionbar(im,'누르기 전              한 번 누른 뒤' if u>=.5 else '로컬 X축 회전')
            return True
        if n in (31,32):
            shift=round(3*ease(u,.03,.29))-round(3*ease(u,.59,.85)) if n==31 else 0
            x=1578-47*shift if n==31 else 1578
            r=26 if n==31 else 24+20*ease(u,.19,.68)
            for i in range(-4,5):
                j=(x-1578+i*r*1.65+225)%450+1353
                line(im,[(j,747),(j,784)],EDGE,3)
            line(im,[(1353,777),(1803,777)],DIM,3)
            ball(im,x,773-r,r)
            captionbar(im,'오른쪽 '+str(shift)+'걸음  ·  화면 속 위치' if n==31 else '공과 바닥이 함께 확대')
            return True
        if n==34:
            for i,s in enumerate(('한 번 누름','누르는 동안')):
                text(im,1340,683+78*i,s,25,BLUE,150)
                line(im,[(1516,703+78*i),(1808,703+78*i)],EDGE,4)
                for j in range(1 if not i else 8):
                    x=1520+j*40
                    line(im,[(x,703+78*i),(x,656+78*i)],MINT if i==step else DIM,5)
            captionbar(im,'실행 횟수 비교',DIM)
            return True
    if key=='6.3':
        if n==3:
            for i,entry in enumerate(['추가','User Interface','Widget Blueprint']):
                top=660+58*i
                if i:line(im,[(1359+32*i,top-34),(1359+32*i,top),(1377+32*i,top)],EDGE,4)
                text(im,1356+i*32+(26 if i else 0),top,entry,29,BLUE if i<2 else MINT,350)
            return True
        if n in (5,6):
            text(im,1376,675,'Canvas Panel',32,BLUE)
            line(im,[(1396,704),(1396,752),(1440,752)],DIM,4)
            text(im,1468,751,'Text Block' if n==6 else '글자를 놓을 자리',29,MINT)
            captionbar(im,'펼친 계층 구조' if n==6 else '배치할 구조',DIM)
            return True
        if n in (7,9):
            w=252+round(160*ease(u,.22,.55)) if n==9 else 412
            s='Hello Widget!' if n==9 and u<.56 else '텍스트 블록'
            test=Image.new('RGB',(412,111),SOFT)
            text(test,22,55,s,48,PAPER,385)
            im.paste(test.crop((0,0,w,111)),(1371,668))
            box(im,(1371,668,1371+w,779),None,1,GOLD,3)
            captionbar(im,'문구를 담을 공간' if n==9 else '표시 예시')
            return True
        if n in (21,22,24):
            text(im,1356,716,'위젯 1개',29,BLUE)
            for y,s in ((678,'화면에 표시'),(758,'내용 수정')):
                line(im,[(1489,716),(1555,716),(1599,y),(1625,y)],BLUE,4)
                dot(im,1625,y,7,BLUE)
                text(im,1643,y,s,28,PAPER,165)
            captionbar(im,'같은 객체를 참조')
            return True
    if key=='6.4':
        if n in (2,7,8,22,23,25):
            x=1390+274*ease(u,.25,.57)
            if n==22: x=1390+274*ease(u,.235,.56)
            if n==25: x=1664-274*ease(u,.08,.38)+274*ease(u,.48,.77)
            if n==23: x=1390+145*ease(u,.05,.41)
            hit=x+40>=1560
            box(im,(1560,659,1749,784),'#402F28' if hit else None,1,ORANGE,5)
            ball(im,x,722,40)
            if n==25:msg='재진입  →  4' if hit and u>.50 else ('기존 횟수 3' if hit else '이탈  →  3 유지')
            elif n==22:msg='진입 뒤 1 유지' if hit else '진입 전  ·  시작 문구'
            elif n==23:msg='일부만 겹쳐도 2' if hit else '현재 횟수 1'
            else:msg=('구역 안에 머무는 중' if u>.57 else '겹침 시작') if hit else '아직 겹치지 않음'
            captionbar(im,msg)
            return True
        if n in (18,19,20):
            result=round(2*ease(u,.04,.63))+1 if n==18 else 1
            text(im,1578,711,f'{result-1}  +  1  =  {result}' if n==18 else f'“Count:”  +  “{result}”',41,PAPER,444,'m')
            captionbar(im, '저장된 값  '+str(result) if n==18 else 'Count:1')
            return True
        if n==28:
            text(im,1578,683,'Other Actor == Sphere',32,BLUE,444,'m')
            line(im,[(1578,712),(1578,737),(1450,737),(1450,758)],MINT)
            line(im,[(1578,737),(1702,737),(1702,758)],DIM)
            text(im,1450,797,'True  →  +1',29,MINT,210,'m')
            text(im,1702,797,'False  →  유지',29,DIM,216,'m')
            return True
    return False


# Wide graphs get an enlarged crop below the original. A compact explanation
# belongs on the right, outside the image. Credits and subtitles are separate.
SUMMARY={
 ('6.2',5):'누가  +  얼마나', ('6.2',20):'선택한 네 노드만 삭제',
 ('6.2',34):'한 번 누르기  /  계속 누르기',
 ('6.3',13):'MyWidget1',('6.3',14):'생성 결과가 곧 표시 대상',
 ('6.3',15):'시작  →  생성  →  표시',('6.3',16):'함수 결과  →  화면',
 ('6.3',20):'다음 연결은 파란 핀',
 ('6.4',11):'문자열  /  객체 참조',('6.4',12):'표시  →  작성  →  기억',
 ('6.4',27):'위젯 참조와 표시값 점검'}
_LAST=None
def still(key,n,scene,u,src):
    global _LAST
    head,*entries=DATA[key][n]
    step=max(i for i,item in enumerate(entries) if item[0]<=u)
    ident=(key,n,step,scene['label'],scene['asset'],src.size)
    if _LAST is None or _LAST[0]!=ident:
        im=template(key,n,scene['label'],False).copy()
        text(im,1336,239,head,35,GOLD,484)
        focus=entries[step][3:]
        if (key,n,step) in REFERENCES:
            name,focus=REFERENCES[key,n,step]
            src=reference(name)
            if key=='6.3' and name=='6.4-08.png':
                # The node beside it belongs to next lesson's variable storage.
                src=src.crop(SET_NODE)
        wide=stage(im,src,focus)
        for i,(_,title,note,*_) in enumerate(entries):
            active=i==step
            y=339+i*(110 if len(entries)==3 else 142)
            col=MINT if active else DIM
            dot(im,1354,y,17,col if active else EDGE)
            text(im,1354,y,str(i+1),22,INK if active else DIM,30,'m')
            text(im,1390,y,title,33,col,432)
            text(im,1390,y+46,note,27,PAPER if active else DIM,432)
        if diagram(im,key,n,u,step):
            text(im,1814,859,'설명도',22,DIM,140,'r')
            # Subsequent draws replace only this rectangle.
            box(im,(1332,643,1824,848),CARD,0)
        elif wide:
            line(im,[(1336,659),(1818,659)],EDGE,2)
            text(im,1578,749,SUMMARY.get((key,n),entries[step][1]),32,MINT,456,'m')
        else:
            text(im,1339,668,'선택 영역 확대',24,DIM)
            zoom(im,src,focus,(1339,699,1817,853))
        _LAST=(ident,im)
    out=_LAST[1].copy()
    diagram(out,key,n,u,step)
    return out

def accumulated(f,start,end):
    return max(0,min(f-start+1,end-start))

@lru_cache(8)
def live_guide(key,n,label,phase):
    im=template(key,n,label,True).copy()
    if key=='6.2':
        if n==1:
            lines=('바닥도 따라갈까?','화면 중심','처음 공이 있던 가로 위치','공 아래 타일','그림자와 함께 살펴보세요')
        else:
            lines=[
                ('공의 중심에 주목','로컬 X축','표면 무늬를 따라가 보세요','공의 위치','그림자와 타일은 그대로'),
                ('회전 중','로컬 X축','틱마다 10°씩 회전','Target  ·  Sphere','공의 중심은 고정'),
                ('두 바퀴 회전 완료','72틱  ×  10°','끝 각도에서 정지','공의 위치','그림자와 타일은 그대로'),
                ('카메라 좌우 이동','Target  ·  CameraActor','시점이 움직입니다','공과 바닥','화면에서 같은 쪽으로 이동'),
                ('카메라 앞뒤 이동','Target  ·  CameraActor','가까워졌다가 멀어집니다','공과 바닥','크기가 함께 달라집니다')][phase]
        text(im,1337,240,lines[0],35,GOLD)
        for j in range(2):
            text(im,1337,349+140*j,lines[1+2*j],33,MINT)
            text(im,1337,403+140*j,lines[2+2*j],29,PAPER)
        line(im,[(1337,623),(1817,623)],EDGE,2)
        captionbar(im,'X축 회전 안내선' if phase<3 else '화면 속 공의 위치  ·  설명도',DIM)
    else:
        text(im,1337,240,'같은 프레임  ·  왼쪽 위 확대',31,GOLD,490)
        if key=='6.3':
            text(im,1337,503,'왼쪽 위 모서리가 기준',33,MINT)
            text(im,1337,562,'글자까지의 간격은 그대로',30,PAPER)
            captionbar(im,'화면 속 공의 위치  ·  설명도',DIM)
        else:
            text(im,1337,507,'진입한 구역' if n!=1 else '어디서 숫자가 바뀔까?',33,MINT)
            text(im,1337,563,'재현 화면은 0부터 시작합니다',27,PAPER)
            captionbar(im,'진입 순서  ·  설명도',DIM)
    return im

def live(key,n,scene,src):
    f=int(scene['_frame'])
    phase=sum(f>=i for i in (12,84,150,348)) if key=='6.2' else 0
    im=live_guide(key,n,scene['label'],phase).copy()
    # 1200 x 675 at 5/8 the original scale, preserving viewport proportions.
    im.paste(src.resize((1200,675),Image.Resampling.BILINEAR),(64,197))
    if key=='6.2':
        angle=10*accumulated(f,12,84)
        if f<150:
            a=angle*pi/180
            x=664; y=197+734*.625; r=79
            dot(im,x,y,r,None,INK,9)
            dot(im,x,y,r-2,None,GOLD,4)
            p=lambda radius:(x+radius*sin(a),y-radius*cos(a))
            line(im,[p(50),p(90)],INK,14)
            line(im,[p(50),p(90)],GOLD,8)
            dot(im,*p(77),12,GOLD,INK,3)
            text(im,1578,721,str(angle)+'°',55,GOLD,410,'m')
            return im
        # Camera offsets are measured in world centimetres in CopperTick.inl.
        # The sphere centre remains at (500,0,100); 90 degrees horizontal FOV.
        cam_y=5*(accumulated(f,150,190)-accumulated(f,210,290)+accumulated(f,302,342))
        dx=500-5*(accumulated(f,348,370)-accumulated(f,382,404))
        cx=664-600*cam_y/dx
        cy=197+337.5+600*100/dx
        r=600*50/dx
        for a,b in ((545,581),(768,806)):
            line(im,[(664,a),(664,b)],INK,10)
            line(im,[(664,a),(664,b)],GOLD,5)
        if n==1:
            line(im,[(cx-30,cy-r-18),(cx,cy-r-5),(cx+30,cy-r-18)],INK,10)
            line(im,[(cx-30,cy-r-18),(cx,cy-r-5),(cx+30,cy-r-18)],MINT,5)
        x=1578+(cx-664)*.62
        radius=24*500/dx
    elif key=='6.3':
        # Crop the current source instead of typesetting a replacement HUD.
        im.paste(src.crop((50,37,495,139)).resize((478,110)),(1338,330))
        brackets(im,(94,219,282,66))
        line(im,[(66,254),(90,254)],GOLD,4)
        line(im,[(204,197),(204,215)],GOLD,4)
        cam_y=-2*accumulated(f,12,100)+2*accumulated(f,102,278)-2.5*accumulated(f,278,346)
        x=1578-cam_y*.79
        radius=24
    else:
        im.paste(src.crop((55,46,320,135)).resize((478,160)),(1338,309))
        brackets(im,(94,219,172,66))
        # These are measured changes of the encoded HUD, not estimates from
        # the projected centre, which enters the zone later than its surface.
        count=sum(f>=i for i in (107,271,407))
        for i,(x,y) in enumerate(((1442,650),(1710,650),(1710,751),(1442,751))):
            col=GOLD if i==count-1 else MINT if i<count else EDGE
            box(im,(x-68,y-40,x+68,y+39),SOFT,3,col,4)
            if i<count:text(im,x,y,str(i+1),38,col,100,'m')
        if count>=2:line(im,[(1514,650),(1638,650)],MINT)
        if count>=3:line(im,[(1710,693),(1710,708)],MINT)
        return im
    line(im,[(1366,726),(1790,726)],EDGE,5)
    line(im,[(1578,673),(1578,778)],GOLD,4)
    ball(im,x,726,radius)
    return im

_LIVE=None
def render(key,n,scene,u,src,base=None):
    global _LIVE
    if scene['asset']==VIDEO[key]:
        identity=(key,n,scene['_frame'],scene['label'])
        if _LIVE and _LIVE[0]==identity:
            return _LIVE[1].copy()
        im=live(key,n,scene,src)
        _LIVE=(identity,im)
        return im.copy()
    return still(key,n,scene,u,src)
