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
2: ('새 프로젝트', (0,'Games','게임용 템플릿 열기',12,9,220,129),(61,'Third Person','초록색 타일 선택',457,9,531,195)),
3: ('My3rdPerson', (0,'Blueprint','삼인칭 프로젝트 만들기',805,660,906,708),(46,'Play','캐릭터 뒤에서 장애물 확인',187,285,814,549)),
4: ('무엇이 이동했을까?',(0,'이동 키','원판의 끝과 발 사이 비교',180,510,805,737),(55,'마우스로 시점 회전','발은 제자리에 둔 채 관찰',439,571,556,747)),
5: ('Character Movement',(0,'Max Walk Speed','걸을 때의 속도 상한',23,416,229,513),(54,'600 cm/s','이 예제에서는 초당 6 m',410,414,605,516)),
6: ('속도와 높이',(0,'Jump Z Velocity','발이 땅을 떠나는 순간',19,408,223,462),(52,'500 cm/s','위쪽 초기 속도',403,407,578,461)),
8: ('새 지형 열기',(0,'File  →  New Level','플레이를 멈추고 시작',45,2,76,35),(38,'Open World','새 레벨의 산 능선 찾기',246,192,715,333)),
9: ('아웃라이너 비교',(0,'Landscape · PlayerStart','편집 중인 레벨의 지형과 출발점',78,510,169,575),(47,'Play','실행한 뒤 캐릭터를 찾아보기',371,79,403,128)),
10: ('평지로 이동',(0,'World Partition','지도에서 평지 두 번 클릭',785,440,948,680),(60,'MyMap1','원하는 지점에서 레벨 저장',7,78,36,126)),
11: ('위쪽 재질 칸 사용',(0,'Landscape Material','M_Ground_Grass 지정',414,332,787,554),(67,'Landscape Hole Material','아래 칸은 그대로 두기',414,637,787,871)),
12: ('바닥에 입체감 더하기',(0,'SM_Bush','스타터 콘텐츠의 관목',253,191,456,805),(53,'다른 관목도 가능','이미 가진 메시 또는 Fab 활용',275,315,442,804)),
13: ('땅에 닿는 부분',(0,'한 그루 먼저 배치','줄기 아래쪽과 지면의 경계',419,367,556,536),(47,'위치와 크기 조절','뜬 뿌리와 묻힌 잎 확인',437,462,517,543)),
14: ('Foliage 모드',(0,'관목을 목록에 추가','스태틱 메시를 끌어 놓기',23,194,490,341),(50,'Mesh','SM_Bush 이름 확인',481,195,751,278)),
15: ('배치 간격 정하기',(0,'Density','같은 넓이에 심을 목표 수',22,158,588,218),(34,'Radius','두 관목 사이의 최소 간격',22,281,588,339)),
16: ('관목마다 키 바꾸기',(0,'Uniform','세 축을 같은 비율로 조절',23,460,588,521),(51,'Min 0.62   /   Max 1.25','이 예제에서 쓴 크기 범위',402,235,765,332)),
17: ('작은 구역부터 칠하기',(0,'Paint','심을 관목에 체크',7,258,50,322),(34,'Brush Size','브러시가 덮는 범위',9,461,165,495),(61,'Paint Density','낮게 설정한 뒤 짧게 칠하기',9,499,165,535)),
18: ('위에서 본 길',(0,'길 양옆에만 칠하기','걸어갈 가운데 공간 남기기',265,333,727,682),(45,'Erase Density  0','Shift를 누르고 길을 따라 지우기',395,375,560,646)),
19: ('걸으며 확인할 것',(0,'바위와 관목','시야를 가리는 물체 찾기',258,358,383,627),(41,'다음 목적지','길의 끝까지 보이는지 확인',388,313,625,599)),
20: ('World Settings',(0,'GameMode Override','이 레벨에 적용할 게임 모드',16,208,537,266),(49,'Default Pawn Class','플레이어가 조종할 대상',28,330,537,394)),
21: ('게임 모드 복제본',(0,'Default Pawn Class','이 레벨에서만 None으로 변경',23,498,549,572),(65,'Player Controller','컨트롤러 설정은 그대로',23,300,685,366)),
22: ('고정 시점 만들기',(0,'CameraActor','길 입구 쪽을 바라보도록 회전',477,390,531,447),(58,'미리 보기','오른쪽 아래에서 구도 확인',542,451,713,630)),
23: ('첫 플레이어의 시점',(0,'Auto Activate for Player','자동으로 사용할 카메라 지정',19,289,405,412),(39,'Player 0','폰 생성은 여전히 꺼진 상태',409,292,593,404)),
24: ('출발점은 한 곳으로',(0,'PlayerStart 검색','기존 출발점이 있으면 이동',79,569,170,600),(59,'노란 캡슐 아래쪽','지면이나 바위에 묻히지 않게',455,415,507,500)),
25: ('두 위치의 역할',(0,'CameraActor','방향을 돌리면 구도가 바뀜',333,306,381,360),(61,'PlayerStart','옮기면 생성 위치가 바뀜',507,348,548,451)),
26: ('캐릭터 생성 복원',(0,'Default Pawn Class','BP_ThirdPersonCharacter 지정',415,475,642,557),(45,'플레이 시작 위치','기본 플레이어 스타트 사용',448,334,515,515)),
27: ('출발점만 바꾸는 실험',(0,'이동 전','청록색 원 안에서 시작',319,411,593,772),(43,'PlayerStart 이동','멈춘 뒤 나무 옆으로 이동해 재실행',298,6,558,260)),
28: ('외형과 생성 규칙',(0,'Skeletal Mesh Asset','화면의 캐릭터는 퀸',19,334,791,556),(51,'다른 프로젝트에서','게임 모드의 기본 폰도 확인',28,330,537,394)),
29: ('생성과 조작 구분',(0,'BP_ThirdPersonCharacter','캐릭터의 이벤트 그래프 열기',355,179,678,225),(43,'Movement Input','이동 입력이 Move에 연결됐는지',638,342,806,509)),
30: ('잔디 재질 이주',(0,'Asset Actions  →  Migrate','잔디 머티리얼에서 우클릭',7,172,207,531),(51,'연결된 텍스처 확인','새 프로젝트의 Content 폴더 선택',466,192,636,582)),
31: ('캐릭터가 나타나는 과정',(0,'게임 모드','무엇을 만들까?',733,184,967,266),(46,'플레이어 스타트','어디에서 시작할까?',412,299,499,596),(69,'카메라','어디서 바라볼까?',547,431,711,600)),
32: ('따라가는 시점으로',(0,'CameraActor','Player 0 지정을 해제',21,278,587,400),(38,'길 앞에 빈자리 확보','저장한 뒤 구를 놓을 위치 확인',400,256,508,411)),
},
'7.2': {
2: ('Add  →  Shapes  →  Sphere',(0,'Location','캐릭터 앞에 구를 배치',22,314,738,407),(65,'Z 위치','구와 바닥 사이에 틈 남기기',734,310,903,408)),
3: ('물리 적용 전',(0,'Simulate Physics','체크 해제 상태 확인',20,488,473,702),(53,'위치 유지','이동 명령도 없는 상태',411,501,467,714)),
4: ('Mobility',(0,'구 선택','플레이를 멈추고 디테일 열기',19,496,245,669),(38,'Movable','실행 중 위치 변경 허용',591,516,706,691)),
5: ('두 체크 상자',(0,'Simulate Physics','물리 시뮬레이션 켜기',21,149,440,193),(30,'Enable Gravity','중력 적용도 확인',21,332,440,377)),
6: ('바닥이 눈에 보인다면?',(0,'구와 그림자','공중에 떠 있는 구',551,138,727,415),(38,'바닥의 경계','어디에서 멈출지 판정할 기준',751,647,957,786)),
7: ('Collision Presets',(0,'PhysicsActor','물리로 움직이는 구',26,338,581,382),(56,'Block','바닥과 구 양쪽의 응답 확인',58,705,570,749)),
8: ('접촉 위치 확인',(0,'바닥과 닿는 점','중심은 반지름만큼 위에 위치',546,489,722,771),(42,'플레이어 방향','추적하려면 별도의 힘이 필요',258,380,405,865)),
9: ('추적에 필요한 값',(0,'출발점과 도착점','구에서 캐릭터 쪽으로',566,431,748,778),(58,'방향과 세기','매 순간 새로 계산',270,339,394,868)),
10: ('구의 위치 읽기',(0,'Sphere  →  Target','아웃라이너의 구 참조 연결',78,488,344,742),(49,'Get Actor Location','노란 반환 핀이 구의 위치',670,455,842,648)),
11: ('목표의 위치 읽기',(0,'Get Player Character','Player Index 0',51,110,429,304),(54,'Get Actor Location','캐릭터를 위쪽 노드에 연결',544,107,848,327)),
12: ('변위 벡터',(0,'도착점  －  출발점','구에서 플레이어를 향하는 방향',552,227,857,426),(60,'위쪽 입력','플레이어 위치',727,256,773,331),(81,'아래쪽 입력','구의 위치',727,339,773,406)),
13: ('거리와 힘의 관계',(0,'플레이어 위치 － 구 위치','거리가 멀수록 긴 벡터',550,238,656,396),(51,'X · Y · Z  모두 × 10','방향을 유지하며 크기 조절',741,305,909,428)),
14: ('같은 이름의 노드 구별',(0,'Add Force','힘을 가하는 노드',131,126,697,204),(52,'Primitive Component','메시 컴포넌트에 힘 적용',132,178,760,274)),
15: ('파란색 참조 선',(0,'Static Mesh Component','구에서 메시 컴포넌트 꺼내기',298,496,554,656),(52,'Add Force  →  Target','힘을 받을 컴포넌트 연결',718,342,796,454)),
16: ('매 프레임 다시 계산',(0,'Force','노란 곱셈 결과 연결',785,268,844,326),(26,'Event Tick','흰 선을 Add Force 실행 핀에',790,153,834,224),(54,'위치 다시 읽기','목표가 움직이면 방향도 변경',234,385,375,902)),
17: ('움직이던 공의 관성',(0,'옆으로 피하기','공이 다가올 때 방향 전환',171,235,307,824),(39,'남아 있는 속도','새 힘을 받아도 점차 휘는 경로',363,368,575,744)),
18: ('이동과 회전 구분',(0,'Linear Damping','높이면 이동 속도가 더 빨리 감소',19,240,587,282),(57,'Angular Damping','회전 감쇠는 그대로 두고 비교',19,288,587,330)),
19: ('원인 분리 실험',(0,'연결 전후 비교','그림의 흰 실행선만 분리',772,154,833,223),(46,'중력은 유지','낙하는 계속되고 추적은 멈추는지',790,262,847,322)),
21: ('플레이어 충돌 준비',(0,'Pawn 응답  →  Block','플레이어를 막도록 설정',54,786,574,842),(46,'히트 이벤트 생성','Simulation Generates Hit Events',18,652,460,751)),
},
'7.3': {
2: ('두 가지 실험',(0,'빨간 구','숨긴 뒤에도 길이 막힐까?',329,476,431,651),(52,'초록 원뿔','통과할 때만 숨길 수 있을까?',623,401,763,686)),
3: ('선택한 구의 이벤트',(0,'Simulation Generates Hit Events','플레이어 차단과 히트 생성 확인',18,652,460,751),(53,'On Actor Hit','레벨 블루프린트에 이벤트 추가',76,137,507,205)),
4: ('충돌한 상대 구별',(0,'On Actor Hit','바닥에 닿아도 발생할 수 있음',32,93,217,167),(48,'Other Actor','숨기기 전에 상대부터 확인',117,289,210,363)),
5: ('파란 핀 두 개',(0,'Self Actor','이 이벤트의 주인인 구',282,346,492,451),(36,'Other Actor','구와 방금 부딪힌 상대',271,452,492,562)),
6: ('같은 액터인지 비교',(0,'Other Actor','방금 부딪힌 상대',90,271,160,346),(34,'Get Player Character','플레이어 캐릭터 참조',23,644,214,811),(70,'같으면 참','비교 결과를 빨간 핀으로 전달',344,559,451,700)),
7: ('Set Actor Hidden in Game',(0,'Target','어떤 액터를 숨길까?',622,397,733,486),(44,'New Hidden','숨기려면 체크',620,503,761,618)),
8: ('조건이 맞을 때만 숨기기',(0,'Condition','비교 결과를 빨간 핀에 연결',558,207,634,280),(35,'True','흰 선은 숨김 노드로',634,141,683,226),(66,'Self Actor  →  Target','숨길 대상은 구',763,242,829,313)),
9: ('충돌 전 위치 확인',(0,'구를 숨기면','눈에 보이는 모양만 사라짐',329,476,431,651),(48,'충돌은 켜져 있음','구가 있던 자리에서 길이 막힘',262,411,433,651)),
10: ('체크 표시의 뜻',(0,'Set Actor Enable Collision','같은 구를 Target에 연결',547,162,872,318),(47,'New Actor Enable Collision','통과시키려면 체크 해제',552,556,806,776)),
11: ('두 노드가 바꾸는 구',(0,'흰색 실행선','먼저 숨긴 뒤 충돌 끄기',715,172,837,263),(40,'Self Actor','두 Target으로 같은 참조 전달',75,213,130,281)),
12: ('숨김과 충돌 해제 후',(0,'Hit 이후','구가 있던 곳으로 통과',274,383,418,671),(45,'Tick 실행 확인','충돌을 끈 구에 힘을 주는지 점검',241,24,423,116)),
13: ('통과하며 감지하기',(0,'구에서 떨어진 위치','원뿔을 따로 놓을 자리 확보',642,291,725,424),(42,'원뿔 선택','겹치는 순간을 감지할 물체',417,341,520,565)),
14: ('원뿔과 캐릭터 캡슐',(0,'OverlapAll','원뿔의 충돌 프리셋',20,366,579,418),(37,'Generate Overlap Events','양쪽에서 모두 켜기',20,278,441,333)),
15: ('경계를 지나는 두 순간',(0,'Begin Overlap','처음으로 겹칠 때',61,88,529,164),(58,'End Overlap','완전히 빠져나올 때',61,568,509,647)),
16: ('숨길 대상은 원뿔',(0,'Overlapped Actor','숨김 노드의 Target으로 연결',145,233,284,309),(40,'New Hidden','입장할 때 체크',634,338,777,429),(61,'Other Actor','들어온 캐릭터와 구분',180,316,287,375)),
17: ('New Hidden 비교',(0,'End Overlap','아래쪽 노드의 체크 해제',618,766,835,902),(56,'Begin Overlap','위쪽은 체크한 상태로 유지',618,298,835,435),(78,'End Overlap','체크를 풀면 원뿔이 다시 보임',618,766,835,902)),
18: ('겹친 상태 유지',(0,'원뿔만 숨김','캐릭터는 원뿔 영역 안에 있음',514,363,682,665),(49,'감지 영역 유지','언제 나가는지 알려면 필요',412,24,586,110)),
19: ('경계 밖으로 나가기',(0,'End Overlap','나오는 순간에 원뿔 다시 표시',526,367,681,689),(44,'한 번의 입장','영역 안에서 Begin은 반복되지 않음',580,24,756,109)),
21: ('출발점 앞 공간 확보',(0,'피할 구  3개','원래 배치한 구까지 포함',248,84,796,623),(42,'모을 원뿔  4개','출발 위치와 겹치지 않게 배치',381,191,698,681),(78,'출발점','바로 앞에 빈자리 남기기',242,644,434,879)),
22: ('각 원뿔에 이벤트 한 쌍',(0,'Cone2','두 번째 원뿔의 입장과 퇴장',33,516,309,910),(47,'Overlapped Actor','같은 줄의 파란 핀 연결 확인',145,578,298,643)),
23: ('두 번째 줄만 시험',(0,'On Actor Hit  ·  Sphere2','두 번째 구만 건드리기',15,511,135,607),(33,'숨김과 충돌 해제','부딪힌 구만 사라져야 함',628,514,951,724),(62,'반복되는 노드','다음 실습에서 하나의 함수로',483,44,954,726)),
},
'7.4': {
3: ('함수로 접을 범위',(0,'On Actor Hit','각 구에 붙은 이벤트는 유지',16,80,139,481),(49,'나머지 다섯 노드','함께 선택한 뒤 함수로 접기',14,628,177,810)),
4: ('함수 호출 노드',(0,'New Function','여러 동작을 한 번에 실행',567,115,761,307),(51,'Actor · Other','어느 구가 누구와 부딪혔을까?',569,280,722,469)),
5: ('함수 이름 정하기',(0,'SphereHit','내 블루프린트에서 이름 변경',565,112,745,234),(52,'Sphere Hit','호출 노드를 두 번 클릭',564,112,745,509)),
6: ('Actor Object Reference',(0,'Actor','이벤트를 받은 구',219,422,394,566),(40,'Other','그 구에 부딪힌 상대',220,567,395,693)),
7: ('플레이어 충돌만 처리',(0,'Other','플레이어와 같은 액터인지 비교',253,389,352,539),(32,'Actor','두 Target에 같은 구 연결',47,210,98,284),(64,'참일 때만 실행','구를 숨긴 뒤 충돌 해제',593,82,941,426)),
8: ('입력 핀의 순서',(0,'Self Actor  →  Actor','이 구의 참조',579,302,668,390),(31,'Other Actor  →  Other','부딪힌 상대 참조',579,393,668,486),(53,'Target은 생략됨','레벨 블루프린트 자신',574,119,737,507)),
9: ('구마다 하나씩 호출',(0,'위쪽 이벤트','첫 구의 두 참조를 전달',48,60,748,381),(43,'아래쪽 이벤트','두 번째 구도 같은 함수 실행',48,485,748,776)),
10: ('위쪽 동작만 묶기',(0,'Begin Overlap','원뿔에 들어가는 순간',39,99,298,212),(41,'Cone Begin Overlap','위쪽 숨김 노드만 함수로 접기',621,82,859,447)),
11: ('입장 함수',(0,'Actor  →  Target','원뿔 참조 전달',144,389,245,528),(57,'New Hidden','체크하면 원뿔이 숨겨짐',597,566,754,723)),
12: ('퇴장 함수',(0,'Cone End Overlap','빠져나오면 원뿔 다시 표시',44,156,244,301),(37,'New Hidden','체크 해제  ·  이후 수집용으로 변경',597,566,754,723)),
13: ('이벤트가 전달할 원뿔',(0,'Begin · End','원뿔마다 두 함수 연결',32,37,844,394),(44,'Overlapped Actor','두 번째 원뿔의 참조도 같은 줄로',40,485,674,627)),
14: ('힘을 계산하는 함수',(0,'Tick · Sphere','실행 시점과 구 참조는 밖에 유지',41,123,306,762),(60,'Sphere Move','추적력 계산과 적용만 묶기',523,119,749,437)),
15: ('Static Mesh Actor 참조',(0,'Actor','힘을 받을 구를 함수 입력으로',122,190,206,259),(41,'Get Actor Location','구의 현재 위치 읽기',510,733,774,891),(67,'Static Mesh Component','힘을 받을 컴포넌트 얻기',516,227,847,312)),
16: ('Add Force에 들어갈 값',(0,'위치 차 × 10','플레이어 위치에서 구 위치 빼기',443,448,757,616),(48,'Force','곱셈 결과를 노란 핀에 연결',794,266,844,327),(71,'Target','메시 컴포넌트를 파란 핀에 연결',794,209,846,270)),
17: ('구의 개수만큼 호출',(0,'그림의 예  ·  구 4개','같은 함수를 차례로 네 번 호출',163,102,891,472),(62,'이번 실습  ·  구 3개','세 번째 호출까지만 연결',163,102,702,472)),
18: ('세 방향에서 접근',(0,'서로 다른 출발점','같은 캐릭터를 향하는 세 구',164,281,861,686),(46,'기록을 멈출 순간','시간과 개수의 갱신 조건 정하기',17,18,150,125)),
19: ('KissOfDeath  ·  Boolean',(0,'거짓','아직 플레이 중',61,262,263,398),(60,'참','성공 또는 실패가 결정됨',39,249,170,370)),
20: ('Is Finished?  ·  매크로',(0,'Exec','실행 입력 하나',36,173,187,532),(59,'Playing · Finished','진행과 종료를 나누는 두 출구',719,174,906,659)),
21: ('종료 여부를 조건으로',(0,'KissOfDeath','Branch의 Condition에 연결',34,692,184,839),(42,'True  →  Finished','이미 끝났다면 아래쪽으로',757,301,864,401),(69,'False  →  Playing','진행 중이면 위쪽으로',757,190,864,298)),
22: ('새 힘을 가하는 조건',(0,'Tick  →  Is Finished?','첫 구를 움직이기 전에 확인',191,123,316,425),(36,'Playing','진행 중일 때만 Sphere Move 호출',238,211,396,341),(62,'Finished','실행선을 연결하지 않음',235,305,307,424)),
23: ('이벤트마다 상태 확인',(0,'Sphere Hit · 원뿔 함수','틱과 별도로 발생하는 이벤트',29,129,182,456),(43,'Is Finished?','각 입구에서 Playing만 연결',356,126,518,479)),
24: ('임시로 종료 상태 만들기',(0,'Set KissOfDeath  →  참','시험할 때 입력 실행선도 연결',39,248,162,361),(32,'Finished','추적은 중단되고 중력은 유지',444,299,524,405),(62,'시험 후 복원','임시 Set 삭제 후 거짓으로 컴파일',63,261,272,394)),
25: ('MiniGameUI 만들기',(0,'Widget Blueprint','캔버스 패널에 텍스트 배치',6,625,123,684),(58,'TIME','왼쪽 위에 표시할 시간',398,151,747,245)),
26: ('화면 위치의 기준',(0,'아이템 수','오른쪽 위에 앵커 고정',635,292,721,398),(39,'결과 문구','중앙에 고정하고 기본값은 비우기',377,499,547,624)),
27: ('텍스트 바인딩',(0,'Create Binding','시간 글자의 바인딩 생성',38,145,207,404),(41,'Return Value','반환한 텍스트가 화면에 표시됨',626,350,835,511)),
28: ('초를 글자로 바꾸기',(0,'TimeValue  ·  정수','외부에서 갱신할 수 있게 공개',19,546,136,705),(46,'Append','TIME 뒤에 초 단위 숫자 붙이기',344,362,517,621),(68,'To Text  →  Return','변환한 텍스트 반환',778,225,882,361)),
29: ('개수를 글자로 바꾸기',(0,'ItemValue  ·  정수','시간과 별개로 읽는 공개 변수',19,546,136,705),(52,'ITEM','아이템 개수가 연결됐는지 확인',343,361,518,619)),
30: ('결과 문구 준비',(0,'MsgValue  ·  텍스트','게임을 시작할 때는 빈 값',36,661,203,792),(42,'Return Value','직접 반환한 뒤 컴파일하고 저장',629,280,780,400)),
31: ('위젯 참조 보관',(0,'MiniGameUI','레벨에 UI 변수 만들기',296,299,463,497),(53,'UI  ·  오브젝트 참조','이미 띄운 위젯에 값을 쓸 때 사용',749,248,813,390)),
32: ('한 번 생성해 화면에 추가',(0,'BeginPlay','Create Widget으로 한 번 생성',218,119,441,596),(32,'Set UI','만들어진 위젯 참조 저장',561,121,669,403),(58,'Add to Viewport','파란 핀을 Target에 연결',777,338,846,475)),
33: ('처음 실행한 화면',(0,'TIME  0','시간을 갱신하기 전',16,22,143,110),(33,'ITEM  0','아무것도 줍지 않은 상태',853,22,988,110),(60,'가운데는 빈칸','아직 결과가 정해지지 않음',333,413,666,586)),
34: ('진행 중에만 기록',(0,'Set Time Value','마지막 구 이동 뒤 UI에 저장',698,138,889,555),(40,'Get Game Time in Seconds','게임이 시작된 뒤 흐른 시간',35,132,274,391),(70,'Truncate','소수점 아래를 버려 정수로',355,124,575,553)),
35: ('숫자 두 곳 비교',(0,'TIME  1','가만히 있어도 시간은 증가',16,22,143,110),(31,'ITEM  0','줍기 전까지 개수 유지',853,22,988,110),(58,'종료 시점','마지막으로 저장한 초를 유지',16,22,143,110)),
36: ('구와 플레이어가 충돌',(0,'충돌 끄기','함수에서는 전달받은 Actor 사용',29,115,236,589),(45,'KissOfDeath  →  참','진행 상태를 종료로 변경',359,243,482,369),(71,'MsgValue','GAME OVER 표시',711,245,845,416)),
38: ('아이템 한 개 획득',(0,'Get Game Item','UI의 현재 ItemValue 읽기',225,671,391,806),(46,'현재 개수 + 1','받아온 정수에 하나 더하기',511,675,653,837),(69,'Set Item Value','같은 UI에 새 개수 저장',717,97,881,423)),
39: ('비교하는 순서',(0,'현재 3개','먼저 비교하면 3과 4는 다름',163,642,310,811),(44,'Set Item Value','실행선을 잇고 새 개수 4를 저장',528,98,646,390),(70,'저장한 값 == 4','Set의 오른쪽 출력에서 비교',695,525,809,814)),
40: ('결과를 구별하는 문구',(0,'성공  ·  FINISHED!!','참일 때만 종료하고 결과 표시',531,552,795,817),(60,'실패  ·  GAME OVER','두 결말 모두 종료 변수는 참',531,73,795,344)),
41: ('획득 조건 두 가지',(0,'Other','겹친 상대를 추가 입력으로 전달',59,268,95,337),(49,'Playing','게임이 진행 중이어야 함',175,80,258,291),(72,'Other == 플레이어','구가 들어오면 득점하지 않음',198,529,273,665)),
42: ('원뿔을 다시 줍지 않게',(0,'숨기기','원뿔을 화면에서 숨김',511,78,616,393),(27,'충돌 해제','같은 원뿔이 다시 감지되지 않게',678,293,768,411),(49,'Get Game Item','마지막에 한 번만 득점',843,79,926,229)),
43: ('퇴장 시 복원하지 않기',(0,'Cone End Overlap','충돌을 끌 때도 겹침이 끝날 수 있음',30,127,180,453),(45,'입구의 흰 실행선 분리','다시 보이게 하는 노드로 가지 않음',125,206,434,350)),
44: ('중복 획득 시험',(0,'ITEM  1','첫 원뿔을 주운 뒤 개수 확인',853,22,988,110),(51,'같은 자리 다시 통과','돌아왔을 때도 1인지 확인',294,609,604,828)),
45: ('세 번째 획득 직후',(0,'ITEM  3','지금까지 모은 원뿔 수',853,22,988,110),(47,'원뿔 한 개 남음','3과 4가 달라 계속 진행',607,350,731,561)),
47: ('힘의 배율만 바꾸기',(0,'현재 설정  × 10','구의 출발점을 그대로 두기',739,302,908,433),(38,'실험 설정  × 18','세 축을 바꾼 뒤 도착 시간 비교',744,326,907,414)),
48: ('다섯 번째에 끝내려면',(0,'이번 결과  ·  4개','개수를 저장한 뒤 성공 판정',853,22,988,110),(39,'원뿔 한 개 더 배치','새 원뿔의 입장 이벤트 연결',390,190,743,622),(70,'목표값  4  →  5','저장한 개수와 5를 비교',695,525,809,814)),
}
}

# All additional references are already listed lesson sources. Use a matching
# detail crop instead of pointing at a missing field on another page.
DETAILS = {
    ('7.1',3,0): '7.1-01', ('7.1',16,0): '7.1-22',
    ('7.1',26,1): '7.1-36', ('7.1',28,1): '7.1-30', ('7.1',32,0): '7.1-33',
    ('7.2',21,0): '7.2-05', ('7.3',3,0): '7.2-06',
    ('7.4',19,1): '7.4-24', ('7.4',24,2): '7.4-18',
    ('7.4',25,0): '7.4-26', ('7.4',48,1): '7.3-18', ('7.4',48,2): '7.4-40',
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
