"""Teaching layouts for the two earlier UE5 labs. Invoke via the batch renderer.

Cue times are a percentage of the spoken scene. Rectangles are (left, top,
right, bottom) in the original capture, never in the output. Auxiliary stills
come from the same wiki lab. They retain the editor UI or a visible crop label.
"""
from functools import lru_cache
from math import atan2, cos, sin, pi
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CAP = Path("D:/YamyamProduction/ue5-wiki/v1/captures")
BG, CARD, WELL = "#0D1318", "#172029", "#111B23"
TEXT, MUTED, GOLD, MINT = "#F4F7F5", "#ADC0CC", "#FFD65D", "#69E6C0"
BLUE, RED, LINE, INK = "#80CBFE", "#FF786E", "#364A56", "#101926"

# Each row is one spoken observation or action. Only the current target is marked.
ROOM = {
1: ("레벨 파일 하나면 될까?",
    (0,"탁자 하나, 의자 두 개","편집 중인 장면을 확인하세요"),
    (43,"친구의 컴퓨터","언리얼 에디터가 없다면?"),
    (68,"레벨 파일","저장한 장면이 그대로 열릴까?")),
2: ("한 장면에 필요한 자료",
    (0,"레벨","두 의자의 위치와 방향",(410,235,805,427)),
    (46,"메시와 머티리얼","의자의 모양과 표면",(943,463,1256,661)),
    (69,"실행에 필요한 파일","함께 모아야 합니다")),
3: ("에셋을 찾는 두 경로",
    (0,"이전 에디터","추가 메뉴의 Quixel Bridge",(178,107,369,133)),
    (59,"UE 5.8  ·  Window → Fab","Fab은 에픽게임즈의 에셋 마켓")),
4: ("돌을 어디에 쓸까요?",
    (0,"Megascans","실제 물체와 표면을 스캔한 자료"),
    (34,"3D Assets","공간에 놓을 입체 모델",(41,216,198,254)),
    (52,"Surfaces","기존 물체에 입힐 표면",(41,614,159,645))),
5: ("돌덩이 자체를 놓으려면",
    (0,"SM_Rock","산길에 놓을 바위",(285,143,626,677)),
    (54,"Static Mesh","여러 방향에서 보이는 입체 모양",(61,22,195,54))),
6: ("바닥에 돌 느낌을 내려면",
    (0,"Materials","기존 바닥에 입힐 재질",(10,201,217,222)),
    (31,"M_Rock_Basalt","빛을 받는 표면이 바뀝니다",(347,270,448,436))),
7: ("그림에 들어 있는 정보",
    (0,"T_Brick_Clay_New_D","벽돌 색과 무늬를 담은 그림",(553,38,652,159)),
    (63,"벽의 두께는?","이 텍스처만으로 알 수 없어요")),
8: ("여러 그림이 한 표면으로",
    (0,"Material Graph","텍스처를 조합하는 곳",(274,154,803,504)),
    (32,"미리 보기","구 표면에 나타난 벽돌 무늬",(21,142,228,358)),
    (58,"탁자를 찾는다면 3D 모델","나무 Surface는 표면만 바꾸는 머티리얼")),
9: ("Bridge에서 Fab으로",
    (0,"Modular Building Door","기존 Bridge 화면의 예시",(644,510,828,696)),
    (29,"Get It on Fab","선택한 항목의 상세 페이지",(1653,1050,1877,1097)),
    (69,"Fab에서 검색  →  Wooden Table","화면은 이전 Bridge · 언리얼 지원 3D 모델")),
10: ("지금 프로젝트에 있나요?",
     (0,"Fab 상세 페이지","가격 · 이용 조건 · 지원 버전 확인"),
     (32,"Add to Project","라이브러리에 담은 모델을 현재 프로젝트로"),
     (67,"Content Browser","화면은 StarterContent 예시 · 받은 모델도 여기서 확인",(20,234,220,251))),
11: ("예제 가구 찾기",
     (0,"StarterContent","예제 콘텐츠가 있는 경우",(25,104,195,123)),
     (44,"Props","가구가 있는 폴더",(6,234,221,251)),
     (60,"SM_TableRound","유형은 Static Mesh",(1075,207,1176,378))),
12: ("아래에서 본 탁자",
     (0,"상판","의자를 놓을 자리를 살펴보세요",(347,330,593,370)),
     (34,"가운데 받침","양옆에 남는 공간을 비교하세요",(429,365,511,462))),
13: ("같은 모델, 다른 조작",
     (0,"더블 클릭","모델만 미리 봅니다"),
     (52,"레벨로 드래그","Content Drawer나 Content Browser에서 바닥으로")),
14: ("레벨 속 탁자 선택",
     (0,"Outliner  ·  Table","막 놓으면 SM_TableRound · F2로 이름 변경",(7,430,295,452)),
     (35,"액터  ·  Actor","레벨에 놓인 물체 하나",(561,297,667,379)),
     (56,"F  ·  가까이에서 보기","선택한 액터로 시점 이동",(561,297,667,379)),
     (72,"W  ·  파란 Z축 화살표","위아래로 끌거나 Location Z 값 입력",(1160,357,1228,391))),
15: ("모델 하나를 두 번 배치",
     (0,"SM_Chair","프로젝트에 있는 의자 모델",(552,39,654,203)),
     (29,"탁자 양쪽으로 드래그","한 자리씩 따로 배치합니다"),
     (61,"Outliner","의자 액터가 몇 개일까요?")),
16: ("세운 채로 방향 바꾸기",
     (0,"Chair_A  /  Chair_B","같은 메시의 두 액터 · 막 놓으면 SM_Chair, SM_Chair2",(52,355,168,392)),
     (34,"E  ·  회전 도구","돌릴 의자 하나만 선택",(664,251,762,373)),
     (65,"Z축을 중심으로","바닥과 나란한 고리 사용",(1167,387,1215,413))),
17: ("오른쪽 의자만 돌리기",
     (0,"Chair_B","선택한 액터의 회전만 변경"),
     (27,"Chair_A","맞은편 의자의 방향은 유지"),
     (64,"위치와 회전","액터마다 따로 저장됩니다")),
18: ("바닥에 닿았을까요?",
     (0,"의자 밑면","시점을 낮춰 바닥과 비교"),
     (40,"피벗  ·  위치의 기준점","높이가 같아도 밑면은 다를 수 있어요")),
19: ("너무 가까운 의자",
     (0,"등받이와 상판","사람이 앉을 공간이 좁습니다"),
     (55,"의자를 뺄 방향","탁자 중심에서 멀어지는 쪽")),
20: ("두 자리의 여유 공간",
     (0,"바닥 눈금","탁자에서 멀어지도록 이동"),
     (36,"간격을 비교한 뒤 레벨 저장","File → Save Current Level (Ctrl+S) · 이름을 정합니다",(56,0,101,26)),
     (63,"다음 비교","배치를 고정한 채 표면만 변경")),
21: ("먼저 표면을 지정합니다",
     (0,"Table","레벨에서 탁자 액터 선택",(550,286,678,393)),
     (24,"Materials → Element 0","하나뿐인 칸의 드롭다운에서 M_Wood_Walnut 선택",(944,578,1252,664)),
     (54,"호두나무  ·  M_Wood_Walnut","상판과 다리가 함께 바뀜 · 이 화면엔 나뭇결이 안 보임")),
22: ("무엇이 달라졌을까요?",
     (0,"구리  ·  M_Metal_Copper","같은 Element 0에 새 머티리얼 적용"),
     (25,"메시 유지","상판 모양과 의자 위치는 그대로"),
     (56,"표면 변경","빛이 비치는 모습이 달라집니다")),
23: ("최종 표면 고르기",
     (0,"참나무  ·  M_Wood_Oak","상판에 나타나는 나뭇결"),
     (20,"File → Save All","Ctrl+Shift+S  ·  레벨과 관련 에셋 모두 저장",(56,0,101,26)),
     (52,"실행할 때의 첫 장면","어떤 레벨을 열어야 할까요?")),
24: ("어떤 맵이 열릴까요?",
     (0,"Maps","여러 레벨이 들어 있는 폴더",(11,181,222,202)),
     (21,"Level","산 모양 아이콘 아래 유형 확인",(239,38,340,206)),
     (62,"작업 중인 맵과 시작 맵","서로 다를 수 있습니다")),
25: ("메뉴와 본편을 나눈 예시",
     (0,"UE 5.8  ·  Window → Fab","화면은 이전 Bridge의 Fab 안내 배너",(1336,142,1508,192)),
     (39,"Fab에서 검색  →  Stack O Bot","에픽게임즈의 샘플 게임 프로젝트"),
     (62,"게시자  ·  Epic Games","설치한 엔진 버전을 지원하는지 확인")),
26: ("샘플은 별도 폴더에",
     (0,"Epic Games Launcher → Unreal Engine → Library","Stack O Bot의 Create Project"),
     (42,"현재 화면은 연습용 프로젝트","Maps 폴더에 보이는 레벨들",(4,180,220,200)),
     (67,"샘플 프로젝트 열기","프로젝트에 따라 맵 목록 변경")),
27: ("플레이한 발판 추적",
     (0,"플레이를 멈추고 액터 선택","화면은 연습용 레벨 · 탁자를 고른 예"),
     (34,"Details → Static Mesh","폴더와 돋보기 아이콘이 찾아보기 · 예시는 탁자"),
     (72,"연습용 예시  ·  SM_Stairs","계단 모델도 같은 방법으로",(262,314,576,547))),
28: ("에디터가 열릴 때",
     (0,"가구를 놓은 프로젝트로","샘플을 닫고 연습용 프로젝트를 엽니다"),
     (34,"Edit → Project Settings","편집 메뉴에서 프로젝트 세팅 열기"),
     (50,"Maps & Modes  ·  맵 및 모드","왼쪽 PROJECT 목록에서 선택",(35,187,256,213)),
     (64,"Editor Startup Map","에디터를 열 때 보이는 레벨",(302,343,949,397))),
29: ("친구가 게임을 켤 때",
     (0,"Game Default Map","아래쪽이 게임의 시작 레벨",(301,424,944,480)),
     (40,"현재 설정  ·  Entry","두 항목의 값이 같습니다",(687,337,940,478)),
     (62,"Game Default Map 드롭다운","저장한 레벨 이름 선택 · 화면은 바꾸기 전 Entry",(302,429,941,477))),
30: ("시작 맵을 다르게 설정",
     (0,"예시  ·  시작 맵을 따로 지정","화면의 값은 둘 다 Entry"),
     (53,"Editor Startup Map  →  MainWorld","작업자는 본편에서 시작"),
     (72,"Game Default Map  →  MainMenu","지정하면 DefaultEngine.ini에 바로 저장")),
31: ("게임 실행에 필요한 구성",
     (0,"실행 프로그램","게임을 켜는 파일"),
     (25,"게임 데이터","시작 맵과 연결된 에셋"),
     (52,"Project Settings","Packaging에서 설정 확인",(35,235,258,261))),
32: ("개발용 실행 시험",
     (0,"Project  ·  Build Configuration","Packaging 설정 아래쪽의 빌드 구성",(17,662,451,687)),
     (26,"Development","이번 실행 시험용 · Shipping은 출시용",(316,660,470,688)),
     (56,"Platforms → Windows","SDK 경고 확인 · 화면에서는 위쪽 메뉴 줄")),
33: ("Windows 패키지 만들기",
     (0,"File → Save All","Ctrl+Shift+S  ·  에디터로 돌아와 모두 저장"),
     (25,"Platforms → Windows → Package Project","화면 위쪽 메뉴 줄의 Platforms에서 시작"),
     (54,"출력 폴더는 따로","프로젝트 폴더 밖에 새 폴더  ·  이름은 영문으로"),
     (76,"Output Log","실패하면 처음 나온 오류부터 확인")),
34: ("폴더 통째로 복사하기",
     (0,"에디터의 기준 장면","가구 배치 기억 · 게임은 PlayerStart 위치에서 시작"),
     (26,"완료 알림 후 복사","원래 폴더 구조를 유지합니다"),
     (61,"실행 파일과 데이터","함께 옮겨야 장면을 읽습니다")),
35: ("복사한 폴더에서 시험",
     (0,"에디터 닫기","복사본 안에서 게임 실행"),
     (33,"다른 맵이 열리면","Game Default Map 확인"),
     (56,"의자가 예전 자리에 있다면","마지막 저장 후 다시 패키징")),
36: ("친구에게 건넬 것",
     (0,"의자 모델과 표면","모양과 재질을 담은 자료"),
     (34,"저장한 레벨","두 액터의 위치와 방향"),
     (61,"패키지 폴더 전체","실행 파일과 데이터까지 함께")),
}

ANIM = {
2: ("첫발을 뗄 시점",
    (0,"앞선 실습  ·  Sequencer","클립을 놓던 타임라인",(488,64,1150,150)),
    (40,"시작 시간","타임라인 위의 위치로 정했습니다",(488,36,1150,62)),
    (65,"플레이어의 행동은?","이동 키를 누를 시각은 미리 알 수 없습니다")),
3: ("지금 보여 줄 자세",
    (0,"캐릭터마다 판단","걷는 중인지 값을 확인합니다"),
    (43,"왼쪽  ·  프리뷰","적용된 자세를 보는 곳",(6,157,486,547)),
    (61,"가운데  ·  그래프","자세를 고르는 조건을 연결",(526,173,1558,984))),
4: ("이전 시퀀스부터 정지",
    (0,"Outliner → MyLevelSequence2","Details → Playback → Auto Play 끄기"),
    (35,"Sequencer","미리 보기 정지  ·  아래쪽 재생 버튼 줄",(64,240,366,266)),
    (50,"캐릭터의 Mesh","Details → Animation → Animation Mode",(10,26,190,54))),
5: ("새 파일을 둘 폴더",
    (0,"Content Browser","저장할 폴더 열기",(398,409,930,441)),
    (25,"Add → Animation","하위 메뉴의 Animation Blueprint",(84,366,300,390)),
    (54,"애니메이션 블루프린트","캐릭터가 지금 보일 자세를 정하는 블루프린트",(88,187,318,212)),
    (81,"Create Animation Blueprint","쓸 뼈대를 묻는 창",(120,6,380,36))),
6: ("몸을 움직일 뼈의 연결",
    (0,"TutorialTPP_Skeleton","목록의 뼈대를 선택합니다",(23,146,383,202)),
    (31,"TutorialTPP","화면에 보이는 캐릭터의 몸"),
    (57,"Skeleton","팔꿈치와 무릎이 이어진 구조",(23,146,383,202))),
7: ("애님 블루프린트 저장",
    (0,"Parent Class: AnimInstance","창 아래쪽  ·  기본값 그대로 둡니다",(14,462,300,492)),
    (44.4,"MyTPP_BP1","Create 후 저장  ·  화면 예시의 표기는 MYTPP_BP1",(5,102,112,126)),
    (73.7,"더블 클릭","애니메이션 블루프린트 에디터가 열립니다",(5,5,100,100))),
8: ("값을 갱신하는 곳",
    (0,"Event Graph","판단에 쓸 값을 갱신하는 그래프",(497,498,840,722)),
    (43,"오늘은 프리뷰에서","값을 직접 바꿉니다  ·  이 그래프는 그대로"),
    (74,"AnimGraph","탭을 눌러 포즈를 정하는 그래프로",(207,2,395,36))),
9: ("한 순간의 포즈",
    (0,"걷다가 멈춘 한 순간","프리뷰의 정지 화면으로 떠올려 보세요"),
    (21.8,"발의 위치","어느 발이 앞에 있나요?",(240,318,372,392)),
    (34.5,"무릎","얼마나 굽었는지 보세요",(232,270,360,330)),
    (49.3,"포즈 (Pose)","그 순간 뼈 전체가 이룬 자세",(215,75,400,392)),
    (78,"AnimGraph","화면에 보여 줄 포즈를 정하는 곳",(405,362,668,605))),
10: ("포즈가 들어갈 자리",
     (0,"사람 모양의 핀","Result 글자 바로 왼쪽",(26,124,48,147)),
     (40,"포즈 입력","완성된 자세를 받는 곳",(24,120,99,153)),
     (69,"첫 실습","걷는 자세를 보내 봅니다")),
11: ("걷기 동작 찾기",
     (0,"Asset Browser 탭","오른쪽 아래 패널  ·  Tutorial_Walk_Fwd 검색",(1780,592,1940,624)),
     (29.3,"그래프로 드래그","놓은 자리에 걷기 재생 노드가 생깁니다",(835,646,1100,724)),
     (46.3,"Content Drawer → Settings","Show Engine Content 체크",(168,818,334,854)),
     (68.6,"All → Engine → Content → Tutorial","→ SubEditors → TutorialAssets → Character",(120,876,1223,906))),
12: ("지금 이 순간의 자세",
     (0,"Sequence Player","Tutorial_Walk_Fwd를 재생하는 노드",(42,46,195,85)),
     (45,"오른쪽 포즈 핀","지금 이 순간의 자세를 내보냅니다",(154,84,196,120)),
     (75,"다음 순간","시간이 흐르면 다음 자세가 나옵니다")),
13: ("포즈를 직접 연결",
     (0,"걷기 출력 핀","오른쪽에서 선을 끌기",(181,75,210,103)),
     (27,"Result","최종 포즈 입력에 놓기",(308,125,398,166)),
     (57,"지금은 한 경로","걷기 자세가 바로 출력됩니다")),
14: ("수정한 그래프 적용",
     (0,"Compile","위쪽 툴바의 Compile 버튼",(124,64,246,112)),
     (29,"Save","바로 왼쪽 디스크 아이콘  ·  그래프 저장",(12,66,48,108)),
     (42.3,"Compiler Results (컴파일 결과)","오류 줄의 노드 이름 클릭 → 그 노드로 이동",(326,568,560,594))),
15: ("한 번 걷고 멈춘다면",
     (0,"왼쪽 프리뷰","발을 내딛은 자세 확인",(175,190,300,345)),
     (48.5,"Tutorial_Walk_Fwd","걷기 재생 노드 선택",(606,351,816,473)),
     (72.7,"Details → Settings → Loop Animation","체크가 켜져 있는지 확인",(606,351,816,473))),
16: ("레벨의 캐릭터에 적용",
     (0,"레벨의 Character 선택","Details에서 Mesh (CharacterMesh0)",(60,140,350,430)),
     (35.8,"Animation Mode","Use Animation Blueprint",(945,30,1205,70)),
     (57.2,"Anim Class","MyTPP_BP1 지정  ·  화면 예시는 MYTPP_BP1_C",(945,72,1205,110)),
     (82.7,"Play","레벨 에디터 툴바의 재생 버튼으로 확인")),
17: ("대기를 추가했는데도 걷는 이유",
     (0,"Tutorial_Idle","걷기 노드 아래에 놓습니다",(61,262,265,388)),
     (34.9,"Details → Settings → Loop Animation","이 노드도 체크 확인",(61,262,265,388)),
     (46.3,"대기 출력은 연결 전","선이 나가지 않은 핀",(212,326,262,366)),
     (69,"Result까지 이어진 선","아직 위쪽 걷기 하나뿐",(283,112,366,226))),
18: ("참과 거짓으로 선택",
     (0,"Blend Poses by Bool","우클릭 후 검색해 추가",(869,672,1458,745)),
     (33,"Bool","참 또는 거짓 중 한 값",(388,400,705,714)),
     (60,"이 실습의 약속","참이면 걷기, 거짓이면 대기")),
19: ("두 입력의 순서",
     (0,"True Pose  ·  참","위쪽 입력에 걷기 연결",(350,191,468,233)),
     (27,"False Pose  ·  거짓","아래쪽 입력에 대기 연결",(350,239,485,280)),
     (53,"두 선을 바꾸면?","참일 때 대기 자세가 나옵니다")),
20: ("1초가 뜻하는 시간",
     (0,"True / False Blend Time","두 방향을 모두 1.0으로",(476,168,722,233)),
     (35,"걷기 한 걸음의 길이?","시퀀스의 재생 속도는 그대로"),
     (56,"포즈 전환 시간","두 자세를 섞으며 바꾸는 시간")),
21: ("선택한 포즈를 출력",
     (0,"Blend  →  Result","혼합한 포즈를 최종 출력",(690,100,880,222)),
     (35,"걷기의 직결 해제","두 자세가 블렌드 노드를 거침"),
     (57.4,"Active Value","선택을 맡을 값의 입력 핀",(476,238,680,270))),
22: ("걷기 여부를 저장할 변수",
     (0,"My Blueprint → VARIABLES의 +","새 변수를 만듭니다",(506,1062,554,1094)),
     (25,"이름  ·  Flag","화면 예시의 표기는 flag",(10,1102,300,1136)),
     (41.7,"Variable Type → Boolean","참과 거짓을 담는 형식",(1750,176,1940,214)),
     (60.7,"Instance Editable","체크  ·  프리뷰에서 값을 바꿀 수 있게",(1750,258,1990,296)),
     (78,"Compile → Default Value","Details 아래쪽  ·  Flag 체크는 비워 둡니다")),
23: ("Flag를 읽어 오기",
     (0,"Flag","변수 목록에서 그래프로 드래그",(4,646,559,690)),
     (23,"Get Flag","현재 값을 읽습니다",(862,487,998,532)),
     (66,"값 변경은 잠시 뒤","미리 보는 캐릭터에서 시험")),
24: ("두 종류의 선",
     (0,"Get Flag → Active Value","빨간 핀을 연결한 뒤 Compile, Save",(350,258,460,412)),
     (47,"흰 선  ·  포즈","걷기와 대기 자세가 들어옵니다",(204,96,458,268)),
     (66,"빨간 선  ·  조건","어느 자세를 고를지 정합니다",(350,258,460,412))),
25: ("현재 프리뷰에서만 시험",
     (0,"Edit Selected Instance","선택한 인스턴스 편집"),
     (35,"Flag 켜기","걷기로 전환되는 다리 관찰"),
     (62,"프리뷰 인스턴스","지금 미리 보는 캐릭터에 적용")),
26: ("멈출 때의 무릎 비교",
     (0,"Flag 끄기","대기 자세로 돌아옵니다"),
     (21,"0초와 0.3초","같은 전환으로 무릎을 비교하세요"),
     (67,"두 방향 모두 복원","실험 후 Blend Time을 1초로")),
27: ("상태 사이의 이동 경로",
     (0,"점프를 더한다면?","참과 거짓 두 가지로는 모자랍니다"),
     (41,"상태  ·  State","대기, 걷기처럼 캐릭터가 지금 하는 행동"),
     (62,"AnimGraph에서 우클릭","State Machine 검색 후 추가",(16,101,585,145))),
28: ("어디에서 포즈를 받나요?",
     (0,"MyState1","상태 머신의 이름 지정",(648,43,823,165)),
     (23,"Result","상태 머신 출력을 연결",(956,466,1100,518)),
     (48,"이전 블렌드 노드","최종 출력에서 분리된 상태",(50,302,388,610))),
29: ("처음 들어갈 상태",
     (0,"MyState1","더블 클릭  ·  상태 머신 안쪽이 열립니다",(640,38,828,160)),
     (17.6,"Entry","가운데를 누른 채 빈 곳으로 드래그",(59,79,163,131)),
     (32,"Add State…","놓으면 뜨는 메뉴에서 선택",(300,80,395,132)),
     (45.3,"Idle","새 상태의 이름",(300,80,395,132)),
     (61,"시작점 → 대기","Entry → Idle 선이 처음 상태를 정합니다",(168,84,298,128))),
30: ("Idle 상태의 내부",
     (0,"Idle 더블 클릭","이 상태에서 보여 줄 동작을 넣는 곳"),
     (43,"Tutorial_Idle","대기 동작을 배치",(38,45,177,130)),
     (72,"Result","대기 자세를 출력",(454,43,637,122))),
31: ("상태와 전환 구별하기",
     (0,"위쪽 경로의 MyState1 클릭","한 단계 위  ·  상태 머신 그래프로",(770,131,912,161)),
     (31.3,"Idle의 테두리 → 드래그","놓은 뒤 Add State…  ·  이름은 Walk",(300,80,395,132)),
     (43,"Walk","새 걷기 상태",(620,80,725,132)),
     (61.2,"화살표 옆 아이콘","걷기 시작할 조건을 정하는 곳",(478,52,570,116))),
32: ("Walk 상태의 내부",
     (0,"Walk 더블 클릭 → Tutorial_Walk_Fwd","출력 핀을 Result에 연결",(38,45,197,132)),
     (40.8,"Details → Settings → Loop Animation","Idle, Walk 두 재생 노드 모두 확인",(38,45,197,132)),
     (66,"두 자세 준비 완료","Idle에는 대기, Walk에는 걷기")),
33: ("앞으로 가는 전환 규칙",
     (0,"Idle에서 Walk로 가는 화살표","동그란 아이콘 더블 클릭",(478,52,570,116)),
     (45.5,"Transition Rule (전환 규칙)","Can Enter Transition이 참이면 통과",(583,40,772,116)),
     (71.2,"우클릭 → flag 검색 → Get Flag","또는 My Blueprint의 Flag를 끌어 Get",(42,68,180,114)),
     (85.4,"선을 끌어 → == 검색","목록의 Equal을 고르면 == 노드",(293,58,459,130))),
34: ("비교할 값은 참",
     (0,"위쪽 입력","현재 Flag 연결",(160,68,297,101)),
     (25,"아래쪽 입력  ·  True","체크한 뒤 비교 결과 연결",(301,91,328,123)),
     (51,"Flag == True","결과가 참이면 Walk로 전환",(513,43,664,113))),
35: ("돌아갈 경로도 필요합니다",
     (0,"Flag를 끄면?","Walk에서 나가는 길이 필요"),
     (49,"Walk  →  Idle","Walk 테두리에서 Idle까지 드래그",(399,105,618,123)),
     (72,"아래쪽 아이콘","돌아가는 규칙 열기",(489,113,530,147))),
36: ("비교할 값은 거짓",
     (0,"아래쪽 입력  ·  False","이번에는 체크를 비워 둡니다",(301,91,328,123)),
     (34,"비교 기준","체크해도 Flag 자체는 그대로"),
     (63,"Flag == False","결과가 참이면 Idle로 전환",(513,43,664,113))),
37: ("첫 상태 점검",
     (0,"프리뷰의 Flag 끄기","컴파일 · 저장 후 체크 해제",(986,570,1135,603)),
     (32,"Idle","주황색으로 강조된 상태 확인",(554,317,652,372)),
     (58,"처음부터 걷는다면","Entry 연결과 프리뷰 값 확인",(326,310,652,374))),
38: ("상태와 실제 자세 대조",
     (0,"프리뷰의 Flag 켜기","선택한 인스턴스에서 체크",(985,570,1135,603)),
     (24,"Walk","강조 표시와 발을 함께 관찰",(874,317,973,372)),
     (52,"발이 움직이지 않는다면","Walk 내부의 Result 연결 확인")),
40: ("벽에 막힌 캐릭터",
     (0,"프리뷰에서는","Flag를 손으로 켜고 껐습니다"),
     (21,"게임에서는","캐릭터의 실제 속도를 보고 바꿉니다"),
     (42,"이동 키를 눌러도","벽에 막혀 있으면 실제 속도는 0"),
     (62,"Event Blueprint Update Animation","값을 갱신할 자리  ·  지금은 비어 있습니다",(497,498,840,536)),
     (82,"Try Get Pawn Owner","이 메시를 가진 폰을 찾는 노드",(497,623,801,672))),
}

ROOM_CHAPTERS = [(1,"장면과 에셋"), (9,"탁자 가져오기"), (13,"가구 배치"),
                 (21,"표면 비교"), (24,"프로젝트와 맵"), (28,"시작 레벨"), (31,"Windows 패키징")]
ANIM_CHAPTERS = [(1,"자세 선택"), (4,"애님 블루프린트 만들기"), (8,"포즈 출력"),
                 (17,"두 포즈 혼합"), (22,"걷기 여부"), (27,"상태 머신"), (33,"전환 규칙"),
                 (37,"프리뷰 확인")]

@lru_cache(None)
def font(px):
    return ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", px)


def text(im, x, y, txt, size=32, color=TEXT, limit=1150, anchor="l"):
    d = ImageDraw.Draw(im)
    while font(size).getlength(txt) > limit:
        size -= 1
    assert size >= 22, (txt, size, limit)
    f = font(size)
    l, t, r, b = d.textbbox((0, 0), txt, font=f, anchor="lt")
    dx = {"l": 0, "m": r//2, "r": r}[anchor]
    assert 0 <= x-dx and x-dx+r <= 1920 and 0 < y-b//2 and y+b//2 <= 905, (txt,x,y)
    d.text((x-dx, y-b//2), txt, font=f, fill=color, anchor="lt")


def rect(im, bounds, fill, stroke=None, width=2, radius=11):
    ImageDraw.Draw(im).rounded_rectangle(bounds, radius, fill, stroke, width)


def line(im, points, color=LINE, width=4):
    ImageDraw.Draw(im).line(points, fill=color, width=width, joint="curve")


def dot(im, x, y, radius=8, color=GOLD, border=None):
    ImageDraw.Draw(im).ellipse((x-radius,y-radius,x+radius,y+radius), color, border, 3)


def arrow(im, a, b, color=MINT, width=6):
    angle = atan2(b[1]-a[1], b[0]-a[0])
    line(im, (a, b), color, width)
    size = 11+width
    pts = [b]+[(b[0]-size*cos(angle+j), b[1]-size*sin(angle+j)) for j in (-.52,.52)]
    ImageDraw.Draw(im).polygon(pts, fill=color)


def smooth(u, a, b):
    t = min(1, max(0, (u-a)/(b-a)))
    return t*t*(3-2*t)


def focus(im, bounds, color=GOLD):
    x,y,z,w = bounds
    # Open corners keep tiny checkboxes, direction arrows and value labels readable.
    for a,s in ((x-6,1),(z+6,-1)):
        for b,t in ((y-6,1),(w+6,-1)):
            pts = [(a+s*min(42,int((z-x)*.37)+4),b),(a,b),(a,b+t*min(38,int((w-y)*.36)+4))]
            line(im,pts,INK,10)
            line(im,pts,color,6)


@lru_cache(1)
def registry():
    return json.loads(Path(__file__).with_name("sources.json").read_text(encoding="utf-8-sig"))


@lru_cache(12)
def still(key, asset):
    path=CAP/f"{key}-{asset:02d}.png"
    with path.open("rb") as fd:
        if hashlib.sha256(fd.read()).hexdigest()!=registry()[path.name]["sha256"]:
            raise ValueError(f"Unexpected companion image {path.name}")
        fd.seek(0)
        with Image.open(fd) as raw:
            return raw.convert("RGB")


# Default and custom closeups are always bounded by the native capture.
STAGE = (75,197,1254,872)


def inset(im, raw, crop=None, dest=STAGE, mark=None, scale_cap=3.2):
    x,y,z,w = dest
    l,t,r,b = crop or (0,0,*raw.size)
    assert 0<=l<r<=raw.width and 0<=t<b<=raw.height, (crop,raw.size)
    q = min((z-x)/(r-l), (w-y)/(b-t), scale_cap)
    size = round(q*(r-l)), round(q*(b-t))
    ox,oy = (x+z-size[0])//2,(y+w-size[1])//2
    im.paste(raw.resize(size, Image.Resampling.LANCZOS, box=(l,t,r,b)), (ox,oy))

    def mapped(a,b):
        return ox+round((a-l)*q),oy+round((b-t)*q)

    if mark:
        left,top,right,bottom=mark
        assert l<=left<right<=r and t<=top<bottom<=b, (mark,crop,raw.size)
        focus(im, (*mapped(left,top),*mapped(right,bottom)))
    return mapped


def header(key, n, label, movie=False):
    im = Image.new("RGB",(1920,1080),BG)
    chapters,total = (ROOM_CHAPTERS,36) if key=="2.3" else (ANIM_CHAPTERS,40)
    chapter = next(name for index,name in reversed(chapters) if index<=n)
    if movie:
        chapter="위키 프리뷰  ·  1280 × 720 원본"
    text(im,64,58,"얌얌코딩    /    UNREAL ENGINE 5     +     "+key,26,GOLD)
    text(im,1856,58,f"{chapter}     /     {n:02d}   ·   {total}",25,MUTED,anchor="r")
    text(im,64,130,label,48,limit=1770)
    if not movie:
        rect(im,(64,184,1265,885),WELL)
        rect(im,(1300,184,1856,885),CARD)
    return im


def rail(im, spec, k, compact=False):
    text(im,1338,245,spec[0],34,GOLD,484)
    line(im,((1336,302),(1819,302)),LINE,3)
    count = len(spec)-1
    spacing = 122 if compact else (171 if count==3 else 212)
    first = 359 if compact else (388 if count==3 else 420)
    y0,y1 = first, first+(count-1)*spacing
    line(im,((1359,y0),(1359,y1)),LINE,3)
    if k:
        line(im,((1359,y0),(1359,y0+k*spacing)),MINT,3)
    for j,(_,title,gloss,*_) in enumerate(spec[1:]):
        y = y0+spacing*j
        current = k==j
        live = MINT if current else MUTED
        dot(im,1359,y,21,MINT if current else CARD, MINT if j<=k else LINE)
        text(im,1359,y,str(j+1),23,INK if current else live,anchor="m")
        text(im,1399,y,title,34,live,428)
        text(im,1399,y+49,gloss,28,TEXT if current else MUTED,427)


def headings(im, before, after, k, left=357, right=968):
    for j,x,word in ((0,left,before),(1,right,after)):
        text(im,x,255,word,34,GOLD if k==j else MUTED,529,"m")


def compare(im, raw1, raw2, crop1, crop2, names, which, note):
    headings(im,*names,which)
    for i,(raw,crop) in enumerate(((raw1,crop1),(raw2,crop2))):
        x = 94+i*587
        inset(im,raw,crop,(x,328,x+551,722),scale_cap=3.7)
        if i==which:
            line(im,((x,738),(x+551,738)),GOLD,4)
    text(im,662,804,note,30,TEXT,1080,"m")


def flow(im, names, hot, y=783, title=None, connectors=None):
    m=len(names)
    gap=71
    w=(1106-gap*(m-1))//m
    if title:
        text(im,111,y-102,title,27,MUTED)
    for i,name in enumerate(names):
        start=111+i*(w+gap)
        if i:
            symbol = connectors[i-1] if connectors else "arrow"
            if symbol=="arrow":
                arrow(im,(start-gap+10,y),(start-11,y),GOLD if i==hot else LINE)
            elif symbol:
                text(im,start-gap//2,y,symbol,36,GOLD,anchor="m")
        color=MINT if i==hot else MUTED
        rect(im,(start,y-41,start+w,y+41),CARD,color if i==hot else LINE,3)
        text(im,start+w//2,y,name,33,color,w-28,"m")


# Named coordinates keep source changes and visual cues traceable by scene.
ROOM_CROPS = {
    1:(321,168,916,493), 3:(124,0,582,246), 4:(0,134,1234,772),
    6:(0,77,824,542), 7:(0,0,857,462), 8:(0,91,910,560),
    10:(0,0,1199,466), 11:(0,0,1201,447),12:(280,267,663,480),
    15:(0,0,842,426), 18:(333,169,898,479), 19:(365,167,842,425),
    20:(366,134,897,496), 24:(0,0,898,410), 25:(266,14,1816,670),
    26:(0,0,881,432),28:(0,47,980,534),29:(271,236,984,551),
    30:(0,72,700,404),31:(0,0,1010,528),32:(0,483,762,820),
}
ANIM_CROPS = {
    3:(0,86,1679,1025),5:(0,105,797,571),8:(0,0,922,767),
    9:(234,211,882,689),11:(101,532,1205,1182),16:(911,0,1600,375),
    22:(1725,79,2240,371),23:(0,268,1328,745),27:(0,0,609,321),
    37:(291,227,1199,663),38:(291,227,1199,663),
}


def folder_icon(im,x,y):
    rect(im,(x,y,x+54,y+29),GOLD,radius=5)
    rect(im,(x,y+11,x+114,y+88),"#C68F3E",radius=8)
    rect(im,(x,y+27,x+114,y+88),GOLD,radius=8)


def package(im,n,k):
    # Folder layout is an illustration. No play session, Explorer window or
    # packaged build is inferred from the editor image.
    text(im,105,241,"에디터에서 확인할 배치",30,GOLD)
    if n==35:
        inset(im,still("2.3",24),(438,136,804,499),(96,293,620,764))
    else:
        inset(im,still("2.3",36),(382,235,894,487),(94,303,632,674))
    text(im,358,802,"실행 후 같은 배치인지 비교",26,MUTED,513,"m")
    line(im,((655,233),(655,834)),LINE,3)
    text(im,708,241,"설명도   /   패키지 폴더 예시",28,MUTED)
    folder_icon(im,711,309)
    text(im,850,355,"Windows",40,GOLD)
    line(im,((765,409),(765,662),(817,662)),LINE,5)
    line(im,((765,494),(817,494)),LINE,5)
    for j,(title,detail) in enumerate((("게임.exe","실행 파일"),("게임 데이터","레벨 · 메시 · 표면 등"))):
        y=494+j*168
        on = (n==35 and not j) or (n==36 and (j or k==2)) or n==34 and k>=1
        dot(im,818,y,8,MINT if on else MUTED)
        text(im,850,y-5,title,36,MINT if on else TEXT)
        text(im,850,y+44,detail,27,MUTED)
    if n==35:
        note = ["복사한 위치에서 실행","다른 맵  →  시작 맵 설정","이전 배치  →  저장 후 재빌드"][k]
    else:
        note = "폴더 구조를 유지해 함께 복사"
    text(im,955,802,note,32,GOLD,516,"m")


def floor_shape(im,n,k):
    # Top-down editorial guides. No scene/world distances are inferred.
    ln_y=749 if n==20 else 711
    if n==18:
        line(im,((1345,800),(1814,800)),MUTED,4)
        line(im,((1345,737),(1814,737)),BLUE,2)
        for x,b in ((1443,800),(1698,769)):
            line(im,((x-54,b-132),(x-54,b-70),(x+54,b-70),(x+54,b),(x-54,b),(x-54,b-70)),TEXT,7)
            dot(im,x,737,11,BLUE,INK)
        text(im,1578,851,"설명도   /   같은 피벗 높이",24,BLUE,anchor="m")
    else:
        x=1578
        dot(im,x,ln_y,51,"#805D37",GOLD)
        for i in (-1,1):
            px = x+i*(129 if n==20 or i<0 else (76 if k==0 else 147))
            rect(im,(px-36,ln_y-42,px+36,ln_y+42),INK,MUTED,4)
            line(im,((px+i*36,ln_y-44),(px+i*36,ln_y+44)),TEXT,9)
        if n==19 and k:
            arrow(im,(1644,648),(1775,648),MINT)
        if n==20:
            for i in (-1,1):
                arrow(im,(1578+i*61,ln_y),(1578+i*126,ln_y),MINT)
        text(im,1578,833,"위에서 본 간격  ·  설명도",24,MUTED,anchor="m")


def room_scene(im,n,k,raw,mark):
    get = lambda asset:still("2.3",asset)
    crop=ROOM_CROPS.get(n)
    if n==1:
        inset(im,raw,crop,(77,200,1254,735))
        text(im,665,797,"에디터에서 본 가구 배치",31,GOLD,anchor="m")
    elif n==3 and k:
        inset(im,raw,crop,(100,209,1225,557))
        flow(im,["창  ·  Window","Fab"],1,739,"UE 5.8  /  메뉴 경로 설명도")
    elif n==9 and k:
        inset(im,raw,(1370,811,2040,1121),mark=mark)
    elif n==13:
        compare(im,raw,get(18),(249,278,689,506),(365,229,821,458),
                ("더블 클릭  ·  미리 보기","드래그  ·  레벨에 배치"),k,
                "레벨에 놓으면 아웃라이너에 Table이 생깁니다")
    elif n==15 and k:
        compare(im,raw,get(19),(488,1,719,219),(420,198,806,422),
                ("콘텐츠 브라우저","레벨에 배치"),1,"하나의 메시를 양쪽에 한 번씩 배치")
    elif n==16 and k==2:
        p=inset(im,raw,(394,202,877,453),(103,215,1224,756))
        x,y=p(716,359)
        # A projected ellipse indicates the horizontal rotation plane. It is
        # an illustration, not a recording of the editor's rotation widget.
        arc=[(x+round(158*cos(a*pi/100)),y+round(48*sin(a*pi/100)))
             for a in range(-32,123)]
        line(im,arc,INK,11)
        line(im,arc,BLUE,6)
        arrow(im,arc[-8],arc[-1],BLUE,6)
        text(im,665,821,"회전 방향 설명도  ·  바닥과 나란하게",30,BLUE,anchor="m")
    elif n==17:
        area=(401,198,822,427)
        compare(im,get(19),raw,area,area,("회전 전   ·   Z  -90°","회전 후   ·   Z  -45°"),1,
                "Chair_B의 회전만 변경    /    왼쪽 Chair_A는 그대로")
        for i,src in enumerate((get(19),raw)):
            x=220+i*587
            inset(im,src,(1074,386,1215,416),(x,664,x+298,728))
    elif n in (18,19,20):
        p=inset(im,raw,crop)
        if n==19 and k:
            start=p(693,308)
            end=p(793,308)
            line(im,(start,end),INK,11)
            arrow(im,start,end,GOLD,7)
        floor_shape(im,n,k)
    elif n==21 and k==1:
        inset(im,raw,(909,438,1279,685),mark=mark)
    elif n in (21,22,23):
        if n==21:
            inset(im,raw,(377,193,850,464),mark=mark)
        else:
            area=(416,239,776,440)
            compare(im,get(n+3),raw,area,area,
                    ("호두나무","구리") if n==22 else ("구리","참나무"),1,
                    "같은 위치  ·  같은 메시  ·  머티리얼만 변경")
    elif n==27 and k==1:
        demo=get(18)
        inset(im,demo,(817,390,1279,641),(89,255,1243,797),(1161,519,1189,549))
        text(im,665,833,"찾아보기 위치 예시  ·  연습용 탁자 액터",27,GOLD,anchor="m")
    elif n==30:
        inset(im,raw,crop,(96,206,1228,628),mark)
        flow(im,["Editor  ·  MainWorld","Game  ·  MainMenu"],k-1,790,"서로 다른 시작 맵을 지정하는 예시",[""])
    elif n==31:
        inset(im,raw,crop,(94,202,1228,676),mark)
        flow(im,["실행 프로그램","게임 데이터","패키지 폴더"],k,789,connectors=["+","arrow"])
    elif (n==32 and k==2) or n==33:
        demo=get(36)
        if n==33 and k==2:
            inset(im,demo,(0,489,780,720),(96,200,1221,687),(134,690,236,717))
            flow(im,["출력 로그","첫 오류 확인"],1,754)
        else:
            inset(im,demo,(39,0,764,172),(95,240,1234,573),
                  (326,1,393,23) if k else (58,0,98,24))
            flow(im,["Platforms","Windows","SDK 확인" if n==32 else "Package Project"],
                 2 if k else -1,752,"툴바 메뉴 경로  ·  설명도")
    elif n>=34:
        if (n==34 and k==0) or (n==36 and k<2):
            inset(im,raw,(0,70,935,526),(90,203,1239,735),
                  (55,347,149,393) if n==36 and k else None)
            text(im,666,809,"비교 기준  ·  에디터 화면",30,GOLD,anchor="m")
        else:
            package(im,n,k)
    else:
        inset(im,raw,crop,mark=mark)

def anim_scene(im,n,k,raw,mark):
    get = lambda asset:still("5.4",asset)
    crop = ANIM_CROPS.get(n)
    if n==2:
        text(im,111,264,"시퀀서의 클립 위치  ·  설명도",30,GOLD)
        text(im,111,356,"걷기를 시작할 순간",44,TEXT)
        text(im,111,425,"타임라인에 미리 지정합니다",32,MUTED)
        inset(im,get(37),(115,61,410,415),(858,197,1174,533))
        line(im,((115,622),(1200,622)),LINE,6)
        for x in range(115,1201,98):
            line(im,((x,604),(x,637)),MUTED,2)
        rect(im,(506,563,977,619),"#25544E",MINT,3)
        text(im,741,592,"걷기 클립",28,MINT,anchor="m")
        line(im,((506,544),(506,665)),GOLD)
        text(im,506,689,"첫발",27,GOLD,anchor="m")
        text(im,111,787,"플레이어의 입력" if k else "시작 시각",32,TEXT)
        text(im,506,787,"언제 누를까?" if k else "클립의 시작점",36,MINT)
    elif n==4:
        inset(im,raw,None,(87,246,1243,584),mark)
        flow(im,["자동 재생 끄기","미리 보기 정지","Mesh 설정"],k,753)
    elif n==5 and k==2:
        inset(im,get(3),mark=(23,146,383,202))
    elif n==6 and k:
        p=inset(im,get(5),(15,207,490,528),(81,221,1248,779))
        if k==1:
            text(im,665,833,"프리뷰에 보이는 몸  ·  TutorialTPP",30,GOLD,anchor="m")
        else:
            for pts,name in ((((156,263),(193,264),(229,264)),"팔꿈치"),
                             (((267,331),(266,394),(264,445)),"무릎")):
                path=[p(x,y) for x,y in pts]
                line(im,path,INK,10)
                line(im,path,MINT,5)
                for a,b in path:
                    dot(im,a,b,8,MINT,INK)
                x,y=path[1]
                tx=x-151 if name=="팔꿈치" else x+151
                ty=y+74 if name=="팔꿈치" else y
                line(im,((x,y),(tx,ty)),INK,5)
                rect(im,(tx-63,ty-27,tx+63,ty+27),INK)
                text(im,tx,ty,name,28,MINT,anchor="m")
            text(im,665,833,"뼈의 연결 예시  ·  설명도",30,GOLD,anchor="m")
    elif n==7:
        inset(im,get(3),(12,372,404,533),(100,284,772,677),(29,463,280,499) if not k else None)
        inset(im,raw,None,(890,256,1217,736),None,2.7)
        arrow(im,(765,482),(878,482),GOLD)
        text(im,430,790,"부모 클래스  ·  AnimInstance",30,MUTED,anchor="m")
        text(im,1040,790,"MyTPP_BP1",33,MINT,anchor="m")
    elif n==8 and k==2:
        inset(im,get(5),(475,115,946,223),mark=(709,124,898,158))
    elif n==9 and k<2:
        compare(im,get(36),get(37),(92,66,416,453),(92,66,416,453),
                ("대기 중 한 순간","걷는 중 한 순간"),1,"양발의 위치와 무릎 각도를 비교해 보세요")
    elif n==11 and k==0:
        inset(im,get(5),(1580,535,1972,686),(102,206,1228,469),(1777,585,1938,626))
        inset(im,raw,(0,791,1310,1188),(90,498,1230,862),(288,949,411,1152))
    elif n==12 and k:
        inset(im,get(15),(0,0,241,144),(104,227,1229,593),(181,72,208,107))
        flow(im,["걷기 시퀀스","지금의 포즈","다음 포즈"],k,748)
    elif n==14:
        if k<2:
            inset(im,raw,mark=(11,65,44,107) if k else mark)
        else:
            inset(im,get(54),(296,332,991,706),mark=(324,566,485,595))
    elif n==15 and k==2:
        inset(im,raw,None,(89,204,1225,720))
        text(im,667,807,"재생 노드의 디테일에서 Loop Animation 켜기",31,GOLD,anchor="m")
    elif n==16 and k==0:
        inset(im,raw,mark=mark)
    elif n==22 and k==0:
        inset(im,raw,(0,833,584,1161),mark=(10,1056,553,1095))
    elif n in (25,26):
        if n==25 and k==0:
            inset(im,get(37),(1719,521,2238,845),mark=(1727,609,1960,659))
        elif n==26 and k==1:
            text(im,120,242,"걷기에서 대기로  ·  전환 시간 설명도",30,GOLD)
            inset(im,get(37),(164,193,358,405),(117,305,429,570))
            inset(im,get(36),(164,193,358,405),(895,305,1207,570))
            arrow(im,(432,432),(888,432),MINT,6)
            text(im,660,368,"Flag 끄기",36,MINT,anchor="m")
            text(im,660,493,"무릎이 펴지는 순간",29,TEXT,anchor="m")
            for i,(label,finish) in enumerate((("0초",490),("0.3초",966))):
                y=635+113*i
                text(im,151,y,label,34,GOLD)
                line(im,((314,y),(490,y)),MUTED,18)
                line(im,((finish,y),(1150,y)),MINT,18)
                if i:
                    line(im,((490,y),(finish,y)),BLUE,18)
                    text(im,721,y+53,"두 포즈를 섞는 구간",26,BLUE,anchor="m")
                else:
                    text(im,543,y-44,"즉시 전환",26,MINT)
                line(im,((490,y-24),(490,y+25)),GOLD,4)
                dot(im,finish,y,10,TEXT)
        elif n==26 and k==2:
            inset(im,get(36),(641,87,1357,506),mark=(966,309,1201,406))
        else:
            compare(im,get(36),get(37),(96,65,425,459),(96,65,425,459),
                    ("Flag 끄기  ·  대기","Flag 켜기  ·  걷기"),int(n==25),
                    "프리뷰 정지 화면  ·  자세 비교")
    elif n==27 and k<2:
        text(im,110,271,"점프가 있는 캐릭터의 경로 예시  ·  설명도",29,MUTED)
        flow(im,["점프","착지 확인","걷기"],1,500)
        text(im,664,691,"공중에서 걸어도 될까요?",43,GOLD,anchor="m")
    elif n==29 and k==0:
        inset(im,get(40),(493,0,975,256),mark=(650,42,832,160))
    elif n==32 and k==2:
        for i,(idx,name) in enumerate(((45,"Idle"),(48,"Walk"))):
            top=217+i*331
            text(im,122,top+21,name,31,GOLD)
            inset(im,get(idx),None,(106,top+51,1220,top+324))
    elif n==33 and k==0:
        inset(im,get(46),mark=(481,48,536,109))
    elif n in (34,36):
        inset(im,raw,None,(78,206,1249,587),mark)
        truth = n==34
        condition = "True" if truth else "False"
        flow(im,["Flag == "+condition, "결과  ·  참", "Walk로 이동" if truth else "Idle로 이동"],
             k,767,"조건이 맞는 예시   /   Flag가 "+("참" if truth else "거짓")+"일 때")
    elif n==35 and k==0:
        inset(im,get(46),None,(75,213,1250,672),(619,78,724,128))
        text(im,663,764,"현재는 Walk에 들어가는 경로만 있습니다",33,GOLD,anchor="m")
    elif n in (37,38) and k==1:
        inset(im,raw,(0,127,979,444),mark=mark)
    elif n==38 and k==2:
        inset(im,get(48),mark=(188,73,498,136))
    elif n==40:
        if k<2:
            inset(im,get(36),(100,60,435,429),(79,210,530,625))
            arrow(im,(493,407),(728,407),GOLD,9)
            text(im,612,348,"이동 입력",31,GOLD,anchor="m")
            rect(im,(751,230,791,592),MUTED,radius=1)
            for y in range(237,590,34):
                line(im,((756,y+13),(784,y-1)),INK,4)
            text(im,912,350,"벽에 막힘",34,MUTED)
            text(im,912,447,"속도 0",49,MINT)
        else:
            inset(im,raw,None,(103,214,1225,609))
        flow(im,["이동 키 입력","벽에 막힘","실제 속도 0"],min(2,k+1),793,
             "게임 상황 예시  ·  이동 속도로 걷기 여부 판단")
    else:
        inset(im,raw,crop,mark=mark)


def wire(im,a,b,q,color,tangent=.5):
    # Horizontal tangents for Blueprint spline links. An indicator traces the
    # direction of pose or Boolean flow without covering either pin.
    def point(u):
        x=a[0]+(b[0]-a[0])*(3*tangent*u*(1-u)*(1-2*u)+u*u*(3-2*u))
        y=a[1]+(b[1]-a[1])*u*u*(3-2*u)
        return round(x),round(y)
    if q<=0:
        return
    path=[point(q*i/40) for i in range(41)]
    line(im,path,INK,9)
    line(im,path,color,5)
    dot(im,*path[-1],9,color,INK)


def wire_positions(raw):
    w,h=raw.size
    l,t,r,b=STAGE
    q=min((r-l)/w,(b-t)/h,3.2)
    ox=(l+r-round(w*q))//2
    oy=(t+b-round(h*q))//2
    return lambda x,y:(ox+round(x*q),oy+round(y*q))


def animated(im, n, k, u, raw):
    coord = wire_positions(raw)
    if n==13:
        wire(im,coord(206,92),coord(312,151),smooth(u,.08,.36),GOLD)
    elif n==17:
        wire(im,coord(183,106),coord(520,155),smooth(u,.55,.79),GOLD)
    elif n==19:
        if k==2:
            text(im,665,237,"정상 연결  ·  참일 때 걷기, 거짓일 때 대기",29,GOLD,anchor="m")
        wire(im,coord(238,210),coord(352,211),smooth(u,.06,.24),GOLD)
        wire(im,coord(225,427),coord(351,263),smooth(u,.28,.50),MINT)
    elif n==21:
        wire(im,coord(679,117),coord(887,182),smooth(u,.07,.31),GOLD)
    elif n==24:
        if k==1:
            wire(im,coord(182,106),coord(481,117),smooth(u,.43,.57),TEXT)
            wire(im,coord(165,255),coord(481,149),smooth(u,.50,.63),TEXT)
        else:
            wire(im,coord(330,407),coord(480,252),smooth(u,.07,.30),RED,.69)
    elif n==28:
        if k<2:
            wire(im,coord(809,131),coord(985,492),smooth(u,.11,.36),GOLD,1.0)
    elif n in (30,32) and (n==30 or k<2):
        wire(im,coord(177 if n==30 else 186,102),coord(469,87),
             smooth(u,.53,.81) if n==30 else smooth(u,.03,.31),GOLD)
    elif n==20:
        # This schematic shows transition duration, not measured weights.
        text(im,1578,717,"대기에서 걷기로  ·  설명도",25,MUTED,anchor="m")
        pos=1353+round(445*smooth(u,.56,.85))
        line(im,((1353,778),(1798,778)),BLUE,15)
        if pos>1353:
            line(im,((1353,778),(pos,778)),MINT,15)
        dot(im,pos,778,12,TEXT,INK)
        text(im,1352,833,"0초",25,MUTED)
        text(im,1799,833,"1초",25,MINT,anchor="r")


def motion_state(raw):
    # Native image evidence rather than narration progress. The checkbox on
    # the *lower* right is Edit Selected Instance, the top one is the default.
    checked=raw.crop((1104,578,1120,593)).getextrema()[2][1]>130
    idle=raw.getpixel((560,325))[0]>88
    walk=raw.getpixel((882,325))[0]>88
    state=0 if not idle and not walk else 2 if checked and not idle else 4 if not checked and not walk else 1 if checked else 3
    return checked,state


@lru_cache(10)
def movie_plate(n,label,checked,state):
    im=header("5.4",n,label,True)
    rect(im,(1370,181,1856,901),CARD)
    text(im,1404,241,"상태 전환  ·  설명도",32,GOLD)
    line(im,((1404,290),(1822,290)),LINE,3)
    text(im,1405,345,"프리뷰의 Flag",28,MUTED)
    rect(im,(1705,320,1746,361),INK,MINT if checked else MUTED,3,5)
    if checked:
        line(im,((1712,340),(1723,352),(1741,329)),MINT,5)
    text(im,1819,343,"참" if checked else "거짓",30,MINT if checked else TEXT,anchor="r")
    for name,x,on in (("Idle",1487,state==4),("Walk",1739,state==2)):
        rect(im,(x-78,465,x+78,554),"#3A3522" if on else INK,GOLD if on else LINE,3)
        text(im,x,508,name,40,GOLD if on else MUTED,anchor="m")
    arrow(im,(1577,491),(1648,491),GOLD if state==1 else MUTED,5)
    arrow(im,(1648,531),(1577,531),GOLD if state==3 else MUTED,5)
    title=("프리뷰 준비","걷기로 전환","걷기","대기로 전환","대기")[state]
    text(im,1612,639,title,45,MINT,anchor="m")
    text(im,1612,709,"주황색 강조를 따라가세요" if n==1 else "돌아갈 때는 아래 화살표",27,TEXT,anchor="m")
    line(im,((1404,769),(1822,769)),LINE,3)
    text(im,1405,821,"처음",24,MUTED)
    text(im,1820,821,"끝",24,MUTED,anchor="r")
    return im


def movie(n,scene,u,src):
    if src.size!=(1280,720):
        raise ValueError("Expected the native 1280×720 preview reference")
    checked,state=motion_state(src)
    im=movie_plate(n,scene["label"],checked,state).copy()
    im.paste(src,(64,181))
    if state:
        for a,b in ((4,556),(2,876)):
            if state==a:
                focus(im,(64+b,181+318,64+b+95,181+371))
        if state in (1,3):
            y=181+(321 if state==1 else 368)
            focus(im,(810,y-19,845,y+18),MINT)
    focus(im,(1055,755,1195,778),MINT)
    total=max(1,scene.get("_total",462)-1)
    u=min(1,max(0,scene.get("_frame",round(u*total))/total))
    px=1405+round(414*u)
    line(im,((1405,867),(1819,867)),LINE,7)
    line(im,((1405,867),(px,867)),GOLD,7)
    dot(im,px,867,10,GOLD)
    return im


ANIMATED = (13,17,19,20,21,24,28,30,32)


def steps(key,n,scene):
    if key=="5.4" and n in (1,39):
        return 60
    if key=="5.4" and n in ANIMATED:
        return 6
    return 1


# Keep at most the latest phase. Returned frames are always owned by the caller
# so burning subtitles into a frame cannot alter a future clean hold.
_LAST = {}


def render(key,n,scene,u,src,base=None):
    if key=="5.4" and n in (1,39):
        return movie(n,scene,u,src)
    data=ROOM if key=="2.3" else ANIM
    cue=data[n]
    k=max(i for i,beat in enumerate(cue[1:]) if u*100>=beat[0])
    row=cue[k+1]
    ident=(key,n,k,scene["label"],scene["asset"],src.size)
    if ident not in _LAST:
        im=header(key,n,scene["label"])
        compact=n in ((18,19,20) if key=="2.3" else (20,))
        rail(im,cue,k,compact)
        mark=row[3] if len(row)>3 else None
        draw=room_scene if key=="2.3" else anim_scene
        draw(im,n,k,src,mark)
        _LAST.clear()
        _LAST[ident]=im
    result=_LAST[ident].copy()
    if key=="5.4" and n in ANIMATED:
        animated(result,n,k,u,src)
    return result
