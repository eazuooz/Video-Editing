"""Chapter 7. Cues use fractions of the spoken scene and source image coordinates.

Rectangles in thousandths of each image dimension, from top left to bottom right.
The full capture stays visible during inspection. The matching inset changes with
the instruction, except where the focus is a spatial relationship or a test.
"""
from functools import lru_cache
from math import cos, sin, atan2
from PIL import Image, ImageDraw
from pathlib import Path

CAP = Path('D:/YamyamProduction/ue5-wiki/v1/captures')
bg, card, ivory, muted = '#0D1318', '#172029', '#F4F7F5', '#ADC0CC'
yellow, mint, cool, red = '#FFD65D', '#69E6C0', '#80CBFE', '#FF786E'
ink, well, edge = '#101926', '#10181F', '#344953'

# Focus title, then (start %, field, interpretation, region).
# Numbered chapter/scene keys deliberately do not depend on the asset index.
LESSONS = {
'7.1': {
2: ('새 프로젝트', (0,'새 프로젝트','프로젝트 브라우저의 템플릿 목록',225,9,690,390),(66,'게임(Games)','게임용 템플릿 열기',12,9,220,129),(86,'Third Person','초록색 타일 선택',457,9,531,195)),
3: ('My3rdPerson', (0,'Blueprint','C++ 대신 블루프린트로 시작',805,660,906,708),(13,'Project Name','My3rdPerson 입력  →  Create',798,850,994,890),(27,'Play','캐릭터 뒤에서 장애물 확인',187,285,814,549),(60,'StarterContent 우클릭  →  Migrate(이주)','1장 프로젝트에서 이 프로젝트의 Content 폴더로 옮기기',20,127,152,150)),
4: ('무엇이 이동했을까?',(0,'이동 키','초록 원판 위에서 출발',180,510,805,737),(36,'발과 원판','앞으로 가면 가장자리가 뒤로 멀어짐',330,650,690,805),(61,'마우스만 돌리기','선 자리는 그대로, 보는 방향만 바뀜',435,365,565,735)),
5: ('Character Movement',(0,'Character Movement','BP_ThirdPersonCharacter  →  Components',26,438,226,476),(22,'Max Walk Speed','걸을 때의 속도 상한',23,416,229,513),(54,'600 cm/s','이 예제에서는 초당 6 m',410,414,605,516)),
6: ('속도와 높이',(0,'Jump Z Velocity','발이 땅을 떠나는 순간',19,408,223,462),(52,'500 cm/s','위쪽 초기 속도',403,407,578,461)),
8: ('새 지형 열기',(0,'File  →  New Level','플레이를 멈추고 시작',45,2,76,35),(36,'New Level 창  →  Open World','타일을 고르고 Create',45,2,76,35),(57,'장애물 대신 산 능선','Open World로 만든 새 레벨',246,215,715,343)),
9: ('아웃라이너 비교',(0,'Landscape · PlayerStart','편집 중인 레벨의 지형과 출발점',78,510,169,575),(38,'플레이(Play)','누르기 전 목록에는 캐릭터가 없음',371,79,403,128),(69,'실행 중 Outliner','BP_ThirdPersonCharacter 행이 새로 생김',5,225,228,642)),
10: ('평지로 이동',(0,'World Partition 지도','안 보이면 Window → World Partition → World Partition Editor',785,440,948,680),(60,'MyMap1','저장 아이콘  →  이름 입력  →  Save',7,78,36,126)),
11: ('위쪽 재질 칸 사용',(0,'목록 맨 위의 Landscape  →  Landscape Material','하나만 골라도 모든 구획에 적용',414,332,787,554),(47,'M_Ground_Grass','StarterContent  →  Materials 폴더',190,122,267,324),(69,'Landscape Hole Material','아래 칸은 그대로 두기',414,637,787,871)),
12: ('바닥에 입체감 더하기',(0,'평평한 바닥','잔디 위에 세울 관목 메시',253,191,456,805),(33,'SM_Bush','StarterContent  →  Props 폴더',353,48,428,250),(62,'없다면 Add 메뉴','Add Feature or Content Pack 또는 Fab',84,88,299,205)),
13: ('땅에 닿는 부분',(0,'한 그루 먼저 배치','줄기 아래쪽과 지면의 경계',419,367,556,536),(47,'위치와 크기 조절','뜬 뿌리와 묻힌 잎 확인',437,462,517,543)),
14: ('Foliage 모드',(0,'Selection Mode  →  Foliage','툴바의 모드 목록에서 바꾸기',88,85,191,126),(20,'SM_Bush','Content Browser에서 끌 스태틱 메시',353,48,428,250),(37,'폴리지 목록','Foliage 패널을 아래로 내려 이 메시를 놓기',5,150,232,698),(52,'Mesh','SM_Bush 이름 확인',481,195,751,278)),
15: ('배치 간격 정하기',(0,'Density','같은 넓이에 심을 목표 수',22,158,588,218),(34,'Radius','두 관목 사이의 최소 간격',22,281,588,339)),
16: ('관목마다 키 바꾸기',(0,'Uniform','세 축을 같은 비율로 조절',23,460,588,521),(51,'Min 0.62   /   Max 1.25','이 예제에서 쓴 크기 범위',402,235,765,332)),
17: ('작은 구역부터 칠하기',(0,'Paint','Foliage 패널의 칠하기 도구',7,258,50,322),(12,'관목 아이콘의 체크','패널을 아래로 내려 메시 목록에서 켜기',5,655,232,698),(28,'Brush Size','1000 이상으로 입력  ·  화면은 바꾸기 전 값',9,461,165,495),(62,'Paint Density','0.01부터 입력  ·  짧게 한 번만 칠하기',9,499,165,535)),
18: ('위에서 본 길',(0,'길 양옆에만 칠하기','걸어갈 가운데 공간 남기기',265,333,727,682),(45,'Erase Density  0','Foliage 패널  →  Brush Options',9,535,165,571),(69,'누른 채 드래그','Shift를 누르고 길을 따라 지우기',395,375,560,646)),
19: ('걸으며 확인할 것',(0,'SM_Rock','관목처럼 폴리지에 더해 심은 바위',258,358,383,627),(34,'바위와 관목','시야를 가리는 물체 찾기',258,358,383,627),(60,'다음 목적지','길의 끝까지 보이는지 확인',388,313,625,599)),
20: ('World Settings',(0,'Window  →  World Settings','GameMode Override가 있는 창 열기',122,2,160,33),(32,'GameMode Override','지금 값은 BP_ThirdPersonGameMode',16,208,516,266),(48,'캐릭터를 정하는 Default Pawn Class','지금 값은 BP_ThirdPersonCharacter',28,330,516,394)),
21: ('게임 모드 복제본',(0,'BP_ThirdPersonGameMode 우클릭  →  Duplicate','ThirdPerson/Blueprints',246,785,694,900),(23,'모드 복제본을 레벨에 지정','World Settings  →  GameMode Override',16,208,516,266),(42,'Default Pawn Class','복제본을 열어 None으로 변경',23,498,549,572),(71,'컨트롤러는 그대로','None이면 Play해도 캐릭터가 생기지 않음',23,300,685,366)),
22: ('고정 시점 만들기',(0,'CameraActor','길 입구 쪽을 바라보도록 회전',477,390,531,447),(58,'미리 보기','오른쪽 아래에서 구도 확인',542,451,713,630)),
23: ('첫 플레이어의 시점',(0,'Auto Activate for Player','자동으로 사용할 카메라 지정',19,289,405,412),(24,'Player 0','목록에서 첫 플레이어 선택',409,292,593,404),(48,'플레이하면 방금 보던 구도','조종할 캐릭터는 아직 없음',542,451,713,630)),
24: ('출발점은 한 곳으로',(0,'PlayerStart 검색','기존 출발점이 있으면 이동',79,569,170,600),(59,'노란 캡슐 아래쪽','지면이나 바위에 묻히지 않게',455,415,507,500)),
25: ('두 위치의 역할',(0,'CameraActor','방향을 돌리면 구도가 바뀜',333,306,381,360),(61,'PlayerStart','옮기면 생성 위치가 바뀜',507,348,548,451)),
26: ('캐릭터 생성 복원',(0,'Default Pawn Class','BP_ThirdPersonCharacter 지정',415,475,642,557),(39,'Play 옆 점 세 개  →  Default Player Start','플레이 시작 위치',466,82,486,130),(73,'아까 캡슐이 있던 곳','실행하면 여기에 캐릭터 생성',458,340,507,497)),
27: ('출발점만 바꾸는 실험',(0,'이동 전','청록색 원 안에서 시작',319,411,593,772),(37,'플레이어 스타트만 이동','Play를 멈추고 나무 옆으로',298,6,558,260),(62,'다시 실행','같은 캐릭터가 나무 옆에서 시작',298,6,558,260)),
28: ('외형과 생성 규칙',(0,'Skeletal Mesh Asset','화면의 캐릭터는 퀸',19,334,745,520),(51,'다른 프로젝트에서','게임 모드의 기본 폰도 확인',28,330,516,394)),
29: ('생성과 조작 구분',(0,'BP_ThirdPersonCharacter','캐릭터의 이벤트 그래프 열기',355,179,678,225),(43,'Movement Input','이동 입력이 Move에 연결됐는지',638,342,806,509)),
30: ('잔디 재질 이주',(0,'M_Ground_Grass','StarterContent  →  Materials 폴더',190,122,267,324),(18,'머티리얼 우클릭  →  Asset Actions  →  Migrate','이주',190,122,267,324),(48,'연결된 텍스처 확인','재질에 이어진 텍스처가 목록에 있는지',466,192,636,582),(73,'새 프로젝트의 Content 폴더','이 폴더와 이름이 같은 폴더 선택',16,111,76,134)),
31: ('캐릭터가 나타나는 과정',(0,'게임 모드','무엇을 만들까?',30,475,642,557),(38,'플레이어 스타트','어디에서 시작할까?',458,340,507,497),(65,'카메라','어디서 바라볼까?',542,451,713,630)),
32: ('따라가는 시점으로',(0,'Player 0  →  Disabled','Auto Activate for Player 값 바꾸기',21,278,587,400),(38,'길 앞에 빈자리 확보','저장한 뒤 구를 놓을 위치 확인',400,256,508,411)),
},
'7.2': {
2: ('Add  →  Shapes  →  Sphere',(0,'지난 시간의 레벨','캐릭터 주변의 빈 자리',437,347,539,517),(41,'추가(+) 아이콘  →  Shapes  →  Sphere','툴바에서 선택',223,78,261,139),(65,'Location','X 0  ·  Y 1500',22,314,738,407),(79,'Location  Z 100','구와 바닥 사이에 틈 남기기',734,310,903,408)),
3: ('물리 적용 전',(0,'Simulate Physics','체크 해제 상태 확인',20,488,473,702),(53,'위치 유지','이동 명령도 없는 상태',411,501,467,714)),
4: ('Mobility',(0,'구 선택','플레이를 멈추고 디테일 열기',19,496,245,669),(38,'Movable','실행 중 위치 변경 허용',591,516,706,691)),
5: ('두 체크 상자',(0,'Simulate Physics','물리 시뮬레이션 켜기',21,155,440,187),(30,'Enable Gravity','중력 적용도 확인',21,337,440,371)),
6: ('바닥이 눈에 보인다면?',(0,'구와 그림자','공중에 떠 있는 구',551,138,727,415),(38,'바닥의 경계','어디에서 멈출지 판정할 기준',751,647,957,786)),
7: ('Collision Presets',(0,'Collision Presets  →  PhysicsActor','물리로 움직이는 구',26,346,857,378),(57,'Object Responses  →  Block','구 쪽 설정 화면  ·  바닥 쪽도 같은지 확인',58,714,857,746)),
8: ('접촉 위치 확인',(0,'Play','구가 바닥까지 떨어지는지 확인',546,489,722,771),(26,'바닥과 닿는 점','중심은 반지름만큼 위에 위치',546,489,722,771),(42,'플레이어 방향','추적하려면 별도의 힘이 필요',258,380,405,865)),
9: ('추적에 필요한 값',(0,'공이 멈춘 자리','플레이를 멈추고 확인',566,431,748,778),(35,'캐릭터 쪽으로 밀기','중력은 그대로 유지',566,431,748,778),(58,'어느 방향으로?','구의 위치와 플레이어 위치가 필요',270,339,394,868)),
10: ('구의 위치 읽기',(0,'블루프린트 아이콘  →  Open Level Blueprint','툴바에서 선택',266,78,302,139),(17,'Outliner의 Sphere  →  그래프로 드래그','구 참조 노드',78,488,344,742),(44,'Get Actor Location','Sphere 핀에서 끌어 검색',543,242,843,453),(70,'Return Value','노란 핀에서 구의 현재 위치',670,455,842,648)),
11: ('목표의 위치 읽기',(0,'Get Player Character','Player Index 0',51,110,429,304),(54,'Get Actor Location','캐릭터를 위쪽 노드에 연결',544,107,848,327)),
12: ('변위 벡터',(0,'도착점  －  출발점','구에서 플레이어를 향하는 방향',722,246,859,477),(60,'위쪽 입력','플레이어 위치',727,256,784,331),(81,'아래쪽 입력','구의 위치',727,339,784,406)),
13: ('거리와 힘의 관계',(0,'플레이어 위치 － 구 위치','거리가 멀수록 긴 벡터',550,238,656,396),(47,'X · Y · Z  모두 × 10','방향을 유지하며 크기 조절',741,305,909,428)),
14: ('같은 이름의 노드 구별',(0,'그래프 우클릭  →  add force 검색','Context Sensitive 체크 해제',105,129,652,346),(25,'같은 이름의 Add Force가 여럿','Character Movement 쪽은 캐릭터용',105,129,652,346),(63,'Physics  →  Add Force','Target is Primitive Component',105,129,652,346)),
15: ('파란색 참조 선',(0,'Static Mesh Component','구에서 메시 컴포넌트 꺼내기',298,496,554,656),(52,'Add Force  →  Target','힘을 받을 컴포넌트 연결',718,342,796,454)),
16: ('매 프레임 다시 계산',(0,'Force','노란 곱셈 결과 연결',785,268,844,326),(26,'Event Tick','그래프에 기본으로 있는 노드  ·  흰 선을 Add Force 실행 핀에',790,153,834,224),(54,'위치 다시 읽기','목표가 움직이면 방향도 변경',234,385,375,902)),
17: ('움직이던 공의 관성',(0,'Compile  →  Play','공이 가까이 올 때까지 지켜보기',171,235,307,824),(36,'미는 방향만 바로 변경','설명도  ·  옆으로 비켰을 때',171,235,307,824),(51,'경로는 천천히 휘어짐','직각으로 꺾이지 않음',363,368,575,744),(73,'남아 있는 속도','굴러오던 방향으로 계속 가려는 성질',363,368,575,744)),
18: ('이동과 회전 구분',(0,'Linear Damping','조금씩 높이면 이동 속도가 더 빨리 감소',19,246,865,280),(57,'Angular Damping','회전 감쇠는 그대로 두기',19,292,865,325)),
19: ('원인 분리 실험',(0,'연결 전후 비교','그림의 흰 실행선만 분리',772,154,833,223),(46,'중력은 유지','낙하는 계속되고 추적은 멈추는지',790,262,847,322)),
21: ('플레이어 충돌 준비',(0,'Pawn 응답  →  Block','Object Responses의 Pawn 행',54,796,825,828),(44,'Simulation Generates Hit Events','체크된 상태로 두기',18,663,460,740)),
},
'7.3': {
2: ('두 가지 실험',(0,'빨간 구','숨긴 뒤에도 길이 막힐까?',329,476,431,651),(52,'초록 원뿔','통과할 때만 숨길 수 있을까?',623,401,763,686)),
# 3 to 8, 10, 11, 15 to 17 and 22 are drawn by walk_frames.GRAPH73, which also
# holds their marks. The regions here belong to the wiki capture of the scene.
3: ('선택한 구의 이벤트',(0,'Collision Presets  →  PhysicsActor','플레이어(Pawn)를 Block',26,342,848,383),(17.2,'Simulation Generates Hit Events','체크해서 켜 두기',26,136,788,173),(44.2,'Sphere 선택  →  레벨 블루프린트','그래프 빈 곳에서 우클릭',76,137,507,205),(80.9,'On Actor Hit','Sphere에 붙은 이벤트',76,137,507,205)),
4: ('충돌한 상대 구별',(0,'Hit이 오자마자 숨긴다면?','아직 공중에 있는 구',32,93,217,167),(30,'바닥에 먼저 닿음','이때도 On Actor Hit 발생',32,93,217,167),(77.5,'누구와 부딪혔는지','숨기기 전에 Other Actor 확인',117,289,210,363)),
5: ('파란 핀 두 개',(0,'Self Actor','이 이벤트의 주인인 구',282,346,492,451),(36,'Other Actor','구와 방금 부딪힌 상대',271,452,492,562)),
6: ('같은 액터인지 비교',(0,'Other Actor에서 선 끌기','빈 곳에 놓고  =  검색  →  ==',90,271,160,346),(38.5,'Get Player Character','Return Value  →  == 아래쪽 입력',23,644,214,811),(69.5,'같으면 참','비교 결과를 빨간 핀으로 전달',344,559,451,700)),
7: ('Set Actor Hidden in Game',(0,'Set Actor Hidden in Game','그래프 우클릭  →  hidden 검색',622,397,733,486),(39.9,'New Hidden','숨길지 묻는 칸',620,503,761,618),(74.7,'New Hidden 체크','체크하면 게임에서 안 보임',620,503,761,618)),
8: ('조건이 맞을 때만 숨기기',(0,'Branch의 Condition','Branch는 우클릭  →  if 검색으로 추가',558,207,634,280),(27.9,'On Actor Hit  →  Branch','흰색 실행선',558,141,634,226),(49.1,'True  →  Set Actor Hidden in Game','False는 비워 두기',634,141,683,226),(77.9,'Self Actor  →  Target','숨길 대상은 구',763,242,829,313)),
9: ('충돌 전 위치 확인',(0,'구를 숨기면','눈에 보이는 모양만 사라짐',329,476,431,651),(48,'충돌은 켜져 있음','구가 있던 자리에서 길이 막힘',262,411,433,651)),
10: ('체크 표시의 뜻',(0,'Set Actor Enable Collision','함께 생긴 Sphere 참조 노드는 삭제',547,162,872,318),(19.2,'New Actor Enable Collision','충돌을 쓸지 묻는 칸',552,556,806,776),(48.9,'New Hidden','숨기기는 체크',552,556,806,776),(67,'New Actor Enable Collision','통과시키려면 체크 해제',552,556,806,776)),
11: ('두 노드가 바꾸는 구',(0,'흰색 실행선','먼저 숨긴 뒤 충돌 끄기',715,172,837,263),(33.9,'Self Actor','파란 선을 하나 더 끌기',75,213,130,281),(62,'Target','두 노드가 같은 구를 가리킴',820,240,862,310)),
12: ('숨김과 충돌 해제 후',(0,'Hit 이후','구가 있던 곳으로 통과',274,383,418,671),(45,'Tick 실행 확인','충돌을 끈 구에 힘을 주는지 점검',241,24,423,116)),
13: ('통과하며 감지하기',(0,'구에서 떨어진 위치','원뿔을 따로 놓을 자리 확보',642,291,725,424),(42,'원뿔 선택','겹치는 순간을 감지할 물체',417,341,520,565)),
14: ('원뿔과 캐릭터 캡슐',(0,'Collision Presets  →  OverlapAll','원뿔의 Details',26,376,828,413),(30,'Generate Overlap Events','원뿔에서 켜기',26,287,732,325),(48.2,'BP_ThirdPersonCharacter  →  Capsule Component','같은 항목 확인',760,266,955,294)),
15: ('경계를 지나는 두 순간',(0,'Cone 선택  →  그래프 우클릭','Collision의 오버랩 이벤트 두 개',61,88,529,164),(31.2,'End Overlap까지 추가','두 이벤트 모두 Cone에 붙음',61,568,509,647),(51.1,'들어가는 순간','On Actor Begin Overlap',61,88,529,164),(71.8,'완전히 빠져나온 순간','On Actor End Overlap',61,568,509,647)),
16: ('숨길 대상은 원뿔',(0,'Overlapped Actor','숨김 노드의 Target으로 연결',145,233,284,309),(41.9,'New Hidden','들어올 때는 체크',634,338,777,429),(51.2,'Other Actor','여기에 연결하면 캐릭터가 숨음',180,316,287,375)),
17: ('New Hidden 비교',(0,'End Overlap  →  Set Actor Hidden in Game','실행선과 Overlapped Actor 연결',618,766,835,902),(27,'New Hidden','아래쪽은 체크 해제',618,766,835,902),(43,'빨간 테두리','위아래의 New Hidden 비교',618,298,835,435),(65.4,'위쪽  Begin Overlap','체크하면 원뿔 숨김',618,298,835,435),(83,'End Overlap','체크를 풀면 원뿔이 다시 보임',618,766,835,902)),
18: ('겹친 상태 유지',(0,'원뿔만 숨김','캐릭터는 원뿔 영역 안에 있음',514,363,682,665),(49,'감지 영역 유지','언제 나가는지 알려면 필요',412,24,586,110)),
19: ('경계 밖으로 나가기',(0,'End Overlap','나오는 순간에 원뿔 다시 표시',526,367,681,689),(44,'한 번의 입장','영역 안에서 Begin은 반복되지 않음',580,24,756,109)),
21: ('출발점 앞 공간 확보',(0,'피할 구  3개','구를 선택하고 Ctrl + D로 복제',248,84,796,623),(42,'모을 원뿔  4개','원뿔을 선택하고 Ctrl + D로 복제',381,191,698,681),(78,'출발점','바로 앞에 빈자리 남기기',254,668,404,882)),
22: ('각 원뿔에 이벤트 한 쌍',(0,'Cone','첫 번째 원뿔의 두 이벤트',33,40,309,440),(13.6,'Cone2','두 번째 원뿔도 두 이벤트를 따로',33,516,309,910),(33.7,'두 번째 원뿔을 지났는데 Cone이 숨는다면?','Cone2의 줄부터 확인',33,516,309,560),(62.7,'Overlapped Actor','같은 줄의 Target까지 따라가기',145,578,298,643)),
23: ('두 번째 줄만 시험',(0,'On Actor Hit  ·  Sphere2','두 번째 구만 건드리기',15,511,135,607),(33,'숨김과 충돌 해제','부딪힌 구만 사라져야 함',628,514,951,724),(62,'반복되는 노드','다음 실습에서 하나의 함수로',483,44,954,726)),
},
'7.4': {
3: ('함수로 접을 범위',(0,'On Actor Hit','각 구에 붙은 이벤트는 유지',16,80,139,481),(49,'다섯 노드 선택 → 우클릭 → Collapse to Function','빨간 이벤트는 밖에 남기기',14,628,177,810)),
4: ('함수 호출 노드',(0,'New Function','다섯 노드가 호출 노드 하나로',567,115,761,307),(68,'입력 핀 두 개','그림의 이름 Actor · Other는 뒤에서 직접 정리',569,280,722,469)),
5: ('함수 이름 정하기',(0,'My Blueprint → FUNCTIONS','새 함수 우클릭 → Rename → SphereHit',4,372,151,408),(40,'그래프에서는 Sphere Hit','노드 제목은 단어를 띄어서 표시',565,112,745,234),(65,'호출 노드 더블 클릭','Sphere Hit 함수 그래프 열기',564,112,745,509)),
6: ('Actor Object Reference',(0,'SphereHit 노드 선택 → Details → Inputs','Actor  ·  Actor → Object Reference',219,422,394,566),(27,'Other','Actor → Object Reference  ·  구에 닿은 상대',220,567,395,693),(58,'같은 구를 받는 입력이 둘이면','Inputs에서 한쪽을 지우고 Actor 하나만 남기기',219,422,394,566)),
7: ('플레이어 충돌만 처리',(0,'Other','플레이어와 같은 액터인지 비교',253,389,352,539),(32,'Actor','두 Target에 같은 구 연결',47,210,98,284),(64,'참일 때만 실행','구를 숨긴 뒤 충돌 해제',593,82,941,426)),
8: ('입력 핀의 순서',(0,'Self Actor  →  Actor','이 구의 참조',579,302,668,390),(27,'Other Actor  →  Other','부딪힌 상대 참조',579,393,668,486),(45,'Target  ·  self','보이면 그대로 두기  ·  이 그림에는 핀이 없음',574,119,737,507),(82,'Actor','구를 받는 핀',579,302,668,390)),
9: ('구마다 하나씩 호출',(0,'위쪽 이벤트','첫 구의 두 참조를 전달',48,60,748,381),(43,'아래쪽 이벤트','두 번째 구도 같은 함수 실행',48,485,748,776)),
10: ('위쪽 동작만 묶기',(0,'Begin Overlap','원뿔에 들어가는 순간',39,99,298,212),(41,'Cone Begin Overlap','위쪽 숨김 노드만 함수로 접기',621,82,859,447)),
11: ('입장 함수',(0,'Actor  →  Target','Inputs의 Actor  ·  Actor → Object Reference',144,389,245,528),(57,'New Hidden','체크하면 원뿔이 숨겨짐',597,566,754,723)),
12: ('퇴장 함수',(0,'Cone End Overlap','빠져나오면 원뿔 다시 표시',44,156,244,301),(37,'New Hidden','체크 해제  ·  이후 수집용으로 변경',597,566,754,723)),
13: ('이벤트가 전달할 원뿔',(0,'Begin · End','원뿔마다 두 함수 연결',32,80,844,891),(44,'Overlapped Actor','두 번째 원뿔의 참조도 같은 줄로',40,64,674,366)),
14: ('힘을 계산하는 함수',(0,'Event Tick','7.2에서 만든 그래프  ·  이 노드는 밖에 남기기',22,70,110,262),(28,'Sphere from Persistent Level','구를 가리키는 Sphere 노드도 밖에 남기기',243,256,420,364),(50,'나머지 노드 선택 → 우클릭 → Collapse to Function','힘을 구해서 가하는 부분',794,86,937,457),(73,'Sphere Move','접은 뒤  ·  Tick과 Sphere만 밖에 남은 모습',523,119,749,437)),
15: ('Static Mesh Actor 참조',(0,'Actor','Details → Inputs  ·  Static Mesh Actor → Object Reference',122,190,206,259),(41,'Get Actor Location','구의 현재 위치 읽기',510,733,774,891),(67,'Static Mesh Component','힘을 받을 컴포넌트 얻기',516,227,847,312)),
16: ('Add Force에 들어갈 값',(0,'위치 차 × 10','플레이어 위치에서 구 위치 빼기',443,448,757,616),(48,'Force','곱셈 결과를 노란 핀에 연결',794,266,874,327),(71,'Target','메시 컴포넌트를 파란 핀에 연결',794,209,874,270)),
17: ('구의 개수만큼 호출',(0,'그림의 예  ·  구 4개','같은 함수를 차례로 네 번 호출',163,102,891,472),(62,'이번 실습  ·  구 3개','세 번째 호출까지만 연결',163,102,702,472)),
18: ('세 방향에서 접근',(0,'서로 다른 출발점','같은 캐릭터를 향하는 세 구',164,281,861,686),(46,'기록을 멈출 순간','시간과 개수의 갱신 조건 정하기',17,18,150,125)),
19: ('KissOfDeath  ·  Boolean',(0,'My Blueprint → VARIABLES → +','KissOfDeath  ·  Boolean  ·  그림의 flag 자리',129,460,148,493),(55,'거짓  ·  체크 해제','Default Value는 그대로  ·  아직 플레이 중',61,262,263,398),(70,'결과가 정해지면 참','이기든 지든 같은 변수  ·  그림은 Set과 Get 비교 예시',62,147,340,385)),
20: ('Is Finished?  ·  매크로',(0,'My Blueprint → MACROS → +','우클릭 → Rename  ·  이름은 물음표까지 Is Finished?',129,418,148,451),(30,'함수와 다른 점','매크로는 나가는 실행선을 여러 개 둘 수 있음',719,174,906,659),(62,'Inputs + Exec  ·  Outputs + Playing, Finished','노드를 선택 → Details에서 추가  ·  형식은 셋 다 Exec',36,173,906,659)),
21: ('종료 여부를 조건으로',(0,'KissOfDeath','Branch의 Condition에 연결',34,692,184,839),(42,'True  →  Finished','이미 끝났다면 아래쪽으로',757,301,864,401),(69,'False  →  Playing','진행 중이면 위쪽으로',757,190,864,298)),
22: ('새 힘을 가하는 조건',(0,'Tick  →  Is Finished?','첫 구를 움직이기 전에 확인',191,123,316,425),(36,'Playing','진행 중일 때만 Sphere Move 호출',200,150,440,370),(62,'Finished','실행선을 연결하지 않음',235,305,307,424)),
23: ('이벤트마다 상태 확인',(0,'Sphere Hit · 원뿔 함수','틱과 별도로 발생하는 이벤트',29,129,182,456),(43,'Is Finished?','각 입구에서 Playing만 연결',356,126,518,610)),
24: ('임시로 종료 상태 만들기',(0,'KissOfDeath 드래그  →  Set','값을 체크하고 Tick과 Is Finished? 사이에 연결',39,248,162,361),(38,'Finished','추적은 중단되고 중력은 유지',444,299,524,405),(66,'임시 Set 삭제','Tick을 다시 Is Finished?의 Exec에 연결',169,199,422,312),(90,'Compile','다시 진행 상태로',88,92,175,122)),
25: ('MiniGameUI 만들기',(0,'Content Drawer → Add → User Interface → Widget Blueprint','User Widget',4,960,100,996),(44,'MiniGameUI','새 위젯 블루프린트의 이름',53,28,213,60),(62,'Palette → Panel → Canvas Panel','빈 디자이너에 먼저 추가',16,647,150,678),(78,'Palette → Common → Text','왼쪽 위에 놓고 Content의 Text에 TIME: 0',398,151,747,245)),
26: ('화면 위치의 기준',(0,'ITEM: 0','두 번째 Text  ·  오른쪽 위에 배치',635,292,721,398),(15,'세 번째 Text  ·  가운데','화면의 FINISHED!!는 위치 확인용  ·  확인 뒤 글자 지우기',377,499,547,624),(66,'ITEM: 0 선택 → Details → Slot → Anchors','오른쪽 위 프리셋',635,292,721,398),(84,'FINISHED!! 선택 → Anchors','가운데 프리셋',377,499,547,624)),
27: ('텍스트 바인딩',(0,'TIME: 0 선택 → Details → Content → Text','Bind → Create Binding',211,328,313,381),(41,'Return Value','반환한 텍스트가 화면에 표시됨',626,350,835,511)),
28: ('초를 글자로 바꾸기',(0,'My Blueprint → VARIABLES → +','TimeValue  ·  Integer  ·  그림의 counter와 같은 종류',129,460,148,493),(23,'공개  ·  맨 오른쪽 눈 아이콘 클릭','레벨 블루프린트에서 값을 쓸 수 있게',134,572,150,603),(46,'Append','TIME 뒤에 초 단위 숫자 붙이기',344,362,517,621),(68,'To Text  →  Return','변환한 텍스트 반환',778,225,882,361)),
29: ('개수를 글자로 바꾸기',(0,'ITEM: 0 선택 → Details → Content → Text','Bind → Create Binding',635,292,721,398),(19,'ItemValue  ·  Integer','TimeValue처럼 만들고 눈 아이콘으로 공개한 뒤 연결',19,546,136,705),(52,'ITEM','아이템 개수가 연결됐는지 확인',343,361,518,619)),
30: ('결과 문구 준비',(0,'MsgValue  ·  Text','가운데 Text에 Create Binding  ·  눈 아이콘으로 공개',36,661,203,792),(42,'Return Value','이미 Text라서 그대로 연결',629,280,780,400),(63,'기본값은 비워 두기','Compile → Save',36,661,203,792)),
31: ('위젯 참조 보관',(0,'My Blueprint → VARIABLES → +','이름은 UI',129,460,148,493),(27,'Variable Type → Mini Game UI → Object Reference','그림의 My Widget 1 자리',752,304,978,339),(54,'UI  ·  위젯 참조를 담는 변수','처음 띄운 위젯을 나중에 다시 찾는 용도',749,248,813,390)),
32: ('한 번 생성해 화면에 추가',(0,'BeginPlay','Create Widget으로 한 번 생성',218,119,441,596),(32,'Set UI','만들어진 위젯 참조 저장',561,121,669,403),(58,'Add to Viewport','파란 핀을 Target에 연결',777,338,846,475)),
33: ('처음 실행한 화면',(0,'TIME  0','시간을 갱신하기 전',16,22,143,110),(33,'ITEM  0','아무것도 줍지 않은 상태',853,22,988,110),(60,'가운데는 빈칸','아직 결과가 정해지지 않음',333,413,666,586)),
34: ('진행 중에만 기록',(0,'Set Time Value','마지막 Sphere Move의 실행선을 이 노드에 연결  ·  그림에는 생략',698,138,889,555),(40,'Get Game Time in Seconds','게임이 시작된 뒤 흐른 시간',35,132,274,391),(70,'Truncate','소수점 아래를 버려 정수로',355,124,575,553)),
35: ('숫자 두 곳 비교',(0,'TIME  1','가만히 있어도 시간은 증가',16,22,143,110),(31,'ITEM  0','줍기 전까지 개수 유지',853,22,988,110),(58,'종료 시점','마지막으로 저장한 초를 유지',16,22,143,110)),
36: ('구와 플레이어가 충돌',(0,'Set Actor Enable Collision','True 쪽 마지막 노드  ·  Target은 Actor 입력 그대로',29,115,262,589),(45,'KissOfDeath  →  참','진행 상태를 종료로 변경',359,243,482,369),(71,'MsgValue','GAME OVER 표시',711,245,845,416)),
38: ('아이템 한 개 획득',(0,'Get Game Item','UI의 현재 ItemValue 읽기',225,671,391,806),(46,'현재 개수 + 1','받아온 정수에 하나 더하기',511,675,653,837),(69,'Set Item Value','같은 UI에 새 개수 저장',717,97,881,423)),
39: ('비교하는 순서',(0,'현재 3개','먼저 비교하면 3과 4는 다름',163,642,310,811),(44,'Set Item Value','실행선을 잇고 새 개수 4를 저장',528,98,646,390),(70,'저장한 값 == 4','Set의 오른쪽 출력에서 비교',695,525,809,814)),
40: ('결과를 구별하는 문구',(0,'성공  ·  FINISHED!!','참일 때만 종료하고 결과 표시',531,552,795,817),(60,'실패  ·  GAME OVER','두 결말 모두 종료 변수는 참',531,73,795,344)),
41: ('획득 조건 두 가지',(0,'Other','겹친 상대를 추가 입력으로 전달',122,268,245,337),(49,'Playing','게임이 진행 중이어야 함',361,80,533,380),(72,'Other == 플레이어','구가 들어오면 득점하지 않음',409,529,564,665)),
42: ('원뿔을 다시 줍지 않게',(0,'숨기기','원뿔을 화면에서 숨김',265,118,445,597),(27,'충돌 해제','같은 원뿔이 다시 감지되지 않게',551,445,705,624),(49,'Get Game Item','마지막에 한 번만 득점',833,121,975,348)),
43: ('퇴장 시 복원하지 않기',(0,'Cone End Overlap','충돌을 끌 때도 겹침이 끝날 수 있음',30,127,180,453),(45,'입구의 흰 실행선 분리','다시 보이게 하는 노드로 가지 않음',27,110,517,472)),
44: ('중복 획득 시험',(0,'ITEM  1','첫 원뿔을 주운 뒤 개수 확인',853,22,988,110),(51,'같은 자리 다시 통과','돌아왔을 때도 1인지 확인',294,609,604,828)),
45: ('세 번째 획득 직후',(0,'ITEM  3','지금까지 모은 원뿔 수',853,22,988,110),(47,'원뿔 한 개 남음','3과 4가 달라 계속 진행',607,350,731,561)),
47: ('힘의 배율만 바꾸기',(0,'Sphere Move  ·  곱하기 노드','지금은 세 값 모두 10  ·  구의 출발점은 그대로',750,428,986,592),(38,'X · Y · Z   10  →  18','세 값을 바꾼 뒤 도착 시간 비교',788,512,906,580)),
48: ('다섯 번째에 끝내려면',(0,'이번 결과  ·  4개','개수를 저장한 뒤 성공 판정',853,22,988,150),(39,'원뿔 한 개 더 배치','새 원뿔의 입장 이벤트 연결',390,190,743,622),(70,'목표값  4  →  5','저장한 개수와 5를 비교',695,525,809,814)),
}
}

# All additional references are already listed lesson sources. Use a matching
# detail crop instead of pointing at a missing field on another page.
DETAILS = {
    ('7.1',3,0): '7.1-01', ('7.1',3,1): '7.1-01', ('7.1',3,3): '2.3-11',
    ('7.1',5,0): '7.1-44', ('7.1',8,2): '7.1-11', ('7.1',11,1): '2.3-04',
    ('7.1',12,1): '2.3-06', ('7.1',12,2): '5.4-02', ('7.1',14,0): '7.1-24', ('7.1',14,1): '2.3-06', ('7.1',14,2): '7.1-24',
    ('7.1',16,0): '7.1-22',
    ('7.1',18,1): '7.1-24', ('7.1',20,0): '7.1-29', ('7.1',21,0): '7.1-36', ('7.1',21,1): '7.1-30',
    ('7.1',23,2): '7.1-32', ('7.1',26,1): '7.1-36', ('7.1',26,2): '7.1-36', ('7.1',28,1): '7.1-30',
    ('7.1',30,0): '2.3-04', ('7.1',30,1): '2.3-04', ('7.1',30,3): '2.3-04',
    ('7.1',31,0): '7.1-40', ('7.1',31,1): '7.1-36', ('7.1',31,2): '7.1-32', ('7.1',32,0): '7.1-33',
    ('7.2',2,0): '7.1-45', ('7.2',2,1): '7.1-45', ('7.2',10,0): '7.1-45',
    ('7.2',21,0): '7.2-05', ('7.3',3,0): '7.2-05', ('7.3',3,1): '7.2-05', ('7.3',14,2): '7.1-45',
    ('7.4',5,0): '6.4-11', ('7.4',14,0): '7.2-16', ('7.4',14,1): '7.2-16', ('7.4',14,2): '7.2-16',
    ('7.4',19,0): '6.4-11', ('7.4',20,0): '6.4-11',
    ('7.4',28,0): '6.4-11', ('7.4',28,1): '6.4-11', ('7.4',29,0): '7.4-26',
    ('7.4',24,2): '7.4-22', ('7.4',24,3): '6.4-11',
    ('7.4',25,0): '7.4-26', ('7.4',25,1): '7.4-26', ('7.4',25,2): '7.4-26', ('7.4',27,0): '7.4-26',
    ('7.4',31,0): '6.4-07', ('7.4',31,1): '6.4-07',
    ('7.4',48,1): '7.3-18', ('7.4',48,2): '7.4-40',
}
# A panel docked over the editor capture named first, cut to the given source
# pixels (x0, y0, x1, y1). The cut drops empty columns, so the values are
# larger, and the internal object name MyPawn_C-1 above the search field.
DOCKED = {
    ('7.1',5,1): ('7.1-02',(0,26,705,218)), ('7.1',5,2): ('7.1-02',(0,26,705,218)),
    ('7.1',6,0): ('7.1-02',(0,28,767,421)), ('7.1',6,1): ('7.1-02',(0,28,767,421)),
    ('7.1',20,1): ('7.1-29',(0,0,650,310)), ('7.1',20,2): ('7.1-29',(0,0,650,310)),
    ('7.1',21,1): ('7.1-29',(0,0,650,310)),
    ('7.1',28,0): ('7.1-02',(0,26,535,275),1.5),  # smaller, so that Quinn stays in view
    ('7.1',28,1): ('7.1-29',(0,0,650,310)),
    ('7.3',14,0): ('7.3-10',(0,0,640,253),2.05), ('7.3',14,1): ('7.3-10',(0,0,640,253),2.05),
    ('7.1',31,0): ('7.1-29',(0,0,760,416)), ('7.1',32,0): ('7.1-32',(0,0,775,295)),
}
TOPICS = {
    '7.1': ((7,'삼인칭 템플릿'),(19,'초원과 길'),(27,'폰과 출발점'),(32,'응용과 정리')),
    '7.2': ((8,'중력과 충돌'),(16,'추적하는 힘'),(21,'원인 비교')),
    '7.3': ((12,'구와 충돌'),(20,'원뿔과 겹침'),(23,'수집 게임 준비')),
    '7.4': ((13,'함수로 묶기'),(18,'여러 구의 추적'),(24,'진행과 종료'),(35,'시간과 개수 표시'),
            (37,'실패 조건'),(46,'성공 조건'),(48,'게임 확장')),
}
# 1 or 2 rendered states per second for measured reading time, a higher rate
# for a changing illustration, and continuous source timing for the UE takes.
DIAGRAMS = {
    '7.1': {4,6,15,16,18,25,27,30},
    '7.2': {2,3,5,6,8,9,12,13,16,17,18,19},
    '7.3': {4,9,10,11,12,14,15,17,18,19,21},
    '7.4': {3,8,17,18,19,21,22,24,26,33,34,35,39,43,44,45,47},
}
MOVIE = {'7.1': (1,7), '7.2': (1,20), '7.3': (1,20), '7.4': (1,2,37,46)}
def steps(key, n, scene):
    if n in MOVIE[key]:
        return 60
    return 6 if n in DIAGRAMS[key] else 2

@lru_cache(48)
def font(px):
    from PIL import ImageFont
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',px)

@lru_cache(1200)
def measure(s, size, max_width):
    while font(size).getlength(s) > max_width:
        size -= 1
    assert size >= 22, (s,size,max_width)
    return size

def text(im,x,y,s,size=27,clr=ivory,anchor='l',room=475):
    # Malgun Gothic lacks U+2212. The fullwidth minus has a centred math bar.
    s=s.replace('\u2212','－')
    f=font(measure(s,size,room))
    draw=ImageDraw.Draw(im)
    left,top,right,bottom=f.getbbox(s)
    x-=round((right-left)*{'l':0,'c':.5,'r':1}[anchor])+left
    y-=round((bottom-top)*.5)+top
    assert x+left>=0 and x+right<=1920 and y+top>=0 and y+bottom<905,(s,x,y)
    draw.text((x,y),s,font=f,fill=clr)

def line(im,pts,clr=muted,w=4):
    ImageDraw.Draw(im).line(pts,fill=clr,width=w,joint='curve')

def dot(im,x,y,r,clr,outline=None,width=2):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=clr,outline=outline,width=width)

def box(im,r,shade=well,radius=9,border=None,width=2):
    ImageDraw.Draw(im).rounded_rectangle(r,radius,fill=shade,outline=border,width=width)

def arrow(im,x,y,u,v,clr=yellow,w=5):
    if (x-u)**2+(y-v)**2 < 18**2:
        return
    t=atan2(v-y,u-x)
    line(im,[(x,y),(u-8*cos(t),v-8*sin(t))],clr,w)
    ImageDraw.Draw(im).polygon([(u,v)]+[(u-19*cos(t+a),v-19*sin(t+a)) for a in (-.49,.49)],fill=clr)

def corners(im,rect,clr=yellow):
    x,y,r,b=rect
    a=min((r-x)*.28,36)
    h=min((b-y)*.38,34)
    for cx,sx in ((x,1),(r,-1)):
        for cy,sy in ((y,1),(b,-1)):
            pts=[(cx+a*sx,cy),(cx,cy),(cx,cy+h*sy)]
            line(im,pts,ink,10)
            line(im,pts,clr,5)

def ease(u,start,end):
    q=min(1,max(0,(u-start)/(end-start)))
    return q*q*(3-2*q)

@lru_cache(3)
def template(key,n,label):
    im=Image.new('RGB',(1920,1080),bg)
    topics=TOPICS[key]
    name=next(t for end,t in topics if n<=end)
    if n in MOVIE[key]:
        name='UE 5.8   ·   C++ 동작 재현   ·   속도 조절'
    text(im,64,58,'얌얌코딩    /    UNREAL ENGINE 5     +     '+key,26,yellow,'l',800)
    text(im,1856,58,f'{name}     /     {n:02d}   ·   {topics[-1][0]}',25,muted,'r',820)
    text(im,64,131,label,48,room=1740)
    box(im,(64,184,1265,885),well,10)
    box(im,(1300,184,1856,885),card,12)
    line(im,[(1342,291),(1815,291)],edge,3)
    return im

@lru_cache(3)
def alternate(stem):
    import hashlib,json
    name=stem+'.png'
    path=CAP/name
    sources=json.loads(Path(__file__).with_name('sources.json').read_text(encoding='utf8'))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sources[name]['sha256'],name
    with Image.open(path) as f:
        return f.convert('RGB')

def inspect(im,src,rect):
    # Use the same bounding box in both views. Extend outwards for pin names
    # and adjacent wires. No spelling of node names is recreated in the crop.
    x,y,r,b=rect
    w=max(r-x+39,(b-y+23)*2.36,161)
    h=w/2.36
    x0=max(0,min(src.width-w,(x+r-w)/2))
    y0=max(0,min(src.height-h,(y+b-h)/2))
    c=src.crop((int(x0),int(y0),min(round(x0+w),src.width),min(round(y0+h),src.height)))
    z=min(475/c.width,201/c.height,3.2)
    w,h=round(c.width*z),round(c.height*z)
    text(im,1343,601,'선택 영역',23,muted)
    box(im,(1341,633,1816,835),well,6)
    im.paste(c.resize((w,h),Image.Resampling.LANCZOS),(1578-w//2,734-h//2))

def row(im,y,i,title,note,hot):
    col=mint if hot else muted
    if i:
        line(im,[(1356,y-109),(1356,y-17)],edge,3)
    dot(im,1356,y,9 if hot else 6,col)
    text(im,1381,y,title,34,col,room=439)
    text(im,1381,y+51,note,27,ivory if hot else muted,room=439)

# Render one still background per spoken action. This allows high-quality
# resampling and matching detail crops without repeating work for held frames.
_last = {}
def still(key,n,scene,src,k):
    marker=(key,n,scene['asset'],scene['label'],k)
    if marker in _last:
        return _last[marker]
    _last.clear()
    im=template(key,n,scene['label']).copy()
    heading,*rows=LESSONS[key][n]
    ref=DETAILS.get((key,n,k))
    if ref:
        src=alternate(ref)
    z=min(1200/src.width,680/src.height,3.1)
    w,h=round(src.width*z),round(src.height*z)
    px,py=664-w//2,535-h//2
    im.paste(src.resize((w,h),Image.Resampling.LANCZOS),(px,py))
    text(im,1342,241,heading,34,yellow)
    for i,(_,title,note,*focus) in enumerate(rows[:k+1]):
        row(im,350+i*121,i,title,note,i==k)
    def frame(r):
        x,y,a,b=r
        return (round(px+x*w/1000)-6, round(py+y*h/1000)-6,
                round(px+a*w/1000)+6, round(py+b*h/1000)+6)
    if (key,n,k)==('7.4',3,1):
        for r in [(20,644,172,800),(274,562,364,706),(446,84,554,295),
                  (611,84,740,396),(809,82,955,423)]:
            corners(im,frame(r))
    else:
        corners(im,frame(focus))
    if n not in DIAGRAMS[key]:
        r=[v*d/1000 for v,d in zip(focus,src.size*2)]
        if len(rows)<3:
            inspect(im,src,r)
        else:
            # Keep the third row legible in dense graphs. Detail follows the
            # active control even when both earlier steps must remain visible.
            x,y,a,b=r
            ww=max(150,a-x+33,(b-y+16)*2.7)
            hh=ww/2.7
            x0=max(0,min(src.width-ww,(x+a-ww)/2))
            y0=max(0,min(src.height-hh,(y+b-hh)/2))
            c=src.crop((int(x0),int(y0),min(src.width,round(x0+ww)),min(src.height,round(y0+hh))))
            sc=min(435/c.width,151/c.height)
            w,h=round(sc*c.width),round(sc*c.height)
            im.paste(c.resize((w,h),Image.Resampling.LANCZOS),(1597-w//2,764-h//2))
    _last[marker]=im
    return im


def cone(im,x,y,r=21,c=mint):
    ImageDraw.Draw(im).polygon([(x,y-r-5),(x-r,y+r),(x+r,y+r)],fill=c)
    ImageDraw.Draw(im).ellipse((x-r,y+r-6,x+r,y+r+6),fill=c)

def character(im,x,y,c=ivory):
    dot(im,x,y-28,11,c)
    line(im,[(x,y-14),(x,y+11)],c,8)
    line(im,[(x-16,y+5),(x,y-10),(x+16,y+5)],c,6)
    line(im,[(x-13,y+33),(x,y+10),(x+13,y+33)],c,7)

def compare(im,l,r,q,first=ivory,second=mint,y=722):
    text(im,1435,y,l,30,first,'c',183)
    line(im,[(1543,y),(1611,y)],edge,3)
    arrow(im,1543,y,1543+68*q,y,yellow)
    if q>.6:
        text(im,1714,y,r,30,second,'c',191)

def diagram(im,key,n,u,k,q):
    rows=LESSONS[key][n]
    dense=len(rows)==4
    if not dense:
        line(im,[(1341,566),(1816,566)],edge,2)
    def cap(s):
        text(im,1578,837,s,23,muted,'c',469)
    if key=='7.1':
        if n in (4,25,27):
            # Plan view with separate camera and pawn positions.
            dx=(60*ease(u,.1,.42) if n==4 else 160*ease(u,.6,.89))
            if n==4:
                a=(ease(u,.57,.94)-.5)*.85
            elif n==25:
                a=(ease(u,.12,.58)-.5)*.74
            else:
                a=0
            for s in [-1,1]:
                line(im,[(1396,710),(1396+245*cos(a+.23*s),710+210*sin(a+.23*s))],cool,3)
            box(im,(1356,696,1395,724),cool,4)
            dot(im,1536,710,39,'#236364',mint,3)
            character(im,1536+dx,710)
            if n==27:
                dot(im,1747,660,31,'#357766',mint)
                line(im,[(1747,680),(1747,731)],mint,6)
            cap('위에서 본 배치  ·  파란색은 카메라')
        elif n==6:
            line(im,[(1362,788),(1786,788)],edge,4)
            a=ease(u,.13,.87)
            path=[(1421+318*i/50,770-568*(i/50)*(1-i/50)) for i in range(51)]
            line(im,path,edge,3)
            arrow(im,1382,781,1382,620,cool)
            character(im,1421+a*318,754-482*a*(1-a))
            if k:
                text(im,1433,602,'초기 속도',25,cool)
            cap('설명도  ·  높이의 단위는 cm')
        elif n==15:
            for x,t in [(1448,56),(1708,102)]:
                box(im,(1346+x-1448,592,1550+x-1448,790),well,9)
                for j in range(-1,2):
                    for i in range(-1,2):
                        if t==102 and (i or j):
                            continue
                        dot(im,x+i*t,691+j*t,11,mint)
                if k:
                    dot(im,x,691,round(.82*t*ease(u,.35,.8)),None,yellow,3)
            cap('배치 예시  ·  오른쪽이 더 넓은 간격')
        elif n==16:
            line(im,[(1345,783),(1815,783)],edge,4)
            for i,f in enumerate((.62,.85,1.06,1.25)):
                x=1400+i*118
                z=1+(f-1)*ease(u,.42,.85)
                line(im,[(x,782),(x,782-71*z)],muted,round(7*z))
                dot(im,x,782-90*z,38*z,'#266D58',mint,3)
            cap('균등 비율로 크기를 바꾼 예')
        elif n==18:
            for j in range(3):
                for i in range(9):
                    if j==1 and (i+1)/9<=ease(u,.45,.91):
                        continue
                    dot(im,1366+i*53,632+j*62,17,'#265F4F',mint)
            if k:
                dot(im,1340+465*ease(u,.45,.91),694,33,None,yellow,4)
            cap('설명도  ·  길 가운데만 지우기')
        elif n==30:
            compare(im,'잔디 재질','Content',ease(u,.18,.73),y=662)
            compare(im,'텍스처','함께 이주',ease(u,.52,.83),cool,y=747)
            cap('이주할 때 확인할 항목')
    elif key=='7.2':
        if n in (2,3,5,6,8):
            line(im,[(1365,783),(1791,783)],muted,5)
            d=ease(u,.32,.75)**2 if n==5 else 1 if n==8 else 0
            cy=636+105*d
            dot(im,1578,cy,41,'#AB443C',red,3)
            if n==8:
                dot(im,1578,cy,6,yellow)
                line(im,[(1578,cy),(1578,783)],yellow,5)
                text(im,1642,748,'반지름',27,yellow)
            elif n!=3:
                arrow(im,1677,626,1677,776,cool)
            cap('단면도  ·  공중에 고정' if n==3 else '단면도  ·  구의 중심과 지면')
        elif n in (9,12,13,16):
            x,y=1742,762 if n==16 else 728
            yp=777-67*ease(u,.55,.91) if n==16 else 728
            dot(im,x,y,25,red)
            character(im,1404,yp)
            arrow(im,x-33,y,x-33-271*ease(u,.03,.5),yp,yellow)
            if n!=13:
                cap('설명도  ·  구에서 플레이어 쪽으로')
            if n==13:
                arrow(im,1709,639,1567,639,yellow)
                dot(im,1742,639,25,red)
                character(im,1540,639)
                cap('가까울수록 작은 힘  ·  같은 배율')
        elif n==17:
            a=ease(u,.07,.91)
            p=[(1755-282*i/50,610+112*(i/50)**2) for i in range(51)]
            line(im,p,edge,4)
            x,y=p[round(50*a)]
            dot(im,x,y,19,red)
            arrow(im,x,y,x-87,y+69*a,ivory,4)
            arrow(im,x,y,x,y+74,mint,4)
            cap('설명도  ·  흰색은 속도, 민트색은 힘')
        elif n==18:
            for i,(s,d) in enumerate([('약한 감쇠',.7),('강한 감쇠',2.3)]):
                y=638+i*107
                text(im,1352,y,s,25)
                arrow(im,1499,y,1499+288*(2.71828**(-d*ease(u,.1,.9))),y,mint if i else yellow)
            cap('같은 초기 속도에서 감쇠만 바꾼 예')
        elif n==19:
            compare(im,'Tick','Add Force',1)
            if k:
                line(im,[(1554,698),(1602,746)],red,6)
                line(im,[(1554,746),(1602,698)],red,6)
            cap('연결 해제 실험' if k else '현재 연결 상태')
    elif key=='7.3':
        if n==4:
            line(im,[(1365,773),(1787,773)],muted,4)
            dot(im,1531,627+104*ease(u,.08,.53)**2,40,red)
            character(im,1760,741)
            if k:
                text(im,1589,720,'Hit',28,yellow)
            cap('구가 바닥과 먼저 부딪히는 예')
        elif n in (9,10,11,12):
            # A circle without fill is the collision boundary after hiding.
            line(im,[(1361,765),(1799,765)],edge,4)
            stops=n==9 or (n==10 and not k)
            if stops:
                dot(im,1584,708,56,red if n==9 and not k else None,yellow,4)
            x=1370+(137 if stops else 402)*ease(u,.07,.88)
            character(im,x,731)
            cap('충돌 켜짐  ·  이동 차단' if stops else '충돌 꺼짐  ·  통과 가능')
        elif n==14:
            for i,s in enumerate(('원뿔','캐릭터 캡슐')):
                y=645+92*i
                box(im,(1392,y-19,1431,y+20),well,7,mint,3)
                if u>.28+.22*i:
                    line(im,[(1399,y),(1408,y+10),(1424,y-12)],mint,5)
                text(im,1472,y,s,30)
            cap('둘 다 겹침 이벤트 생성 켜기')
        elif n in (15,17,18,19):
            y=731
            a=ease(u,.08,.90)
            x=1386+389*a
            if n==17:
                x=(1760,1578,1760)[k]
            if n==18:
                x=1497+81*ease(u,.01,.35)
            if n==19:
                x=1677+96*ease(u,.01,.39)
            overlap=1488<x<1669
            box(im,(1511,y-55,1645,y+56),None,18,yellow,3)
            if not overlap:
                cone(im,1578,y,35)
            character(im,x,y)
            cap('감지 영역 안  ·  숨김' if overlap else '감지 영역 밖  ·  표시')
        elif n==21:
            for i in range(3):
                dot(im,1445+i*128,713,25,red)
            if k:
                for i in range(4):
                    cone(im,1390+i*127,787,20)
            cap('장애물과 수집 대상의 개수')
    else:
        if n==3:
            for i in range(5):
                x=1363+46*i
                box(im,(x-17,690,x+17,726),'#2C5475',6)
                if k:
                    line(im,[(x,726),(x,750),(1591,750)],cool,2)
            if k:
                arrow(im,1591,750,1627,750,yellow)
                box(im,(1635,720,1814,780),'#2C5475',7)
                text(im,1725,750,'Sphere Hit',27,ivory,'c',166)
            cap('공통 동작 다섯 개를 함수 하나로')
        elif n==8:
            compare(im,'Self Actor','Actor',ease(u,0,.28),cool,y=721)
            compare(im,'Other Actor','Other',ease(u,.28,.53),cool,y=786)
            cap('같은 구의 이벤트에서 받은 두 참조')
        elif n in (17,18):
            count=4 if n==17 and not k else 3
            for i in range(count):
                x=1392+121*i
                dot(im,x,646,24,red)
                arrow(im,x,683,x,737,cool)
                text(im,x,770,str(i+1),28,ivory,'c')
            cap('구마다 한 번씩 호출' if n==17 else '각자 다른 위치에서 출발')
        elif n in (19,21,22,24):
            ended=(n==19 and k) or (n==21 and k==1) or (n==22 and k==2) or (n==24 and k<2)
            compare(im,'참' if ended else '거짓','Finished' if ended else 'Playing',1,ivory,red if ended else mint,y=745)
            cap('KissOfDeath 값에 따른 실행 경로')
        elif n in (26,33,35):
            top=678 if dense else 601
            box(im,(1344,top,1814,814),well,6,edge,3)
            text(im,1359,top+29,'TIME   '+('1' if n==35 else '0'),24,cool)
            text(im,1800,top+29,'ITEM   0',24,mint,'r')
            if n==26 and k:
                corners(im,(1496,687,1661,749))
            cap('시작할 때 가운데는 빈칸' if n!=35 else '시간만 1초가 지난 예')
        elif n==34:
            compare(im,'3.82초','3초',ease(u,.57,.83),cool,y=746)
            cap('Truncate 변환 예시')
        elif n in (39,44,45):
            count=1 if n==44 else 3 if n==45 or not k else 4
            for i in range(4):
                x=1400+i*117
                dot(im,x,740,38,'#246B59' if i<count else well,mint if i<count else edge,3)
                text(im,x,740,str(i+1),31,ivory if i<count else muted,'c')
            cap('다시 지나가도 1개인지 확인' if n==44 else '3개는 계속 진행' if count==3 else '4개 저장' if k==1 else '목표와 같으므로 성공')
        elif n==43:
            compare(im,'End','다시 표시',1)
            if k:
                line(im,[(1554,698),(1602,746)],red,6)
                line(im,[(1554,746),(1602,698)],red,6)
            cap('충돌을 꺼도 원뿔은 숨겨진 상태')
        elif n==47:
            for i,(s,d) in enumerate([('× 10',165),('× 18',297)]):
                y=638+i*107
                text(im,1355,y,s,26)
                dot(im,1455,y,14,red)
                if i<=k:
                    arrow(im,1478,y,1478+d*ease(q,0,.72) if i==k else 1478+d,y,mint if i else yellow)
            cap('같은 거리에서 힘의 크기 1.8배')


# Source frames are 0-based indices in the 60 Hz capture, before any timing
# changes. Omit the template material warmup and the last reset frame of a
# round. Each retiming map is continuous, monotone, with no replay or cutaway.
MARKS = {
    ('7.1',1): ((0,10),(.36,47),(.58,128),(1,219)),
    ('7.1',7): ((0,15),(.18,47),(.46,118),(.56,128),(1,219)),
    ('7.2',1): ((0,30),(.19,81),(.31,113),(.58,187),(1,231)),
    ('7.2',20): ((0,16),(.30,81),(.40,113),(.68,185),(1,231)),
    ('7.3',1): ((0,33),(.20,108),(.45,230),(.75,288),(1,404)),
    ('7.3',20): ((0,30),(.18,108),(.37,230),(.57,288),(1,404)),
    ('7.4',1): ((0,63),(.035,74),(.096,141),(.165,207),(.46,250),(1,343)),
    ('7.4',2): ((0,9),(.30,154),(1,248)),
    ('7.4',37): ((0,81),(.17,154),(1,248)),
    ('7.4',46): ((0,87),(.21,207),(.37,250),(1,343)),
}
def frame_index(key,n,scene,u,total):
    marks=MARKS[key,n]
    u=max(0,min(1,u))
    last=max(0,total-(2 if key in ('7.2','7.4') else 1))
    for (a,i),(b,j) in zip(marks,marks[1:]):
        if u<=b:
            return min(last,round(i+(j-i)*(u-a)/(b-a)))
    return last

def movie_state(key,n,f):
    if key=='7.1':
        return sum(f>=t for t in (47,113,128,202))
    if key=='7.2':
        return sum(f>=t for t in (36,75,113))
    if key=='7.3':
        return sum(f>=t for t in (108,230,288))
    return sum(f>=t for t in ((74,141,207,250) if n in (1,46) else (154,)))

@lru_cache(5)
def movie_card(key,n,label,k):
    im=template(key,n,label).copy()
    if key=='7.1':
        head='발과 그림자 확대' if n==7 else '삼인칭 템플릿'
        title=('플레이 시작','첫 번째 점프','다시 지면으로','두 번째 점프','착지')[k]
        note='스페이스 바  ·  점프' if n==7 else '달리고 점프하는 기본 캐릭터'
        text(im,1342,241,head,34,yellow)
        row(im,358,0,title,note,True)
        # Allow enough height for both shadows even at the second apex.
    elif key=='7.2':
        text(im,1342,241,'공을 움직이는 두 원인',34,yellow)
        row(im,349,0,'중력','공을 아래로 당김',k<3)
        if k>=3:
            row(im,470,1,'추적력' if n==20 else '옆으로 미는 힘은?','플레이어 쪽으로 방향 전환',True)
        line(im,[(1341,566),(1816,566)],edge,2)
        character(im,1403,715)
        if k<3:
            dot(im,1720,620,22,red)
            arrow(im,1720,652,1720,740,cool,6)
        else:
            dot(im,1720,725,22,red)
            arrow(im,1680,725,1448,725,mint,6)
        text(im,1578,828,'재현 조건  ·  수평 가속도 크기 고정',24,muted,'c')
    elif key=='7.3':
        text(im,1342,241,'신호가 오는 순서',34,yellow)
        rows=[('Hit','구의 모습과 충돌이 함께 사라짐'),('Begin Overlap','원뿔을 숨기고 겹침 감지는 유지'),('End Overlap','영역을 벗어나면 원뿔 다시 표시')]
        if k==0:
            text(im,1342,391,'구를 향해 이동 중',32,mint)
        for j,(title,note) in enumerate(rows[:k]):
            row(im,345+123*j,j,title,note,k==j+1)
        line(im,[(1343,678),(1812,678)],edge,2)
        text(im,1346,728,'구',26,muted)
        text(im,1810,728,'통과 가능' if k else '충돌 켜짐',26,mint if k else red,'r')
        text(im,1346,799,'원뿔',26,muted)
        text(im,1810,799,'겹침 유지  ·  숨김' if k==2 else '표시',26,yellow if k==2 else ivory,'r')
    else:
        success=n in (1,46)
        ended=(k==4 if success else bool(k))
        text(im,1342,241,'획득한 원뿔' if success else '구에 닿으면?',34,yellow)
        if success:
            for j in range(4):
                x=1403+j*116
                dot(im,x,383,45,'#246B59' if j<k else well,mint if j<k else edge,3)
                text(im,x,383,str(j+1),36,ivory if j<k else muted,'c')
            text(im,1578,499,f'{k}개  /  목표 4개',30,ivory,'c')
        else:
            row(im,359,0,'빨간 구와 충돌' if ended else '구가 다가오는 중','플레이어와 부딪혔는지 확인',True)
            text(im,1342,492,'아이템  0개',29,ivory)
        line(im,[(1341,551),(1816,551)],edge,2)
        title='FINISHED!!' if success else 'GAME OVER'
        text(im,1578,641,title if ended else '진행 중',50,(mint if success else red) if ended else ivory,'c')
        note=('4초에 기록 확정' if success else '2초에 기록 확정') if ended else '시간과 개수 확인'
        text(im,1578,717,note,29,ivory,'c')
        text(im,1578,831,'재현에서는 종료 시 구의 물리도 정지',23,muted,'c')
    return im

def movie(key,n,scene,u,src):
    f=scene['_frame']
    marker=(key,n,scene['label'],f)
    if marker in _last:
        return _last[marker].copy()
    _last.clear()
    k=movie_state(key,n,f)
    im=movie_card(key,n,scene['label'],k).copy()
    # Every magnifier samples the current frame, including during slow motion.
    im.paste(src.resize((1200,675),Image.Resampling.BILINEAR),(64,197))
    if key=='7.1':
        crop=(646,535,1274,1070)
        x,y,r,b=crop
        corners(im,(64+x*.625,197+y*.625,64+r*.625,197+b*.625))
        im.paste(src.crop(crop).resize((474,404),Image.Resampling.BILINEAR),(1342,452))
    elif key=='7.3' and k:
        cx=664+202.5*(k-2)
        corners(im,(cx-100,218,cx+100,268))
    elif key=='7.4':
        success=n in (1,46)
        if k==(4 if success else 1):
            corners(im,(455,480,872,589),mint if success else red)
        if success:
            corners(im,(1091,213,1246,272))
        else:
            corners(im,(83,213,238,272))
    _last[marker]=im
    return im.copy()

def render(key,n,scene,u,src,base=None):
    if n in MOVIE[key]:
        return movie(key,n,scene,u,src)
    _,*rows=LESSONS[key][n]
    k=max(i for i,r in enumerate(rows) if 100*max(0,u)>=r[0])
    im=still(key,n,scene,src,k).copy()
    if n in DIAGRAMS[key]:
        a=rows[k][0]
        b=rows[k+1][0] if k+1<len(rows) else 100
        q=min(1,max(0,(100*u-a)/(b-a)))
        diagram(im,key,n,u,k,q)
    return im
