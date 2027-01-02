# 영상에서 이어 읽는 얌얌 위키 원고

## 엘든 링 개발 사례

### 월드 스트리밍 — 도착 전에 다음 지역 준비하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8116a157e3d74f92c165)

<video source="https://www.youtube.com/watch?v=UK9Xz1mae9A" />

말을 타고 폐허를 나오면 다음 들판이 자연스럽게 이어집니다. 월드를 격자로 나누면 플레이어 주변의 데이터부터 메모리에 준비할 수 있습니다. 격자는 데이터 관리 단위라서 플레이어가 보는 경계와 일치할 필요가 없습니다.

#### 무엇이 달라지는가

1. 앞으로 갈 칸은 먼저 요청
2. 로드와 배치가 끝나면 사용
3. 멀어져 참조가 끊긴 칸은 해제

로드 요청과 실제로 걸을 수 있는 상태를 구분하세요. 모델은 읽었어도 충돌과 AI가 아직 준비되지 않을 수 있습니다. 미리 읽는 대략의 거리는 이동 속도에 준비 시간을 곱한 값에 여유분을 더해 잡습니다. 큰 적이 이웃 칸까지 움직인다면 발밑 좌표만으로 필요한 데이터를 계산하면 안 됩니다.

<image source="notion-file-block://4470b1ff-a61e-8192-aadd-cc5a6dc21688/a7adbca4-974c-429f-a73e-7c7894c59f18?space_id=cc7962ab-bf9b-46ae-bfcc-f6a88421e46b&name=streaming-cells.svg">
개념도. 현재 칸은 유지하고 진행 방향의 칸은 미리 요청합니다. 뒤쪽 칸은 참조가 끊긴 후 해제합니다.
</image>

#### 내 프로젝트에서 확인하기

좁은 두 구역을 잇고 걸을 때와 탈것으로 달릴 때를 비교합니다. 로드 시간을 일부러 늘리고 경계 직전 회전이나 U턴도 해 보세요. 지형이 사라진 횟수와 순간적인 메모리 최고치를 같이 기록합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/UK9Xz1mae9A)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 볼륨 안개 — 가까운 안개와 먼 대기 사이를 잇기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81279daad1bf0a11806e)

<video source="https://www.youtube.com/watch?v=9ehTmMDzfHk" />

같은 화면에서 가까운 바위 뒤로는 안개 덩어리가 보이고, 먼 숲은 전체가 옅어집니다. 카메라에서 물체까지의 광선을 따라 여러 점의 안개를 확인하는 방법을 레이 마칭(Ray Marching)이라고 합니다.

#### 무엇이 달라지는가

1. 카메라
2. 가까운 구간의 여러 표본
3. 먼 구간의 대기 근사
4. 장면 색과 합성

각 표본은 멀리서 오는 빛을 약하게 만들고, 안개가 산란시킨 빛을 더할 수 있습니다. 먼 곳까지 촘촘히 계산하면 표본 수가 늘고, 간격을 너무 키우면 가까운 덩어리가 띠처럼 갈라질 수 있습니다. 영상이 다룬 방식에서는 가까운 구간과 먼 구간의 계산을 나눕니다. 두 표현이 중첩되는 거리를 두면 경계가 눈에 띄는지 검증하기 좋습니다.

#### 내 프로젝트에서 확인하기

카메라와 밝은 나무를 고정하고 짙은 안개 상자를 화면 앞뒤로 옮깁니다. 먼 거리 계산을 바꿨을 때 색이 튀거나 카메라 이동 중 경계가 나타나는지, 같은 해상도에서 GPU 비용도 비교합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/9ehTmMDzfHk)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 노말 매핑 — 같은 표면에 상처가 파여 보이게 하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81ebb9bee3e59b86a475)

<video source="https://www.youtube.com/watch?v=ePrn5SfHnoQ" />

상처 그림만 붙인 얼굴과 표면의 조명 반응까지 바꾼 얼굴을 비교하면 차이가 보입니다. 법선(Normal)은 조명을 계산할 때 표면이 어느 쪽을 향한다고 볼지 알려 주는 방향입니다.

#### 무엇이 달라지는가

1. 색으로 흔적 표시
2. 마스크로 범위 지정
3. 법선 변화로 빛에 반응

마스크는 어느 픽셀에 상처를 적용할지 정하고, 노말 맵(Normal Map)은 그 픽셀에서 조명에 쓸 방향을 줍니다. 빛 방향을 L, 정규화한 법선을 N이라 할 때 간단한 난반사는 max(0, N·L)에 따라 변합니다. 같은 상처에서도 광원을 반대편으로 옮기면 밝은 가장자리와 어두운 가장자리가 바뀝니다. 옆에서 본 실루엣이나 실제 충돌에도 깊이가 필요하면 별도의 형상 데이터가 필요합니다.

<image source="notion-file-block://4490b1ff-a61e-8177-a066-ec245d80ead3/fd939470-7a45-4338-a69a-b0592146a475?space_id=cc7962ab-bf9b-46ae-bfcc-f6a88421e46b&name=normal-map-light.svg">
같은 표면에서 조명 계산에 사용하는 법선 방향만 바꿉니다.
</image>

#### 내 프로젝트에서 확인하기

평평한 패치에 색만 입힌 경우와 법선을 바꾼 경우를 나란히 두세요. 광원을 좌우로 움직이고, 마지막에는 카메라를 옆으로 돌려 명암과 실루엣을 따로 확인합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/ePrn5SfHnoQ)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 랜드마크 — 성을 향하는 길에서 옆길을 발견하게 하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8169bda9ef6e00ddb23a)

<video source="https://www.youtube.com/watch?v=AVSn31MyQNk" />

멀리 보이는 성은 우선 갈 방향을 정하게 합니다. 걸어가면서 중간 건물이 보이고, 가까워진 뒤 입구가 드러나면 플레이어는 그제야 들를지 지나칠지 판단할 수 있습니다.

#### 무엇이 달라지는가

1. 먼 성으로 방향 결정
2. 중간 건물 발견
3. 가까운 입구에서 선택

먼 윤곽에는 배경과 구분되는 실루엣이 필요합니다. 중간 단서에는 들러도 갈 길을 잃지 않는 배치가 필요하고, 마지막 입구는 문 모양과 지형을 통해 접근 가능하다고 읽혀야 합니다. 중간 보상이 너무 반복되면 모든 옆길의 기대가 같아질 수 있습니다. 첫 옆길과 두 번째 옆길에서 얻는 정보나 행동을 다르게 둬 보세요.

#### 내 프로젝트에서 확인하기

같은 길에서 입구를 처음부터 노출한 버전과 모퉁이를 돌 때 보여 주는 버전을 비교합니다. 테스트 참가자가 어디서 속도를 줄였는지, 옆길을 나온 뒤 원래 성 방향을 다시 찾았는지 기록합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/AVSn31MyQNk)
- [프롬소프트웨어의 오픈 필드·모션 발표 · CEDEC+KYUSHU](https://www.cedec-kyushu.jp/2022/session/05.html)

---

### 첫 풍경의 시야 설계 — 가까운 나무와 먼 구조물의 균형

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81b28ab5c0baef4f4702)

<video source="https://www.youtube.com/watch?v=xnm65vtuZgI" />

엘든 링의 첫 들판처럼 멀리까지 펼쳐지는 인상을 주려면 화면 앞의 식생이 가리는 면적도 중요합니다. 같은 지형에 큰 나무를 세우는 위치에 따라 들판의 폭과 먼 구조물이 전혀 다르게 읽힙니다.

#### 무엇이 달라지는가

1. 출구에서 공통 카메라 설정
2. 앞쪽 식생의 높이만 조절
3. 먼 윤곽이 보이는지 확인

높은 수관을 먼 목표 쪽에 겹치면 지평선이 끊깁니다. 큰 나무를 화면 가장자리로 옮기거나 중요한 방향에는 낮은 식생을 두면 앞에는 거리 기준이 생기고 배경의 윤곽은 남습니다. 반대로 간격을 무조건 넓히면 깊이를 가늠할 전경이 사라질 수 있습니다. 중요한 목표 주변의 가림부터 조정합니다.

#### 내 프로젝트에서 확인하기

출구 정면과 양옆으로 몇 걸음 이동한 자리에서 같은 화각의 스크린샷을 찍으세요. 참가자에게 첫 목적지를 가리켜 달라고 하고, 변경 후 지목이 쉬워졌는지 확인합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/xnm65vtuZgI)
- [프롬소프트웨어의 오픈 필드·모션 발표 · CEDEC+KYUSHU](https://www.cedec-kyushu.jp/2022/session/05.html)

---

### 그레이박스 — 넓은 맵을 꾸미기 전에 통과부터 시험하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81d3a4fdf070797f9fcc)

<video source="https://www.youtube.com/watch?v=VGTN38gIToQ" />

기존에 쓸 수 있는 단순한 모델로 시험용 공간을 먼저 만들면, 지형 규모와 작업량을 완성 아트 없이 확인할 수 있습니다. 영상의 문 통과는 이 판단을 작게 줄인 설명용 시연입니다.

#### 무엇이 달라지는가

1. 임시 모델로 동선 연결
2. 실제 캐릭터와 카메라로 이동
3. 실패 위치 기록
4. 공간 치수 수정

그레이박스(Graybox)는 이동과 게임 규칙을 판단하기 위한 단순한 공간입니다. 문은 그림의 폭만으로 설계하기 어렵습니다. 캐릭터 충돌체가 비스듬히 접근할 때 필요한 여유, 카메라가 벽과 부딪히는 경우, NPC도 같이 지나가는지를 볼 수 있어야 합니다. 이미 조명을 굽거나 세부 모델을 배치한 뒤에는 같은 폭을 바꾸는 비용이 커집니다.

#### 내 프로젝트에서 확인하기

출입구 세 곳을 큐브로 조립하고, 달리기와 이동 중 회전도 시험합니다. 통과 여부와 불편한 위치를 기록한 뒤 문 하나만 고칩니다. 아트를 추가한 후 같은 동선이 통과되는지도 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/VGTN38gIToQ)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 높이맵과 메시 지형 — 점프 착지면을 어디까지 다듬을 수 있을까

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e819785b5ef8d7be9f70c)

<video source="https://www.youtube.com/watch?v=z-najERDyNw" />

높이맵(Heightmap)은 바닥 격자의 좌표마다 높이 하나를 기록합니다. 메시(Mesh)는 위치를 가진 점과 그것을 잇는 면으로 형상을 정의합니다. 영상에서는 점프가 같아도 착지면을 얼마나 쉽게 다듬을 수 있는지가 핵심입니다.

#### 무엇이 달라지는가

1. 같은 점프 궤적
2. 착지면 폭과 끝 위치만 수정
3. 발과 충돌체가 닿는 곳 비교

한 평면 좌표에 높이를 하나만 두는 방식은 넓은 언덕을 다루기 좋지만, 같은 위치에 위 절벽과 아래 동굴을 한 지형으로 담기 어렵습니다. 메시로 필요한 면을 직접 조정하면 국소 형태를 다룰 수 있습니다. 대신 이음새, 충돌 메시, 내비게이션 데이터의 재생성까지 관리해야 합니다. 큰 바탕은 높이맵으로 두고 문제 구간만 별도 메시로 구성하는 방법도 있습니다.

#### 내 프로젝트에서 확인하기

캐릭터의 속도와 중력을 고정합니다. 발판 경계와 충돌 메시를 켠 뒤 직선·비스듬한 점프의 착지 편차를 보세요. 꾸미기용 면을 바꿔도 충돌이 함께 수정됐는지 확인합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/z-najERDyNw)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 버텍스 애니메이션 텍스처 — 팔의 포즈를 텍스처에 저장하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81838bd0f3c2c5f25d14)

<video source="https://www.youtube.com/watch?v=v1huWJITvx0" />

리카드의 검에 붙은 여러 팔은 표면의 점을 시간에 따라 움직이는 사례입니다. 버텍스 애니메이션 텍스처(Vertex Animation Texture, VAT)는 프레임별 버텍스 위치 같은 값을 텍스처에 굽고 재생할 때 읽습니다.

#### 무엇이 달라지는가

1. DCC에서 포즈 굽기
2. 시간과 버텍스 번호로 표본 찾기
3. 셰이더에서 정점 위치 복원

한 축을 프레임, 다른 축을 정점 번호라고 생각하면 이해가 쉽습니다. 위치와 법선은 서로 다른 데이터이며, 공간이나 인코딩 규칙이 어긋나면 형태나 조명이 깨집니다. 텍스처 용량은 정점 수와 프레임 수가 늘수록 커집니다. GPU에서 보이는 움직임에 맞춰 정밀한 충돌도 계산해야 한다면 별도의 충돌 근사나 게임 로직이 필요합니다.

#### 내 프로젝트에서 확인하기

원통을 세 포즈에서 구부린 뒤 같은 정점 순서로 위치를 저장합니다. 두 포즈 사이를 보간하고, 정점 번호 하나를 바꿔 면이 찢어지는 이유를 살펴보세요. 카메라가 움직일 때 바운딩 박스 때문에 일부가 일찍 사라지는지도 확인합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/v1huWJITvx0)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 스톰빌 성의 동선 — 폭과 고저차가 바꾸는 판단

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81228c95d97f5b39196c)

<video source="https://www.youtube.com/watch?v=rTmhf9OFIgE" />

뜰에서 중요한 정보는 멀리 보이는 출구입니다. 코너가 있는 복도에서는 다음 모퉁이 뒤, 지붕에서는 아래 착지점이 먼저입니다. 같은 성 안에서도 공간이 달라지면 캐릭터가 수행하는 행동의 순서가 바뀝니다.

#### 무엇이 달라지는가

1. 뜰에서 방향 선택
2. 복도에서 앞 확인
3. 옥상에서 아래와 착지면 확인

벽과 고저차는 경로의 폭만 바꾸지 않습니다. 카메라에 들어오는 정보의 시간도 바꿉니다. 위험을 코너 뒤에 숨기는 경우 소리나 빛으로 접근 단서를 줄 수 있고, 낙하가 필요한 경우 내려다볼 자리와 착지면을 먼저 보여 주는 편이 읽기 쉽습니다. 공간 변화마다 새 장식을 붙이기 전에 판단이 실제로 바뀌는지 보세요.

#### 내 프로젝트에서 확인하기

연속된 뜰·복도·발판을 회색 블록으로 만듭니다. 바닥을 보기 시작하는 시점과 첫 정지 위치를 기록하세요. 경계가 불명확하면 카메라 높이와 발판 위치를 각각 바꿔 비교합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/rTmhf9OFIgE)
- [프롬소프트웨어의 오픈 필드·모션 발표 · CEDEC+KYUSHU](https://www.cedec-kyushu.jp/2022/session/05.html)

---

### 애니메이션 이벤트 — 손동작·투사체·소리를 같은 타이밍에 맞추기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e818cae04cafe6e65384e)

<video source="https://www.youtube.com/watch?v=942oFT_ThWs" />

손이나 지팡이가 움직이기도 전에 투사체가 화면에 나오면 같은 주문으로 연결돼 보이기 어렵습니다. 캐릭터의 자세 변화에 맞춰 이벤트를 배치하면 무엇이 발사를 일으켰는지 읽힙니다.

#### 무엇이 달라지는가

1. 준비 모션 시작
2. 발사 표시에서 손 소켓 확인
3. 효과와 소리를 내고 회복

이벤트는 애니메이션의 특정 시점에 닿았을 때 호출할 신호입니다. 예를 들어 같은 신호에서 손 소켓에 섬광을 붙이고 투사체 스폰을 요청합니다. 판정의 결정 권한은 게임 로직에 두고, 이펙트·소리는 상태와 동기화하세요. 스킬을 취소하거나 클립을 교체할 때 신호가 빠지거나 두 번 전달되는 경우를 별도로 시험합니다.

#### 내 프로젝트에서 확인하기

같은 클립에서 발사 이벤트를 준비·정점·회복에 각각 두고 영상을 녹화합니다. 느린 재생으로 손의 방향과 생성 위치를 보고, 정상 속도에서 이유 없이 미리 나가거나 늦는 인상이 생기는지 비교하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/942oFT_ThWs)
- [타이밍 이벤트 구현 문서 · Epic Games](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-notifies-in-unreal-engine)

---

### 내비게이션 메시 — 바위 뒤로 움직인 목표 따라가기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e811ea648faac1ee42640)

<video source="https://www.youtube.com/watch?v=OEBLanCLDsI" />

적이 목표 좌표만 향하면 가운데 바위에 막힙니다. 내비게이션 메시(NavMesh)는 걸을 수 있는 바닥 영역과 그 사이의 연결을 표현합니다. 적은 이 정보를 바탕으로 현재 목표에 닿는 경로를 찾습니다.

#### 무엇이 달라지는가

1. 걷는 바닥 계산
2. 연결된 면에서 경로 탐색
3. 경로 따라 이동
4. 목표가 바뀌면 갱신

경로 탐색은 연결된 구역을 찾고, 조향과 이동은 실제 캐릭터를 움직이는 단계입니다. 에이전트 반지름이 너무 작게 설정되면 길은 있다고 보고해도 큰 적은 통과하지 못합니다. 점프나 낙하처럼 일반 보행과 다른 이동에는 명시적 연결을 두고, 해당 유형의 적이 사용할 수 있는지 검사합니다.

#### 내 프로젝트에서 확인하기

바위 양옆에 폭이 다른 통로를 만듭니다. 작은 적과 큰 적의 반지름을 따로 설정하고 목표를 오른쪽에서 왼쪽으로 바꾸세요. 메시 표시와 실제 이동을 비교하면 탐색 오류와 이동 오류를 구분할 수 있습니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/OEBLanCLDsI)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 넓은 맵의 QA — 실패 위치를 다시 재현하는 순회 기록

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81528213f71ec1787fce)

<video source="https://www.youtube.com/watch?v=s-NVurwRfU4" />

플레이 테스트는 탑 사이를 오가고 싶다는 제안을 얻는 데 적합합니다. 자동 순회는 같은 조건을 반복해 추락·끊김·프레임 저하가 난 위치를 모으는 데 적합합니다. 두 방식은 같은 지도에서도 서로 다른 질문에 답합니다.

#### 무엇이 달라지는가

1. 경로와 빌드 고정
2. 좌표·상태·프레임 기록
3. 이상 지점 다시 이동
4. 수정 전후 비교

위치만 남기면 재현이 안 될 수 있습니다. 좌표계와 월드 셀, 시야 방향, 이동 수단, 스폰 위치, 빌드 버전을 같이 남기세요. 프레임 시간 급등이 보였다면 CPU와 GPU 중 어느 쪽 병목인지 보고, 다시 갈 때 콜드 캐시와 이미 로드된 상태도 구분합니다.

#### 내 프로젝트에서 확인하기

좁은 다리와 월드 경계를 지나는 고정 경로를 정합니다. 순회 결과에서 프레임 시간이 가장 길었던 좌표에 게임을 다시 띄우고, 수동으로 같은 방향과 속도로 지나며 재현되는지 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/s-NVurwRfU4)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 낮과 밤의 조명 — 하늘·바닥·안개를 함께 바꾸기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81e1a820c78731b7597f)

<video source="https://www.youtube.com/watch?v=SSu5F6KxGZs" />

하늘만 주황색인데 바위와 안개가 여전히 정오처럼 밝으면 서로 다른 장면을 합친 것처럼 보입니다. 시간 상태를 여럿 두고 그에 맞춰 빛과 대기의 표현을 이어야 공간이 하나로 읽힙니다.

#### 무엇이 달라지는가

1. 대표 시간대 상태 정의
2. 태양·환경광·안개를 함께 갱신
3. 중간 시간에서 확인

태양의 방향 변화는 그림자의 방향에, 태양과 하늘의 색은 직사광과 그늘의 색 관계에 영향을 줍니다. 자동 노출은 이 차이를 크게 숨기거나 드러낼 수 있으므로 비교에서 우선 고정한 뒤 플레이 설정에서도 다시 봅니다. 양쪽 설정이 같은 값으로 보간돼도 해가 지평선 아래로 가는 순간처럼 임계점은 따로 점검해야 합니다.

#### 내 프로젝트에서 확인하기

카메라와 재질을 고정하고 하늘색만 바꾼 경우, 조명·안개까지 같이 바꾼 경우를 나란히 찍습니다. 시간대를 빨리 넘겼을 때 밝기나 배경 안개가 불연속적으로 튀는지 녹화로 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/SSu5F6KxGZs)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 공격 예고 — 라단의 자세에서 회피 시점을 읽는 법

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e811c8014dbf4ab66ff0b)

<video source="https://www.youtube.com/watch?v=-pnn2GOaoF0" />

때린 순간을 보고 회피하면 늦습니다. 라단처럼 큰 적의 공격을 볼 때 무기가 움직이기 전 몸이 어느 방향으로 힘을 모으는지부터 보면 반응에 쓴 단서를 찾아낼 수 있습니다.

#### 무엇이 달라지는가

1. 준비 자세 관찰
2. 공격 범위와 시점 예측
3. 회피
4. 회복 구간 확인

공격 예고(Telegraph)는 준비 동작, 소리, 무기 방향으로 다음 위험을 알려 줍니다. 단서가 너무 비슷한 두 공격이 전혀 다른 타이밍에 닿으면 처음 보는 플레이어에게 혼란을 줄 수 있습니다. 반대로 모든 공격을 같은 박자로 만들면 판단이 줄어듭니다. 지연 공격이라도 처음 드는 자세와 휘두르기 직전의 변화를 구분할 수 있는지 확인합니다.

<image source="notion-file-block://4490b1ff-a61e-8122-9d09-f2661a3dce1e/1000b1fd-1c24-4a67-ad72-9ccc490978bb?space_id=cc7962ab-bf9b-46ae-bfcc-f6a88421e46b&name=attack-telegraph.svg">
준비 자세에서 위험을 읽고 공격이 닿기 전에 반응합니다. 막대의 길이는 설명용입니다.
</image>

#### 내 프로젝트에서 확인하기

장식 이펙트를 끄고 공격의 준비·진행·회복에 표식을 넣습니다. 참가자가 어느 순간에 눌렀는지와 실제 판정 시점을 기록하고, 반복 시도 후 예측을 배웠는지 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/-pnn2GOaoF0)
- [프롬소프트웨어의 오픈 필드·모션 발표 · CEDEC+KYUSHU](https://www.cedec-kyushu.jp/2022/session/05.html)

---

### 식생 배치 — 청해안 꽃밭에서 길을 남기는 법

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8175a160dcc353e87761)

<video source="https://www.youtube.com/watch?v=WLDq7RuwJ1M" />

멀리 보이는 꽃밭은 하나의 색 덩어리로 먼저 읽힙니다. 걸어서 다가오면 개별 꽃과 길의 가장자리가 보입니다. 영상은 광범위한 식생 배치와 중요한 자리의 수작업 조정을 함께 다룹니다.

#### 무엇이 달라지는가

1. 기본 밀도 배치
2. 이동 경로와 주요 시야에 마스크
3. 중요한 가장자리만 손으로 조정

자동 배치는 바탕을 빠르게 만들지만 입구를 덮거나 중요한 실루엣을 가릴 수 있습니다. 길 중앙에는 낮은 밀도를, 가장자리에는 군집을 주면 흐름이 유지됩니다. 카메라가 멀어져 작은 꽃 모양을 구분하기 어려울 때는 색과 밀도 같은 큰 특징을 유지하고 상세도를 줄일 수 있습니다.

#### 내 프로젝트에서 확인하기

같은 지형에서 전체를 균일하게 채운 버전과 경로 마스크를 추가한 버전을 비교합니다. 출발점에서 어디가 길인지, 낮은 카메라에서도 입구가 보이는지, 멀어질 때 꽃밭이 갑자기 사라지지 않는지 봅니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/WLDq7RuwJ1M)
- [프롬소프트웨어의 오픈 필드 개발 발표 · CEDEC](https://cedec.cesa.or.jp/2022/session/detail/193.html)

---

### 뷰포인트 설계 — 걸어가는 동안 목적지가 가려지는지 확인하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e815e8912ce741e9e8641)

<video source="https://www.youtube.com/watch?v=_DTvR5YQOGw" />

한 장의 풍경 사진이 좋아도 이동 도중 탑이 기둥 뒤로 사라지면 길을 고르는 순간에 필요한 정보를 놓칩니다. 배경 제작에서는 어느 자리에서 무엇이 보이는지 경로를 따라 확인해야 합니다.

#### 무엇이 달라지는가

1. 입구·갈림길·도착점의 카메라 표시
2. 목표의 가림 조사
3. 앞 장애물 한 곳 조정

가림은 다음 장면을 늦게 드러내는 연출에도 쓰입니다. 수정이 필요한 것은 방향을 정할 때 이미 보여 주기로 한 목표가 우연히 가려지는 경우입니다. 카메라 높이와 화각, 걷는 경로가 다를 수 있으니 정면 한 지점 외에 옆으로 돌아 들어오는 접근도 봅니다.

#### 내 프로젝트에서 확인하기

갈림길 앞 기둥 하나를 다른 위치로 옮긴 뒤, 같은 경로를 겹쳐 녹화합니다. 탑이 처음 보이는 지점과 사라지는 지점을 지도에 표시하고, 경로 선택 전에 필요한 단서를 볼 시간이 있었는지 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/_DTvR5YQOGw)
- [프롬소프트웨어의 오픈 필드·모션 발표 · CEDEC+KYUSHU](https://www.cedec-kyushu.jp/2022/session/05.html)

---

### 열린 필드와 레거시 던전 — 같은 이동에 다른 질문 주기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e815a824dd854a74177d0)

<video source="https://www.youtube.com/watch?v=ZBhsmYi3PHw" />

들판에서는 어느 목표로 갈지가 큰 선택입니다. 좁고 여러 층이 이어진 성에서는 바로 앞 적을 피하고 어디로 내려갈지가 중요해집니다. 엘든 링은 두 공간을 이어 탐험의 판단 범위를 바꿉니다.

#### 무엇이 달라지는가

1. 먼 목표와 방문 순서 선택
2. 던전 입장
3. 근거리 경로와 위험 해결
4. 다시 열린 공간

열린 공간에 목표만 멀리 두면 중간 이동이 길어질 수 있습니다. 반대로 실내에서 모든 방향을 가려 버리면 자신이 어디에 있는지 판단하기 어렵습니다. 바깥은 중간 랜드마크로 끊고, 안에서는 창문과 지름길처럼 공간 관계를 확인할 단서를 둘 수 있습니다.

#### 내 프로젝트에서 확인하기

두 사거리와 한 건물로 시제품을 만듭니다. 밖에서 어느 입구를 택했는지, 안에서는 어느 순간 경로를 잃는지 각각 기록하세요. 같은 질문을 두 공간에 적용하면 차이가 잘 드러나지 않습니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/ZBhsmYi3PHw)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 환경 스토리텔링 — 과거 설정을 플레이어가 발견하는 흔적으로 바꾸기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e810a8a58c6239960a48a)

<video source="https://www.youtube.com/watch?v=W6YX6LuNrmo" />

엘든 링의 협업에서 과거 신화는 현재 인물과 사건을 만드는 배경으로 쓰였습니다. 플레이어는 과거 설정집을 먼저 읽지 않아도 지금의 공간과 인물에 남은 흔적으로 무슨 일이 있었는지 짐작할 수 있습니다.

#### 무엇이 달라지는가

1. 과거의 사건 한 가지
2. 현재 장면에 남은 변화
3. 플레이어가 발견하고 연결할 두 단서

예를 들어 설명용 가정으로, 버려진 길에서 안으로 기울어진 바리케이드와 반대편에 놓인 운반 수레를 보여 줄 수 있습니다. 물건을 예쁘게 배치하는 것과 추론할 관계를 배치하는 것은 다릅니다. 두 단서가 같은 정보를 반복하는지, 각각 다른 부분을 밝혀 연결을 돕는지 확인합니다.

#### 내 프로젝트에서 확인하기

대사 없이 작은 작업장에 단서 두 개를 배치합니다. 첫 플레이어에게 무슨 일이 있었다고 생각하는지 물어보세요. 여러 해석이 가능한지와 최소한의 사건 방향이 전해졌는지를 각각 기록합니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/W6YX6LuNrmo)
- [발표 자료 · 반다이남코](https://www.bandainamcoent.com/news/an-adventure-awaits-the-brave-and-gallant-in-elden-ring)

---

### 초반 강적 배치 — 트리 가드 곁에 우회로를 열어 두기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81f1b969e47f5b2251fb)

<video source="https://www.youtube.com/watch?v=0MOQxMIBw3c" />

게임 초반 필드의 트리 가드는 지금 싸울 수도, 지나쳐 다른 장소를 찾아갈 수도 있는 강적입니다. 전투가 어려워도 여정 자체가 멈추지 않으려면 우회로가 실제로 접근 가능해야 합니다.

#### 무엇이 달라지는가

1. 강적 발견
2. 전투 또는 우회 판단
3. 가까운 다른 발견에 도착

우회로가 화면에 보여도 적의 추격 범위가 전체 길을 덮거나 출구가 불명확하면 실질적인 선택이 줄어듭니다. 위험을 남기면서 다른 곳으로 갈 수 있게 하려면 적의 활동 범위와 가장 가까운 안전 지점을 함께 배치하세요. 우회 끝에 빈 공간만 있으면 나중으로 미루는 선택도 보상을 잃습니다.

#### 내 프로젝트에서 확인하기

같은 강적을 다리 위와 들판 한가운데에 각각 배치합니다. 첫 조우에서 참가자가 어디까지 싸우고 어느 순간 우회를 발견하는지 비교합니다. 돌아올 생각을 했는지도 물어보세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/0MOQxMIBw3c)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 기승과 점프 — 이동 시간과 갈 수 있는 경로를 따로 설계하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8193a613df54a970e54f)

<video source="https://www.youtube.com/watch?v=zHAegytZlQs" />

말에 올라 같은 길을 빨리 달리는 것과, 점프로 턱을 넘어 지름길이 생기는 것은 다른 변화입니다. 맵 설계에서는 이동 시간과 두 위치가 연결되는 조건을 따로 봐야 합니다.

#### 무엇이 달라지는가

1. 같은 목적지 고정
2. 도보와 기승의 시간 비교
3. 점프의 착지로 새 연결 확인

속도를 늘리면 기존 길이 짧게 느껴집니다. 점프가 새로운 경로를 만들려면 캐릭터가 기준을 넘고 안전하게 착지한 뒤 계속 이동할 수 있어야 합니다. 점프 높이만 높여도 바깥으로 빠지거나 충돌면에 걸리면 새 동선이 되지 않습니다. 일반 이동, 기승, 점프에서 접근 가능한 장소를 따로 표로 정리할 수 있습니다.

#### 내 프로젝트에서 확인하기

같은 얼개를 놓고 우회로의 시간을 재고, 턱을 넘은 경우 낙하 지점과 다음 이동을 표시합니다. 빠른 이동 중에도 지름길을 판단할 수 있도록 진입 단서가 보이는지 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/zHAegytZlQs)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 전투 자유도 — 같은 보스에 다른 준비를 적용할 수 있게 하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8187bb63f037b5fe631d)

<video source="https://www.youtube.com/watch?v=0Pf1E9xlemc" />

같은 상대라도 접근해서 공격할 때와 거리를 두고 싸울 때 필요한 위치와 타이밍이 달라집니다. 엘든 링의 사례에서 지도상의 경로 선택과 전투 접근의 선택은 각각 다른 자유를 줍니다.

#### 무엇이 달라지는가

1. 같은 보스와 경기장 설정
2. 근접·거리 유지 접근 비교
3. 각 접근에서 바뀐 위험 기록

전술이 서로 다르려면 버튼 이름만 달라서는 부족합니다. 근접은 특정 회복 구간에 접근해야 하고, 거리를 유지하는 방식은 장애물과 공격 판정에 영향을 받을 수 있습니다. 어느 방법이 모든 조건에서 이기면 실제 선택이 줄어듭니다. 보스의 패턴마다 서로 다른 방식으로 문제를 풀 여지가 있는지 보세요.

#### 내 프로젝트에서 확인하기

무기 두 종류로 같은 보스의 한 패턴을 반복합니다. 안전한 거리, 공격 가능한 횟수, 실패 원인을 표에 남기세요. 이 비교는 무기 DPS 순위를 고르는 실험과 목적이 다릅니다.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/0Pf1E9xlemc)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 발견 순서 — 같은 지도로 서로 다른 모험을 만들기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81928190d6ef2be93cd1)

<video source="https://www.youtube.com/watch?v=Hdw4rH31GQQ" />

같은 갈림길에서 한 사람은 유적을 먼저 보고 다른 사람은 탑부터 봅니다. 둘 다 결국 같은 장소를 방문하더라도 먼저 얻은 정보가 다음 장소를 판단하는 기준을 바꿉니다.

#### 무엇이 달라지는가

1. 공통 출발점
2. 유적이나 탑을 먼저 방문
3. 처음 얻은 단서로 다음 목표 해석

선택지를 많이 두어도 순서가 행동이나 이해에 영향을 주지 않으면 경험의 차이는 작습니다. 유적에서 새로운 도구를 얻거나 탑에서 지형 관계를 먼저 읽는 식으로 첫 방문의 결과가 다음 판단에 쓰이게 설계할 수 있습니다. 어떤 순서에서도 필수 진행을 막는 의존성이 생기지 않는지 점검합니다.

#### 내 프로젝트에서 확인하기

테스트 참가자 절반은 탑, 절반은 유적에서 시작하게 합니다. 방문 순서를 숨긴 채 각자가 설명하는 모험의 첫 목표와 다음 행동을 받아, 정보가 실제로 쓰였는지 비교하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/Hdw4rH31GQQ)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 레벨 변경 리뷰 — 벽 하나가 이동·카메라·AI에 미치는 영향

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81fcb44dd49ede8ffd76)

<video source="https://www.youtube.com/watch?v=saNDjy-u7k0" />

통로 폭을 바꾸면 캐릭터는 통과해도 카메라가 구석에서 밀리거나 적이 경로를 잃을 수 있습니다. 영상은 제작 중 팀의 소통과 함께, 여러 담당자가 같은 변경을 플레이로 대조해야 하는 이유를 보여 줍니다.

#### 무엇이 달라지는가

1. 바꾼 위치와 버전 공유
2. 이동·카메라·적 경로 함께 시험
3. 결과와 재현 단계 기록

공유 메시지는 좌표, 이전 버전, 바꾼 이유, 예상 영향, 다시 확인할 동선을 담으면 재현에 도움이 됩니다. 벽 시각 모델, 충돌 데이터, 내비메시가 같은 변경을 반영했는지는 각각 확인합니다. 좁은 길이 넓어지면 기능 오류는 사라졌어도 원래 전투가 의도한 거리가 변할 수 있습니다.

#### 내 프로젝트에서 확인하기

단순한 모서리를 고친 뒤 정면·사선 이동, 목표 고정 카메라, 큰 적의 통행을 한 번씩 재현합니다. 변경과 상관없는 문제를 섞지 않도록 이전 버전에서도 같은 경로를 지나 보세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/saNDjy-u7k0)
- [미야자키 히데타카 인터뷰 · GamesRadar+](https://www.gamesradar.com/elden-ring-fromsoftware-hidetaka-miyazaki-interview/)

---

### 실패 후 동선 — 다른 곳에서 준비하고 다시 도전할 수 있게 하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81ae8531e4eebb86be65)

<video source="https://www.youtube.com/watch?v=qcTNMQtEDRk" />

강적에게 진 플레이어에게는 다시 도전하거나 다른 장소에서 준비한 뒤 돌아오는 선택이 있습니다. 초반 강적을 어디에 놓을지와 함께 실패 이후 무엇을 볼 수 있는지도 설계해야 합니다.

#### 무엇이 달라지는가

1. 실패 위치 확인
2. 다른 목표를 발견
3. 장비·정보·경험을 얻음
4. 돌아와 새 방식 시도

도전 전 우회가 길의 배치 문제라면, 도전 후 우회는 재도전의 이유를 남기는 문제입니다. 재시작 지점에서 다른 목적지가 보이고, 돌아오기도 쉽다면 실패 뒤의 흐름이 이어집니다. 쉬운 해결책을 강제로 지급하지 않고도 공간, 장비 선택, 기존 공격 패턴에 대한 학습을 준비로 활용할 수 있습니다.

#### 내 프로젝트에서 확인하기

같은 보스 앞에 처음 바로 돌아오게 하는 버전과 작은 탐험지로 이어지는 버전을 만듭니다. 실패 후 다음 행동과 복귀 여부를 기록하고, 다른 장소에서 바뀐 준비가 재시도에 쓰였는지 확인하세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/qcTNMQtEDRk)
- [미야자키 히데타카 인터뷰 · PlayStation.Blog](https://blog.playstation.com/2022/01/28/an-interview-with-fromsoftwares-hidetaka-miyazaki)

---

### 프로토타입 회고 — 실패에서 배운 조건을 다음 작업에 남기기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81db9067c2ff2dccec38)

<video source="https://www.youtube.com/watch?v=1sgr-yYQEec" />

통로에서 캐릭터가 끼었던 문제를 해결한 뒤 결과 모양만 남기면, 왜 그만한 폭이 필요한지 다음 사람이 알기 어렵습니다. 영상은 팀에 쌓인 지식이 다음 작품에서도 쓰이려면 실패 과정 자체가 남아야 한다는 사례를 제시합니다.

#### 무엇이 달라지는가

1. 재현 조건
2. 비교했던 선택지
3. 해결을 확인한 테스트
4. 다음 장면에서 재사용

회고에서 사람의 평가와 설계 조건의 확인을 분리하세요. 캡슐 반지름, 접근 각도, 카메라 모드처럼 재현할 수 있는 자료가 있으면 같은 통로를 만들 때 당시 답을 무작정 복사하지 않아도 됩니다. 다른 캐릭터의 크기가 달라졌다면 이전 수치 대신 이전 검증 절차를 다시 적용해야 합니다.

#### 내 프로젝트에서 확인하기

팀이 해결한 버그 하나를 골라 이전 화면, 실패 조건, 최종 테스트를 짧게 정리합니다. 작업에 참여하지 않은 사람에게 같은 조건을 재현해 달라고 해 기록에 빠진 값이 있는지 확인하세요.

실제로 기록할 때는 관찰한 증상과 가정한 원인을 다른 줄에 씁니다. 통로 폭을 넓혀 해결한 것처럼 보여도, 재시험에서 카메라 모드나 캐릭터 속도까지 동시에 바뀌었다면 원인이 무엇인지 확신하기 어렵습니다. 다시 확인하려면 조건을 하나씩 되돌려 재현해 보세요.

#### 자료

- [얌얌코딩 영상](https://www.youtube.com/shorts/1sgr-yYQEec)

---

## 그래픽스·AI

### AI 게임 6개로 보는 제작 방식 — 무엇을 만들고 누가 검증했을까?

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8116b839f5d0275b9e8d)

<video source="https://www.youtube.com/watch?v=-mAIFr3z394" />

AI로 만든 게임이라고 해도 코드, 그림, 애니메이션, 사운드 중 어디에 도구를 사용했는지에 따라 작업이 달라집니다. 영상의 여섯 작품을 <b>실행 환경</b>, <b>도구를 쓴 자리</b>, <b>만들었다고 말하는 범위</b>로 나누면 내 프로젝트에서 무엇을 시험할지 정할 수 있습니다. 개발 기간과 도구는 영상 제작 당시 제작자가 공개한 기록을 기준으로 읽습니다.

#### 여섯 작품의 실행과 제작

| 영상 | 실행 환경과 기반 | 확인할 제작 과정 |
| --- | --- | --- |
| [00:29 · I Just Wanted to Fish](https://www.youtube.com/watch?v=-mAIFr3z394&t=29s) | PC · Unity | Claude Opus와 Blender를 활용한 낚시 게임. 제작자가 배치와 모델·동작의 수정 방향을 정했습니다. 영상에는 거의 3주 작업 시점이 소개됩니다. |
| [01:17 · Emberfall — Luminati](https://www.youtube.com/watch?v=-mAIFr3z394&t=77s) | 브라우저 · Three.js | 도트풍 캐릭터와 회전 가능한 공간. 플레이에서 이동하고 편집기에서 지형·배치·조명을 수정합니다. 개발 기간과 모델 버전은 확인되지 않았습니다. |
| [01:57 · Nightshoal](https://www.youtube.com/watch?v=-mAIFr3z394&t=117s) | 다운로드 · Godot | 코드·그래픽·소리 작업에 AI를 활용한 사례. 영상은 11주 차 작업 보고를 다루며, 현재 배포 페이지는 Windows·macOS·Linux를 안내합니다. |
| [02:29 · VECTOR](https://www.youtube.com/watch?v=-mAIFr3z394&t=149s) | 브라우저 · Three.js | 기체 조작과 트랙의 성능 문제가 중요한 사례. 제작 기록에는 WebGPU와 WebGL 2 경로가 나옵니다. 모델 버전과 작업 기간은 확인되지 않았습니다. |
| [03:05 · AUGURY](https://www.youtube.com/watch?v=-mAIFr3z394&t=185s) | 브라우저 · Phaser | 동시에 행동을 고르는 대전. DreamLayer로 만든 그림은 크기·색·레이어를 조정해 게임 화면에 넣었습니다. |
| [03:46 · Rally Road Rash](https://www.youtube.com/watch?v=-mAIFr3z394&t=226s) | 브라우저 · Sandscape | 제작자가 Opus와 Astra를 나누어 쓰고 레벨을 편집했습니다. 약 3일은 초기 버전을 두고 밝힌 기간입니다. |

#### 같은 낚시라도 먼저 검증할 것은 다르다

I Just Wanted to Fish의 영상에서는 낚싯대를 드리우기 전에 물속 물고기가 읽히는지 볼 수 있습니다. 이런 장면은 지형, 물의 투명도, 모델 배치가 같이 작동해야 합니다. Nightshoal은 항해와 귀환, 가지고 돌아가는 화물의 가치처럼 이어진 판단을 제공합니다. 낚시에 성공하는 한 장면이 완성돼도, 밤까지 머물렀다가 항구로 돌아오는 흐름이나 인벤토리가 가득 찬 상태는 따로 테스트해야 합니다.

#### 생성된 결과를 플레이 가능한 자산으로 바꾸기

AUGURY의 경우 그림을 만드는 순간과 전투 중 상대의 행동이 읽히는 순간 사이에 작업이 있습니다. 캐릭터와 배경을 분리하고, 기준 위치를 잡고, 동작을 겹쳐도 뜻이 통하는지 확인합니다. VECTOR도 모델 형태가 만들어진 뒤 카메라가 코너에서 얼마나 먼저 돌아가는지, 다른 브라우저에서 입력과 프레임이 안정적인지는 별도 검증 대상입니다. 이런 작업을 기록해야 도구가 덜어 준 부분과 사람이 해결한 부분이 구분됩니다.

기간 비교에는 완료 기준을 같이 적습니다. <b>조작 한 가지가 되는 초기 버전</b>, <b>여러 기능이 연결된 진행판</b>, <b>배포와 수정까지 이루어진 출시판</b>은 서로 다른 시점입니다. Opus 같은 제품군 이름만 밝혀졌다면 구체 모델 버전을 덧붙일 근거는 없습니다.

#### 작게 시험하기

레이싱을 만든다면 트랙 한 구간과 코너 하나를 정합니다. 모델 생성이나 UI 제작과 독립적으로 같은 입력에서 항상 코너를 완주할 수 있는지 먼저 봅니다. 그 뒤 자동 생성한 모델과 원래 박스를 번갈아 끼워 충돌, 카메라, 표지판 인식에 어떤 문제가 생기는지 기록하세요. 다른 브라우저로도 같은 절차를 한 번 돌려 보면 도구보다 환경이 문제인 경우를 찾기 쉽습니다.

#### 게임과 제작자 기록

- [I Just Wanted to Fish · Steam](https://store.steampowered.com/app/5350560/I_Just_Wanted_to_Fish/) · [제작자 기록](https://www.reddit.com/r/aigamedev/comments/1x5w5pk/i_made_this_cozy_fishing_game_solo_with_claude/)
- Emberfall — Luminati · [게임](https://broad-grass-ea4b.supportinfo-593.workers.dev/game) · [레벨 에디터](https://broad-grass-ea4b.supportinfo-593.workers.dev/editor)
- [Nightshoal · itch.io](https://profactor.itch.io/nightshoal) · [11주 차 제작 기록](https://www.reddit.com/r/ClaudeAI/comments/1x3ttzl/week_11_of_making_my_fishing_game_with_the_help/)
- [VECTOR · Wavedash](https://wavedash.com/games/vector-anti-gravity-racing) · [제작자 기록](https://www.reddit.com/r/threejs/comments/1wwigsb/vector_antigravity_racing/)
- [AUGURY · itch.io](https://sybiote.itch.io/augury-duel)
- [Rally Road Rash · Sandscape](https://sandscape.app/play?g=3UpDloEh) · [제작자 기록](https://www.reddit.com/r/aigamedev/comments/1x1lkiu/made_a_road_rash_x_dirt_mashup_in_about_3_days/)

---

### 게임 조명의 진화 — 둠의 밝기에서 포워드·디퍼드까지

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8137ab98c9a56eba0132)

<video source="https://www.youtube.com/watch?v=4FW-_taYkSA" />

카메라가 복도를 돌아서면 어두운 구역에서 밝은 마당이 나타납니다. 움직이는 캐릭터가 거기에 들어가면 몸에도 빛이 닿아야 합니다. 이를 만들 때는 <b>어떤 표면이 보이는지, 빛이 닿는지, 그 표면이 빛을 어떻게 반사하는지</b>를 나눠 생각하면 쉽습니다. 게임마다 달라진 것은 이 질문에 답하는 데 쓸 데이터를 언제 어디에 저장할지입니다.

#### 둠에서 퀘이크까지 — 어두운 구역과 표면 위의 명암

[03:59 · 둠의 구역 밝기](https://www.youtube.com/watch?v=4FW-_taYkSA&t=239s)에서 서로 다른 방의 벽과 바닥을 비교해 보세요. 섹터는 높이와 텍스처, 밝기 등 일정한 속성을 공유하는 공간 단위입니다. 둠의 밝기 수준과 색상표를 조합하면 같은 벽 무늬로도 방의 밝기 차이를 낼 수 있습니다. 캐릭터가 벽 앞에 보이는지를 결정하는 가시성 계산은 별개의 문제입니다.

[05:30 · 퀘이크의 라이트맵](https://www.youtube.com/watch?v=4FW-_taYkSA&t=330s)에서는 벽 하나 안에서도 모서리와 조명 근처의 밝기가 다릅니다. \*\*라이트맵(Lightmap)\*\*은 표면 곳곳에서 계산한 조명 결과를 저장하는 텍스처입니다. 정적 광원과 지형의 관계를 미리 계산하는 베이킹을 거치면 실행 중에는 표면을 그릴 때 결과를 읽어 올 수 있습니다. 문짝이나 광원이 움직이는 경우처럼 베이크한 조건이 달라지면 다른 조명 계산을 더해야 합니다.

#### 빛 방향과 그림자를 다루는 두 질문

[17:21 · Source 엔진의 방향별 라이트맵](https://www.youtube.com/watch?v=4FW-_taYkSA&t=1041s)에서는 표면 방향에 따라 저장된 조명 성분을 다르게 섞습니다. 예를 들어 같은 벽에서 한 픽셀의 노말은 왼쪽을, 이웃 픽셀은 위쪽을 향한다고 합시다. 런타임에 각 노말이 기준 방향들을 얼마나 향하는지 비교하면 두 픽셀의 조명 반응이 달라집니다. Valve의 구현은 탄젠트 공간의 정해진 방향 기저를 사용합니다. 화면의 화살표는 그 원리를 보여 주는 도식입니다.

[28:10 · 섀도 맵](https://www.youtube.com/watch?v=4FW-_taYkSA&t=1690s)은 광원에서 먼저 보이는 표면의 깊이를 저장합니다. 어두운지 판단할 지점을 광원 좌표로 옮겼을 때 저장된 깊이보다 더 뒤에 있다면, 그 앞에 빛을 막는 표면이 있다는 뜻입니다. 카메라 가까운 곳에 더 자세한 깊이 정보가 필요하면 화면에서 멀어지는 범위별로 섀도 맵을 나누는 \*\*캐스케이드 섀도 맵(Cascaded Shadow Maps, CSM)\*\*을 쓸 수 있습니다. 범위를 나누는 위치와 경계가 움직일 때의 안정성도 확인해야 합니다.

#### 포워드와 디퍼드 — 조명 계산을 언제 적용할까?

<image source="notion-file-block://4470b1ff-a61e-81cd-a034-fc946ae51f1e/0c0b1e82-747f-4261-ab60-a1b03893f2ed?space_id=cc7962ab-bf9b-46ae-bfcc-f6a88421e46b&name=forward-deferred.svg" />

그림은 기하를 그릴 때 조명을 적용하는 포워드와, 화면에 보이는 재질 정보를 먼저 기록하는 디퍼드의 기본 흐름을 비교합니다.

[33:40 · 포워드와 디퍼드](https://www.youtube.com/watch?v=4FW-_taYkSA&t=2020s)에서 같은 장면에 빛을 여러 개 놓고 비교합니다. \*\*포워드 렌더링(Forward Rendering)\*\*은 물체를 그리는 과정에서 그 표면의 조명값을 계산합니다. 한 표면에 기여하는 조명 목록이 짧다면 구현과 렌더 경로가 간결합니다. 표면마다 모든 광원을 검사할 필요는 없으며, 타일이나 클러스터에 따라 광원 목록을 좁히는 포워드 방식도 있습니다.

\*\*디퍼드 셰이딩(Deferred Shading)\*\*은 불투명 표면의 깊이와 노말, 재질 값 등을 먼저 <b>G-buffer</b>에 기록하고 다음 패스에서 조명을 적용합니다. 화면에 최종으로 남는 표면을 기준으로 여러 조명을 계산하기 편합니다. 그 대가로 중간 버퍼의 저장 공간과 대역폭이 필요하고, 겹쳐 보이는 투명 표면은 보통 별도 경로에서 처리합니다. SSAO처럼 화면 정보로 주변 차폐를 근사하는 효과도 표면 바깥의 정보나 화면 밖 물체는 제한적으로만 반영합니다.

#### 직접 확인하기

1. 같은 벽과 구체를 만들고 광원을 옆으로 옮깁니다. 베이크된 무늬와 움직이는 빛이 각각 어느 쪽에 반영됐는지 확인합니다.
2. 벽과 조명 사이에 막대를 넣고 그림자 맵과 카메라의 깊이를 따로 봅니다. 어느 깊이 비교가 그늘을 결정했는지 따라가세요.
3. 광원 수만 늘려 포워드·디퍼드의 GPU 시간과 렌더 타깃 사용량을 기록합니다. 겹치는 투명 물체를 추가한 버전도 같은 해상도에서 확인합니다.

#### 자료

- [Valve · Shading in Valve’s Source Engine](https://steamcdn-a.akamaihd.net/apps/valve/2006/SIGGRAPH06_Course_ShadingInValvesSourceEngine.pdf)
- [Epic Games · Forward Shading Renderer](https://dev.epicgames.com/documentation/en-us/unreal-engine/forward-shading-renderer-in-unreal-engine)
- [id Software · Doom 소스](https://github.com/id-Software/DOOM/tree/master/linuxdoom-1.10)

---

### 빛과 재질을 이해하는 PBR 실습 — 광속부터 BRDF까지

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81c19c99cf4e847969ec)

#### 강의 영상

<video source="https://www.youtube.com/watch?v=saEHAd9nzyA" />

<toggle heading="h3">
1\~4 · 빛과 광속

<b>1 · 빛이란 무엇인가</b>

<video source="https://www.youtube.com/watch?v=nPcTMaf2BY8" />

<b>2 · 조도와 휘도</b>

<video source="https://www.youtube.com/watch?v=xcxXlec1Hmg" />

<b>3 · 빛의 감쇠</b>

<video source="https://www.youtube.com/watch?v=Sh9sdR4hmo8" />

<b>4 · 광속</b>

<video source="https://www.youtube.com/watch?v=qo1rzqwNzxg" />
</toggle>

<toggle heading="h3">
5\~8 · 단위와 감쇠

<b>5 · 조도 측정</b>

<video source="https://www.youtube.com/watch?v=HP2CGw_Nakg" />

<b>6 · 휘도</b>

<video source="https://www.youtube.com/watch?v=WBIYna1Pud0" />

<b>7 · 빛의 세기</b>

<video source="https://www.youtube.com/watch?v=1RQOdtL_DnI" />

<b>8 · 감쇠 반경</b>

<video source="https://www.youtube.com/watch?v=g1C9CpEdhU4" />
</toggle>

<toggle heading="h3">
9\~12 · 환경광과 프레넬

<b>9 · 전역조명</b>

<video source="https://www.youtube.com/watch?v=6P77mHzRIts" />

<b>10 · 이미지 기반 라이팅</b>

<video source="https://www.youtube.com/watch?v=gke4K_bjFR4" />

<b>11 · 모든 것은 빛납니다</b>

<video source="https://www.youtube.com/watch?v=x0TgY3F_T5M" />

<b>12\~18 · 프레넬 효과</b>

<video source="https://www.youtube.com/watch?v=qcyxjJTx51c" />
</toggle>

<toggle heading="h3">
19\~20 · 난반사와 정반사

<b>19 · 난반사 BRDF</b>

<video source="https://www.youtube.com/watch?v=2StraePGSbk" />

<b>20 · 정반사 BRDF</b>

<video source="https://www.youtube.com/watch?v=JQo2DZpjSmc" />
</toggle>

같은 구가 한 장면에서는 플라스틱처럼, 다른 장면에서는 금속처럼 보입니다. 어떤 정보가 재질의 결과를 바꿨는지 보려면 <b>광원, 표면에 도착한 빛, 표면이 카메라 쪽으로 돌려보낸 빛</b>을 따로 확인하면 됩니다. 이 안내는 조명과 재질을 바꾸는 작은 실습으로 위의 강의를 연결합니다. 각 물리량의 유도와 전체 예제는 <mention url="https://app.notion.com/p/2ac0b1ffa61e80cc8115c8fc208234d8">물리기반 렌더링 이란 무엇인가(What is PBR)?</mention>에서 이어서 볼 수 있습니다.

#### 무엇을 바꾸는가

| 단계 | 방사량 기준으로 볼 값 | 광도측정에서 대응되는 말 |
| --- | --- | --- |
| 광원 전체가 내보냄 | Radiant Flux(복사속), W | Luminous Flux(광속), lm |
| 광원에서 특정 방향으로 나감 | Radiant Intensity(복사강도), W/sr | Luminous Intensity(광도), cd |
| 표면의 단위 면적에 들어옴 | Irradiance(복사 조도), W/m² | Illuminance(조도), lx |
| 면의 특정 방향으로 전달됨 | Radiance(복사 휘도), W/(m²·sr) | Luminance(휘도), cd/m² |

방사량(Radiometric Quantity)은 복사 에너지를 다룹니다. 광도측정(Photometry)은 사람의 표준 시감도 함수로 파장별 기여를 가중합니다. 따라서 W와 lm을 한 가지 숫자로 언제나 바꿀 수 있다고 보면 컬러 광원이나 파장이 다른 조명에서 계산이 어긋납니다.

#### 실습 1. 거리와 기울기를 따로 움직이기

구에 닿는 빛이 어떻게 바뀌는지 봅니다. 점광원처럼 작고 방향이 알려진 광원에서 광원의 복사강도를 Iₑ, 표면까지 거리를 r, 표면 법선과 광원 방향 사이의 각을 θ라 두면, 가려지지 않고 광원을 향한 표면의 복사 조도는 Eₑ = Iₑ·cosθ / r²로 표현할 수 있습니다. 거리만 두 배로 바꾸면 해당 방향의 조도는 1/4, 기울기만 60도가 되면 정면 조도의 1/2입니다. 이 비교는 선형 값으로 하세요. 자동 노출, 감마 표현, 엔진의 감쇠 반경과 같은 추가 조정은 화면의 픽셀 숫자를 바꿀 수 있습니다.

#### 실습 2. 광원이 제자리일 때 카메라만 돌리기

표면에 도착한 빛이 같아도 카메라가 보는 반사량은 달라질 수 있습니다. \*\*BRDF(Bidirectional Reflectance Distribution Function, 양방향 반사율 분포 함수)\*\*는 들어오는 방향과 관찰 방향을 함께 받아 표면의 반사 반응을 모델링합니다. 각도에 무관한 이상적인 램버트 난반사의 BRDF는 반사율 ρ에 대해 ρ/π입니다. 정반사는 미세면 방향과 거칠기 때문에 어떤 각도에서 밝은 무늬가 좁게 나타나거나 넓게 퍼집니다. 프레넬 효과는 비금속 표면도 비스듬히 볼 때 반사가 강해지는 현상을 이해하는 데 도움이 됩니다.

같은 구와 광원에서 카메라만 공전시킨 뒤, 카메라를 원래 자리로 두고 거칠기만 바꾸세요. 첫 비교에서 하이라이트가 움직이는지, 두 번째 비교에서 폭이 어떻게 달라지는지 봅니다. HDR 환경맵을 켜는 경우 직접광과 환경 반사가 각각 만든 모양을 비교합니다. 모든 반사 경로를 합산하는 관계는 <mention url="https://app.notion.com/p/2e80b1ffa61e804cae5cfbd94b7e1993">렌더링 방정식(The Rendering Equtation)</mention>에서 이어집니다.

#### 자료

- [NIST · Radiometry and Photometry](https://www.nist.gov/pml/sensor-science/optical-radiation/radiometry-and-photometry)
- [PBRT · Radiometry](https://pbr-book.org/4ed/Radiometry,_Spectra,_and_Color/Radiometry)

---

## C++ 문제풀이

### 백준 1874 · 스택 수열 — 지금 뺄 수 있는 숫자는 스택 맨 위뿐이다

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e81e9b1b2e28aac4d0259)

<video source="https://www.youtube.com/watch?v=DMK91sOpNMI" />

1부터 차례로 숫자를 넣고 꺼내 목표 수열을 만들 수 있는지 판단합니다. 스택은 마지막에 넣은 값이 먼저 나오는 구조입니다. 목표 값이 이미 들어갔다면 그 값을 꺼낼 수 있는지는 맨 위 하나만 보면 됩니다.

#### 예시 따라가기

목표가 \[2, 1, 4, 3\]이면 1과 2를 넣고 2, 1을 꺼낸 뒤 3과 4를 넣고 4, 3을 꺼냅니다. \[3, 1, 2\]에서는 3을 꺼낸 다음 2가 1 위에 남아서 실패합니다. 2를 먼저 꺼내면 목표 순서를 깨뜨립니다.

#### 조건과 구현

아직 들어가지 않은 다음 수는 next로 관리합니다. 원하는 수보다 작거나 같은 동안 다음 수를 넣습니다. 더 넣어도 기존의 작은 값이 맨 위로 올라오는 일은 없으므로, 맨 위가 목표와 다르면 전체가 불가능합니다. 불가능하다고 확인하기 전에는 연산을 화면에 출력하지 않습니다. 모든 수는 최대 한 번씩 들어가고 한 번씩 나오므로 시간과 저장 공간은 O(n)입니다.

```c++
std::string StackOps(const std::vector<int>& target)
{
    std::vector<int> stack;
    std::string ops;
    int next = 1;
    for (int wanted : target)
    {
        while (next <= wanted)
        {
            stack.push_back(next++);
            ops += '+';
        }
        if (stack.empty() || stack.back() != wanted)
        {
            return "NO";
        }
        stack.pop_back();
        ops += '-';
    }
    return ops;
}
```

#### 확인할 입력과 경계값

예제 함수는 연산을 문자열로 모읍니다. 제출 시 성공하면 한 문자씩 줄을 바꿔 출력하고, 실패 시 NO 한 줄을 출력합니다.

#### 자료

- [백준 1874 문제 조건](https://acmicpc.net/problem/1874)

---

### 백준 1003 · 피보나치 함수 — 반환값 대신 0과 1을 출력한 횟수를 세기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8110adbffd57215dc50b)

<video source="https://www.youtube.com/watch?v=JX6Oqz9V9SY" />

피보나치 함수가 0이나 1에서 끝날 때 각각 몇 번 출력되는지를 묻는 문제입니다. 같은 숫자를 다시 계산하는 호출 트리를 전부 실행하면 중복이 큽니다. 각 입력에 대해 0 출력 횟수와 1 출력 횟수를 두 칸에 저장해 보겠습니다.

#### 예시 따라가기

0의 쌍은 (1, 0), 1의 쌍은 (0, 1)입니다. 2는 1과 0을 한 번씩 호출해 (1, 1), 3은 2와 1을 호출해 (1, 2)가 됩니다. 중간 호출에서 3 자체를 출력하는 횟수를 세지는 않습니다.

#### 조건과 구현

함수 호출의 두 가지 분기가 만드는 출력 횟수는 서로 더할 수 있습니다. n에서 끝난 두 분기의 결과는 (count0\[n−1\] + count0\[n−2\], count1\[n−1\] + count1\[n−2\])입니다. 문제 범위인 0\~40을 한 번 계산하면 각 질의는 표에서 O(1)에 읽습니다.

```c++
std::array<std::pair<int, int>, 41> FibonacciCounts()
{
    std::array<std::pair<int, int>, 41> counts{};
    counts[0] = {1, 0};
    counts[1] = {0, 1};
    for (std::size_t i = 2; i < counts.size(); ++i)
    {
        const auto [zerosA, onesA] = counts[i - 1];
        const auto [zerosB, onesB] = counts[i - 2];
        counts[i] = {zerosA + zerosB, onesA + onesB};
    }
    return counts;
}
```

#### 확인할 입력과 경계값

각 질의의 n을 읽어 counts\[n\]의 첫 값과 둘째 값을 공백으로 구분해 출력합니다. 0, 1, 2, 3부터 직접 확인하고 큰 입력인 40도 함께 시험해 보세요.

#### 자료

- [백준 1003 문제 조건](https://acmicpc.net/problem/1003)

---

### 백준 18110 · 절사평균 — 잘라낼 개수와 남은 평균을 각각 반올림하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e8122bb6bf590f4bc0bc4)

<video source="https://www.youtube.com/watch?v=7UV4cEYAuWU" />

일부 점수가 유난히 낮거나 높으면 전체 평균이 크게 흔들릴 수 있습니다. 절사평균은 정렬한 값의 양끝을 일정 수만큼 제외한 뒤 남은 점수를 평균 냅니다. 이 문제는 양쪽 각각 15%를 자릅니다.

#### 예시 따라가기

\[1, 3, 4, 6, 12\]의 원소 수 5에 15%를 곱하면 0.75라 한 개씩 제외합니다. 남는 것은 3, 4, 6이고 합은 13, 평균은 약 4.33입니다. 출력은 4입니다.

#### 조건과 구현

먼저 잘라낼 개수 round(n×0.15)를 정하고, 남은 구간 합계를 남은 개수로 나눈 결과를 다시 반올림합니다. 두 번 모두 0 이상에서 반올림하므로 정수로 정확히 계산할 수 있습니다. (15n+50)/100은 개수 계산입니다. 평균은 몫과 나머지를 구한 뒤 나머지의 두 배가 분모 이상이면 올립니다. 점수가 없는 n=0도 분리하세요.

```c++
int TrimmedRating(std::vector<int> ratings)
{
    const int n = static_cast<int>(ratings.size());
    if (n == 0)
    {
        return 0;
    }
    std::sort(ratings.begin(), ratings.end());
    const int trim = (15 * n + 50) / 100;
    const int count = n - 2 * trim;
    const long long sum = std::accumulate(
        ratings.begin() + trim, ratings.end() - trim, 0LL);
    return static_cast<int>(sum / count + (2 * (sum % count) >= count));
}
```

#### 확인할 입력과 경계값

정렬 때문에 시간은 O(n log n)입니다. \[1, 2\]는 절사 0개에 산술평균 1.5라 결과가 2입니다. 정수 나눗셈으로 먼저 소수부를 버린 뒤 반올림하면 이 사례에서 틀립니다.

#### 자료

- [백준 18110 문제 조건](https://acmicpc.net/problem/18110)

---

### 백준 15829 · 문자열 다항식 해시 — 거듭제곱을 나머지로 이어 계산하기

[저장된 위키 원문](https://app.notion.com/p/4470b1ffa61e819a9f0df8cedf886f6f)

<video source="https://www.youtube.com/watch?v=7g7IMk-DG7U" />

소문자 문자열을 순서가 반영된 정수로 바꾸는 문제입니다. a부터 z까지 1\~26으로 바꾸고, 위치마다 31의 거듭제곱을 곱해 더합니다. 이 식의 값 자체가 너무 커질 수 있어서 정해진 M으로 나눈 나머지를 계산합니다.

#### 예시 따라가기

ab에서 첫 글자 a는 1×1, 둘째 글자 b는 2×31을 더해 63입니다. ba는 2×1 + 1×31 = 33입니다. 글자가 같을 때도 위치가 달라지면 가중치가 달라집니다.

#### 조건과 구현

i번째 위치에서 power가 31ⁱ modulo M이라면, 다음 위치는 power에 31을 곱하고 M으로 나눈 나머지입니다. 매 단계 합계도 같은 M으로 줄이면 마지막에 한꺼번에 나눈 나머지와 같습니다. 문제의 M은 1,234,567,891이라 31 또는 최대 26과의 곱은 32비트 범위를 넘을 수 있습니다. long long으로 중간 계산을 유지합니다.

```c++
long long PolynomialHash(std::string_view input)
{
    constexpr long long modulus = 1'234'567'891;
    long long power = 1;
    long long answer = 0;
    for (char letter : input)
    {
        const int value = letter - 'a' + 1;
        answer = (answer + value * power) % modulus;
        power = (power * 31) % modulus;
    }
    return answer;
}
```

#### 확인할 입력과 경계값

문자열을 한 번 순회하므로 O(L)입니다. 같은 나머지 값이 서로 다른 문자열에서 나올 수 있어, 자료구조에서 값의 동일성을 결정해야 할 때는 실제 키를 비교합니다.

#### 자료

- [백준 15829 문제 조건](https://acmicpc.net/problem/15829)

---

### 백준 10250 · ACM 호텔 — 층과 호수를 몫과 나머지로 나누기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e8105aaf1c89afe8e09cd)

<video source="https://www.youtube.com/watch?v=0uPTm1LtzGs" />

호텔 방을 배정할 때 엘리베이터에 가까운 열부터 채웁니다. 같은 열에서는 낮은 층부터 올라갑니다. 손님 번호 N을 0부터 세도록 N−1로 바꾸면, 각 열에 H개의 방이 들어 있는 배열처럼 계산할 수 있습니다.

#### 예시 따라가기

H=3층이면 1번 → 101호, 3번 → 301호, 4번 → 102호입니다. 손님 3번은 아직 첫째 열입니다. N을 그대로 H로 나누면 이 경계에서 열을 하나 앞당기기 쉽습니다.

#### 풀이와 구현

N−1을 H로 나눈 몫은 0부터 시작하는 열, 나머지는 0부터 시작하는 층입니다. 둘에 1을 더하고, 두 자리를 차지하는 호수 앞에 층을 붙이려면 floor×100 + room을 계산합니다. 시간과 공간은 모두 O(1)입니다.

```c++
int HotelRoom(int floors, int guest)
{
    const int index = guest - 1;
    const int floor = index % floors + 1;
    const int room = index / floors + 1;
    return floor * 100 + room;
}
```

#### 경계값 확인

N=1, N=H, N=H+1(두 번째 열이 있는 호텔), H=1을 시험하세요. 방 개수 W는 N이 유효한 범위인지 정하며 주어진 입력에서는 따로 계산에 쓰지 않습니다.

#### 자료

- [백준 10250 문제 조건](https://acmicpc.net/problem/10250)

---

### 백준 10809 · 알파벳 찾기 — 최초 위치는 한 번만 기록하기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e81e4a1e8c80247f16af5)

<video source="https://www.youtube.com/watch?v=Ru-jWepqx8w" />

소문자 a\~z 각각이 처음 나온 위치를 찾습니다. 나타나지 않은 글자는 −1로 남겨 둡니다. 26칸의 배열을 만들고 글자에서 'a'를 빼 저장할 칸을 찾을 수 있습니다.

#### 예시 따라가기

'cocoa'는 c가 0번째, o가 1번째, a가 4번째입니다. c를 두 번째로 발견한 2번째 위치에서 배열을 덮어쓰면 첫 위치를 잃습니다.

#### 풀이와 구현

모든 위치를 −1로 초기화한 뒤 왼쪽부터 읽습니다. 발견한 글자의 칸이 −1일 때만 현재 위치를 적으면 처음 위치가 보존됩니다. 0은 유효한 위치라서 미발견 표시로 쓰면 안 됩니다.

```c++
std::array<int, 26> FirstLetters(std::string_view word)
{
    std::array<int, 26> first;
    first.fill(-1);
    for (std::size_t i = 0; i < word.size(); ++i)
    {
        const int letter = word[i] - 'a';
        if (first[letter] == -1)
        {
            first[letter] = static_cast<int>(i);
        }
    }
    return first;
}
```

#### 경계값 확인

a만 반복하는 문자열과 z로 시작하는 문자열을 넣습니다. 출력은 등장 순서가 아니라 a부터 z까지의 배열 순서입니다. 시간은 O(L+26), 보조 공간은 26칸입니다.

#### 자료

- [백준 10809 문제 조건](https://acmicpc.net/problem/10809)

---

### 백준 8958 · OX 퀴즈 — 연속 점수와 전체 합계를 따로 기억하기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e81e3ae9bc82bc7892a53)

<video source="https://www.youtube.com/watch?v=YzJhbLxi_Oo" />

연속으로 맞으면 다음 문제 점수가 올라갑니다. 지금까지 더한 총점과, 방금 끝난 연속 정답의 길이는 서로 다른 값입니다. 두 값을 구분해 기록하면 왼쪽 한 번만 훑어도 풀 수 있습니다.

#### 예시 따라가기

'OOXOOO'의 각 점수는 1, 2, 0, 1, 2, 3입니다. X에서 연속 길이를 0으로 바꾸되 이미 모은 총점 3은 남습니다. 전체 점수는 9입니다.

#### 풀이와 구현

O를 만날 때마다 연속 길이를 1 늘리고, X를 만나면 0으로 초기화합니다. 매번 그 길이를 합에 더하면 문제별 점수를 순서대로 계산한 것과 같습니다. 테스트 케이스마다 두 상태를 새로 초기화합니다.

```c++
int QuizScore(std::string_view answers)
{
    int streak = 0;
    int total = 0;
    for (char answer : answers)
    {
        if (answer == 'O')
        {
            ++streak;
        }
        else
        {
            streak = 0;
        }
        total += streak;
    }
    return total;
}
```

#### 경계값 확인

'XXX'는 0, 'OOOO'는 10입니다. 여러 케이스를 연달아 실행해 이전 케이스의 연속 길이가 다음 결과에 남는지 확인합니다. 시간은 O(L), 추가 공간은 O(1)입니다.

#### 자료

- [백준 8958 문제 조건](https://acmicpc.net/problem/8958)

---

### 백준 2884 · 알람 시계 — 시와 분을 한 단위에 담아 자정을 넘기기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e81b1bc47d7b683209113)

<video source="https://www.youtube.com/watch?v=MvwySnOk9jI" />

시계에서 45분을 빼려면 분이 부족할 때 시에서도 하나를 빌려야 합니다. 시각을 자정부터 흐른 분으로 바꾸면 한 번의 뺄셈으로 같은 계산을 할 수 있습니다.

#### 예시 따라가기

00:15는 자정에서 15분입니다. 45를 빼면 −30입니다. 하루 1,440분을 더해 1,410분으로 바꾸면 23시 30분입니다.

#### 풀이와 구현

현재 시각은 hour×60 + minute입니다. 45를 뺀 뒤 하루를 더하고 1,440으로 나눈 나머지를 취하면 이전 날 시각까지 같은 식으로 계산할 수 있습니다. 60으로 나눈 몫이 시, 나머지가 분입니다.

```c++
std::pair<int, int> EarlierAlarm(int hour, int minute)
{
    constexpr int minutesPerDay = 24 * 60;
    const int total = (hour * 60 + minute - 45 + minutesPerDay)
        % minutesPerDay;
    return {total / 60, total % 60};
}
```

#### 경계값 확인

00:00→23:15, 00:45→00:00, 12:20→11:35를 확인합니다. 일반화해 하루를 넘는 임의의 분을 뺄 때는 음수 나머지 정규화를 따로 적용해야 합니다.

#### 자료

- [백준 2884 문제 조건](https://acmicpc.net/problem/2884)

---

### 백준 2577 · 숫자의 개수 — 자릿수를 읽어 빈도표를 채우기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e817eb44ddb1b2e0a32a0)

<video source="https://www.youtube.com/watch?v=5Mr7TMYk2hk" />

정수 세 개의 곱에서 각 숫자가 몇 번 나타나는지 세는 문제입니다. 0부터 9까지 값은 종류가 열 가지로 정해져 있으므로, 배열의 인덱스를 숫자에 그대로 대응시킬 수 있습니다.

#### 예시 따라가기

곱이 121000이면 0은 세 번, 1은 두 번, 2는 한 번입니다. 숫자 값 2와 문자 '2'가 프로그램에서 다르다는 점을 기억하세요.

#### 풀이와 구현

곱을 문자열로 만든 뒤 각 글자에서 '0'을 빼 인덱스를 찾을 수 있습니다. 정수에서 바로 읽으려면 10으로 나눈 나머지가 마지막 자리이고 10으로 나눈 몫이 남은 자리입니다. 두 방식 다 자릿수만큼 반복합니다.

```c++
std::array<int, 10> ProductDigits(int a, int b, int c)
{
    std::array<int, 10> count{};
    const std::string digits = std::to_string(1LL * a * b * c);
    for (char digit : digits)
    {
        ++count[digit - '0'];
    }
    return count;
}
```

#### 경계값 확인

100을 세 번 곱해 1 뒤에 붙은 0 여섯 개가 모두 세어지는지 확인합니다. 출력은 발견된 숫자만이 아니라 0\~9 전체 빈도를 각각 한 줄씩 씁니다.

#### 자료

- [백준 2577 문제 조건](https://acmicpc.net/problem/2577)

---

### 백준 1157 · 단어 공부 — 대소문자를 합치고 최빈값 동률 찾기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e81c7b5accbdcfdffc4c2)

<video source="https://www.youtube.com/watch?v=dF_ld1c2tQI" />

하나의 알파벳에 대문자와 소문자 두 표기가 있습니다. 같은 글자를 배열의 한 칸에 모아 센 다음, 최고 횟수를 가진 글자가 한 개인지 확인합니다.

#### 예시 따라가기

'abABa'에서는 A가 3번, B가 2번이므로 A입니다. 'abAB'에서는 A와 B가 2번으로 같아 ?입니다.

#### 풀이와 구현

집계한 다음 최대 횟수를 찾고, 그 횟수에 해당하는 글자 수를 센다면 최댓값이 갱신될 때 이전 동률을 해제하는 문제를 피할 수 있습니다. 입력은 영문 알파벳으로 제한됐으므로 대문자와 소문자에서 각각 기준 글자를 빼 0\~25에 대응합니다.

```c++
char MostCommonLetter(std::string_view word)
{
    std::array<int, 26> count{};
    for (char letter : word)
    {
        const int index = letter >= 'a' ? letter - 'a' : letter - 'A';
        ++count[index];
    }
    const auto best = std::max_element(count.begin(), count.end());
    if (std::count(count.begin(), count.end(), *best) != 1)
    {
        return '?';
    }
    return static_cast<char>('A' + (best - count.begin()));
}
```

#### 경계값 확인

'a', 'abAB', 'aabbCCC'를 시험합니다. 마지막 예에서는 앞에 동률이 있어도 C가 새 최고값이므로 C가 나와야 합니다. 시간은 O(L+26)입니다.

#### 자료

- [백준 1157 문제 조건](https://acmicpc.net/problem/1157)

---

### 백준 1259 · 팰린드롬수 — 양 끝을 짝지어 가운데까지 비교하기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e815b930cda0f009f9a43)

<video source="https://www.youtube.com/watch?v=cZVmCXwN0m8" />

앞에서 읽은 숫자열과 뒤에서 읽은 숫자열이 같으면 팰린드롬입니다. 입력은 자연수 표기이지만 자릿수의 대칭을 확인하므로 문자열로 읽으면 편합니다.

#### 예시 따라가기

'4554'는 바깥의 4와 4, 안쪽의 5와 5가 같습니다. '4504'는 바깥은 같아도 안쪽의 5와 0이 달라 실패합니다.

#### 풀이와 구현

왼쪽에서 i번째 글자를 오른쪽의 길이−1−i번째 글자와 비교합니다. 다른 짝을 찾으면 바로 끝내고, 절반을 비교한 뒤 남는 가운데 한 글자는 자기 자신과 같으므로 건너뜁니다. 입력 '0'은 채점 데이터의 종료 표시로 처리하세요.

```c++
bool IsPalindromeNumber(std::string_view digits)
{
    for (std::size_t left = 0; left < digits.size() / 2; ++left)
    {
        const std::size_t right = digits.size() - 1 - left;
        if (digits[left] != digits[right])
        {
            return false;
        }
    }
    return true;
}
```

#### 경계값 확인

'7'과 '4554'는 yes, '4504'와 '10'은 no입니다. 제출에서는 문자열 0에서 반복을 끝내고 그 줄의 결과를 출력하지 않습니다.

#### 자료

- [백준 1259 문제 조건](https://acmicpc.net/problem/1259)

---

### 백준 3052 · 나머지의 종류 세기 — 작은 범위는 불리언 배열로 표시하기

[저장된 위키 원문](https://app.notion.com/p/4490b1ffa61e81108670e43e654bfd54)

<video source="https://www.youtube.com/watch?v=moe_l2iE_g0" />

10개의 수를 42로 나눈 나머지 중 서로 다른 값의 수를 셉니다. 나머지는 0\~41의 42가지뿐이므로 넓은 수 범위를 저장할 필요가 없습니다.

#### 예시 따라가기

간단히 1, 43, 84를 보면 나머지는 1, 1, 0입니다. 숫자는 세 개지만 종류는 0과 1 두 개입니다.

#### 풀이와 구현

정수 x를 읽으면 seen\[x%42\]를 참으로 바꿉니다. 같은 칸을 다시 참으로 써도 종류가 늘지 않습니다. 입력을 다 읽은 후 참인 칸의 수를 세면 됩니다.

```c++
int DistinctRemainders(const std::vector<int>& numbers)
{
    std::array<bool, 42> seen{};
    for (int number : numbers)
    {
        seen[number % 42] = true;
    }
    return static_cast<int>(std::count(seen.begin(), seen.end(), true));
}
```

#### 경계값 확인

42의 배수만 입력하면 결과는 1입니다. 0\~9를 한 번씩 넣으면 10입니다. 문제의 수는 음이 아니므로 나머지를 인덱스로 바로 쓸 수 있습니다.

#### 자료

- [백준 3052 문제 조건](https://acmicpc.net/problem/3052)

---
