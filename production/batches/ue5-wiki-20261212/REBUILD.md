# 언리얼 강의 24개 절 리빌딩

2026-12-25 14시 43분 사용자 지시: “응 위키 고치고 새 강의 5편도 다시 만들어줘… 모든챕터 빠짐없이 리빌딩하자”. 같은 날 앞서 했던 “기존 강의 다시 만들기 취소”를 대신한다.

## 범위

| 순서 | 할 일 | 상태 |
| --- | --- | --- |
| 1 | 공개 위키 고치기: 틀린 곳 11, 막히는 곳 13, 빠진 것 7 | 20쪽 모두 고침(2026-12-25). 공개 페이지 재확인 중 |
| 2 | 새 강의 5편(2.3, 5.4, 6.4, 7.1, 7.4) 다시 만들기. 장면 13개는 말까지 고쳐 다시 녹음(`second-pass-script.json`의 `pass: third`) | 5편 모두 다시 만들고 납품 검사, 완성본 화면 확인, 봉인까지 끝냄(2026-12-25 16:23) |
| 3 | 예전 공개 영상이 다루던 14개 절을 절마다 한 편씩 새로 제작: 1.1, 1.2, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 5.1, 5.2, 5.3 | 1.1 납품 검사까지 끝남. 1.2는 화면 확인까지 끝났고 렌더 차례. 2.1은 녹음 끝, 촬영 차례. 2.2, 3.1은 녹음과 촬영 차례. 3.2, 3.3, 3.4는 대본·화면 구성표·시험 촬영까지 끝남. 4.1~5.3은 대본부터 |

나머지 새 강의 5편(6.1, 6.2, 6.3, 7.2, 7.3)은 2차본을 그대로 쓴다.

## 지킬 것

- 고칠 목록의 원본은 로컬 보고서다: `D:/YamyamProduction/ue5-wiki/v1/review/claude-check/언리얼_검수_책_위키_영상.html`.
- 교재 본문은 저장소, 위키, 공개 자료에 옮기지 않는다. 설명은 우리 말로 새로 쓴다.
- 이미 올라간 영상은 지우거나 바꾸지 않는다. 새로 만든 영상은 로컬 검수까지만 한다. 업로드와 교체는 사용자의 별도 승인 뒤에 한다.
- 7.4의 함수 노드 캡처에는 Target(self) 핀이 없다. 실제 노드에는 있으므로 화면 안내로 알려 준다.
- GPU는 다른 제작 세션과 함께 쓴다. 음성 작업은 한 번에 하나만 돌리고, 렌더는 한 번에 네 편을 넘기지 않는다.
- 절 하나를 납품 검사까지 끝낸 뒤 다음 절로 넘어가고, 끝날 때마다 이 표를 고치고 커밋한다.

## 새 강의를 만드는 방법 (14개 절 공통)

- 그림의 바탕은 위키 그림이다. 절마다 공개 위키의 그림을 순서대로 `captures/<절>-NN.png`로 받아 쓴다(기존 10편과 같은 이름 규칙).
- 움직임이 핵심인 장면은 언리얼 5.8로 직접 찍은 1920×1080 60fps 영상을 쓴다. 촬영 방법은 `recapture/README.md`.
- 대본은 `episodes/<편>.json`, 화면 안내는 장면마다 말에 맞춰 넣는다. 처음 나오는 용어는 그 자리에서 풀어 말하고, 새 값은 화면 안내에도 적는다.
- 1.1에는 5.6에서 스타터 콘텐츠를 가져와 이주하는 방법과 `.gitignore`를 옮기는 방법이 꼭 들어간다. 7.1이 이 내용을 이어 쓴다.
- 예전 영상의 약점(근거 `evidence/A~F.md`)을 되풀이하지 않는다.

## 작업 메모

- 2026-12-25 15시: 다섯 편의 대본과 화면 안내를 고쳤다(`visuals6.py`, `visuals7.py`, `visuals_gap.py`, `walk_room.py`, `walk_traces.py`, `pronounce.py`). 순서는 `second_pass.py retake <편>` → `scene_preview.py <편> <장면>`으로 안내 시각 확인 → `second_pass.py rebuild <편>` → 납품 영상 확인.
- 녹음이 끝나면 고친 장면의 화면 안내가 말과 맞는지 본다: 2.3의 33, 5.4의 5·27·40, 6.4의 2·22, 7.1의 3·10·11·17·19, 7.4의 8·20·24·26·30. 2.3의 33은 `walk_room.BEATS[33]`(자막 번호)도 확인한다.
- 14개 절의 그림은 `collect_pictures.py`로 `captures/<절>-NN.png`에 모두 모았다(2026-12-25, 502장 추가, 원본은 E의 `YamUE5Wiki1220`). 3.4만 번호가 02부터다. 5.1-30, 5.1-33, 5.2-25, 5.3-18은 예전 화면 녹화라 원본이 없으므로 엔진 촬영본으로 대신한다.
- 절의 글과 그림 번호를 함께 보려면 `wiki_text.py <공개 쪽 폴더> <절>`을 쓴다. 공개 쪽은 `https://www.yamyamcoding.com/<쪽 id>`에서 다시 받을 수 있다.
- GPU 순번표는 `shared/output/GPU_HANDOFF.json`이다. 다른 세션이 남긴 기록은 지우지 않고 그 세션에 알린다.
- 새 강의 화면은 `walk_frames.py`의 방식(에디터 화면 고정, 안내할 곳에 노란 모서리 표시와 커서, 아래쪽에 단계 이름과 설명)을 그대로 쓴다. 새 편은 `early.py` 한 파일에 장면 표를 두고 `walk_frames.py`에서 그쪽으로 넘긴다. 새 편의 열쇠(예: `1.1`)는 `course_scope.py`의 NEW, `pronounce.py`의 LESSONS, `course_titles.py`가 읽는 `batch.json`의 notes와 activeSelection에도 넣어야 한다.

## 새 강의 제작 도구 (1.1편을 만들며 정한 것, 2026-12-25 15시 40분)

한 편의 순서. 모두 저장소 루트에서 실행한다(`check`, `cues`, `preview`는 `TEMP=D:/YamyamProduction/ue5-wiki/v1/temp`만 있으면 되고, `retake`, `narration`, `make`는 `Invoke-ProductionJob.ps1`로 실행).

1. `episodes/<편>.json`: 위키 본문을 끝까지 읽고 책의 순서대로 쓴다. 장면마다 `asset`(그림 번호), `label`, `ko`, `en`. 대사 한 장면은 80~110자. 숫자와 영문 읽기는 `pronounce.py`에 넣고 감사(audit)를 돌린다.
2. `early_pass.py cues <편>`: 자막이 어디서 나뉘는지 본다. 어색하게 끊기면 문장을 고친다.
3. `early_<장>_<절>.py`: 장면 표(`ZONE`, `KIND`, `SCENES`)와 직접 그린 설명 그림. `early.py` 머리말에 형식이 있다. `early_1_1.py`가 보기다.
4. `early_pass.py check <편>`: 표와 그림 크기, 자막 번호를 대조한다.
5. `early_pass.py preview <편> <장면…|all> --out <폴더>`: 녹음 전에는 어림잡은 시간으로 그린다. 장면을 나눠 3~4개를 동시에 돌리면 34장면에 약 1분 걸린다.
6. `retake` → `narration` → 바뀐 시간으로 미리보기 한 번 더 → `make`(렌더링, 검사, 납품, 휴대폰용 사본).

장면을 만들 때 지킬 것(1.1편 미리보기에서 고친 점):

- 화면 속 이름이 대사와 다르면 `field()`로 대사에 맞춰 바꿔 그리고 `kind=REMADE`(화면 재구성)를 단다. 캡처에 없는 창은 `dialog()`로 그린다.
- 그림 위에 이름표를 올려 글자를 가리지 않는다. 설명할 내용이 화면에 없으면 `board=`로 그림을 그린다.
- 5.8 화면이 있으면 5.4 화면보다 먼저 쓴다. 5.4 화면은 `KIND`에 넣어 오른쪽 아래에 표시한다.
- `view=`는 가로세로 비율 2.1:1 안팎으로 잡으면 화면을 꽉 채운다. 설명과 상관없는 옆 창이 잡히지 않게 한다.
- 1.1의 로그인 그림(1.1-18)은 위키 원본부터 글자가 깨져 있다. 영상에서는 새로 그렸다.

진행: 1.1은 대본, 표, 그림 확인까지 끝났고 녹음 대기. 1.2는 위키 본문을 읽었고 대본을 쓸 차례다(약 44장면. 순서: 레벨과 프로젝트 → 다섯 영역 → 에셋과 액터 → 뷰포트 옵션, 레이아웃, 원근·직교 → 보기 모드 → 이동·회전·크기 → 월드·로컬 → 스냅 → 카메라 조작(휠, 오른쪽 버튼, 두 버튼, 오른쪽 버튼+WASDQE, C·Z는 화각) → 툴바 → 플레이와 저장 → 확인 실습).
옛 1.2 영상의 틀린 점은 되풀이하지 않는다: C·Z를 앞뒤 이동이라고 한 것, 스냅의 거리와 각도를 섞어 말한 것, 시점을 돌리는 버튼을 말하지 않은 것, 플레이에서 움직이는 이유를 스타터 콘텐츠라고 한 것.

움직임이 필요한 장면의 UE 영상: 지금 1080p60 촬영본은 6, 7장 9개뿐이다. 1~5장 것은 720p(`captures/2.1-16, 2.2-05, 3.2-18, 3.4-30, 4.1-44, 4.2-14, 4.3-16, 5.1-74, 5.3-22.mp4`)라 다시 찍거나 작은 창으로만 쓴다. 다시 찍을 때는 `recapture/`의 방식(C++ 게임 모드에서 매 프레임 저장)을 따르고, 다른 작업이 그래픽카드를 쓰지 않을 때만 한다.

### 에디터 뷰포트 촬영(2026-12-25)

`viewport/film.py`가 UE 5.8 에디터의 뷰포트를 1080p 60프레임으로 찍는다. 실제 기즈모, 선택 윤곽선, 뷰 모드가 그대로 나온다. 프로젝트 사본은 `D:/YamyamProduction/ue5-wiki/engine-projects/YamStage`, 결과는 `work/ue-native-v1/clips/<편>-<이름>.mp4`와 같은 이름의 `.json`(프레임마다 카메라와 물건의 값이 들어 있어 화면에 실제 숫자를 띄울 수 있다).

- `film.py build`: `viewport/Stage.cpp`를 고쳤을 때만. `film.py look <편> [이름…]`: 15프레임마다 한 장씩 찍은 모아 보기. `film.py shoot <편> [이름…]`: 전체 촬영. 모두 `Invoke-ProductionJob.ps1`로 실행하고, 그래픽카드 예약 파일이 비면 자동으로 시작한다.
- 장면은 `viewport/takes_<장>_<절>.py`의 함수로 적는다. 명령은 `Stage.cpp`의 `Run`에 있다.
- 물건이 어디 있는지 알고 싶으면 `where` 명령을 `-nullrhi`로 실행한다(그래픽카드를 쓰지 않는다).
- 강의 화면에서는 `early.py`의 `take=`, `values()`(따라 바뀌는 디테일 값), `mouse()`, `key()`, `play()`(설명 그림 안에서 재생)로 쓴다.
- `make` 전에 `early_pass.py sweep <편>`을 돌린다. 카메라가 움직이는 중간 화면까지 그려 보며 오류를 찾는다(1.1이 14초).
- 화면 표에서 새로 쓸 수 있는 것: `pic=('촬영 이름', 처음, 끝)`은 한 단계 안에서 촬영본을 움직여 보여 주고, `beside(...)`는 왼쪽 캡처와 오른쪽 촬영본을 나란히 둔다.
- 촬영에서 정한 것(1.2 확인본에서 고침): 햇빛은 `SUN`(-42, 62)으로 두어 앞면이 까맣지 않게 한다. 위·앞·옆 직교 화면의 크기는 `wide(보일 폭 cm)`로 적는다. `settle`은 셰이더와 메시 준비가 끝날 때까지 기다린다. 5.8의 새 기즈모는 뷰포트가 활성일 때만 나오므로 `select`가 뷰포트를 활성으로 만든다. `map`은 보기 모드와 표시 설정을 처음 상태로 돌린다.
- 값이 따라 바뀌는 안내판에 쓸 값은 `Take.give('액터.속성', 값)`으로 바꾼다. 그러면 프레임마다 값이 `.json`에 남는다.

### 이어서 할 일 (2026-12-25 18시 50분)

- 1.1, 1.2: 납품 끝(`delivery/1.1`, `delivery/1.2`). 1.1의 25번 장면은 음성 대조 일치율이 0.46이라 한 번 들어 본다.
- 2.1: 녹음 끝. 2.2 촬영에 이어 자동으로 촬영된다. 그다음 `check` → `preview all` → `sweep` → `make`. 25번 장면의 이름표가 커진 상자를 가리는지 본다.
- 2.2: 녹음과 촬영이 도는 중이다. 13~17번(범위 선)과 42번(빛줄기)은 촬영본이 나온 뒤 미리보기로 처음 확인한다.
- 3.1, 3.2, 3.3, 3.4: 시험 촬영은 확인했고 본 촬영이 줄을 서 있다. 3.1 녹음은 2.2 다음에 자동으로 이어진다. 3.2~3.4 녹음은 아직 걸지 않았다. 순서는 `check` → 미리보기 → 녹음 → `make`.
- `early.py`의 `camera()`: 작은 캡처를 6배까지 키우도록 바꿨다. 2.1의 13, 15번, 2.2의 22, 23번, 4.1의 17번을 다시 미리 본다.
- 3.4를 납품한 뒤 위키 3.4의 높이 그림 설명을 고친다. D의 R은 줄눈이 더 밝아 높낮이가 거꾸로 되고, M의 G가 맞는 높이다.
- 4.1: 대본(50장면)과 그림 표(`early_4_1.py`)까지 끝. `film.py look 4.1 --every=45`로 21개를 시험 촬영하고, 29, 40, 48, 49번 대사가 화면과 맞는지 본 뒤 녹음한다. 5번 장면의 이름표 위치는 로켓 촬영본을 보고 정한다.
- 4.2: 자료만 읽었다. 대본부터(약 48장면). 물음은 "왼쪽 분수가 먼저, 오른쪽이 한 박자 늦게 솟는데 물방울은 저마다 따로 커졌다 작아진다"이고, 답은 타임라인의 시간과 물방울의 나이가 다른 시계라는 것이다. 차례: 이미터 둘과 타임라인 → 커브 → 직접 만든 모듈 MyModule1 → 레벨 배치.
- 4.3, 5.1, 5.2, 5.3: 대본부터.

### 파티클 촬영 명령 (`viewport/Stage.cpp`의 `fx`)

- `Take.fx('value', …)`처럼 부른다. `new`, `emitter`, `value`, `dynamic`, `module`, `add`, `sprite`, `seed`, `compile`, `place`, `restart`, `stop`, `watch`, `read`, `dump`가 있고 뜻은 함수 안의 주석에 있다. `watch`를 쓰면 프레임마다 파티클의 나이, 수명, 자리, 크기가 `.json`에 남는다.
- `curve`(커브의 점을 정한다)와 `grow`(갱신마다 크기를 더한다)는 4.2편을 위해 방금 넣었고, 아직 써 보지 않았다.

### 촬영 도구에서 알아 둘 것

- 편집기 품질은 `Scalability 3`으로 고정한다. 낮으면 햇빛 그림자가 사라진다.
- 엔진 기본 구는 그림자 가장자리가 계단처럼 보여, 촬영할 때 `EditorSphere`로 바꿔 끼운다(`film.rounder`).
- 화면 맞춤은 `FILL`에 적은 편에만 적용한다(`film.fill`). 움직이거나 붙인 물체까지 따라가며, 조명과 카메라는 아이콘이 보일 때만 센다.
- 전등은 벽에서 70cm 떨어진 5칸델라가 알맞다. 방 장면의 포인트 라이트는 9,000, 스포트 라이트는 30,000(Unitless)이다.
- 촬영은 내 음성 녹음과는 함께 돌고, 다른 세션이 GPU를 예약했으면 기다린다.
- 스타터 콘텐츠의 텍스처를 PNG로 뽑아 둔 곳: `D:/YamyamProduction/ue5-wiki/v1/work/textures`.

## State 2026-12-26 07:45

Delivered and looked at (captioned master, sha256, length):

- 2.2 `5953b3252fa246e65a84ccbe56a026b43db7c22969fcbde651c80e712b7c60ac` 405.7 s (scene 35 recorded again: the first take had swallowed words)
- 3.3 `129ee9207b033dbd5ded18aad8b4eb73ca55181b5f2d97170d8c4efc9da76a76` 424.4 s (scene 33 recorded again, it was read too fast)
- 3.4 `d6e8aae25f369334eb0b8f13d1f21b23832fe7d0b58ee4063d87cd0a7db6ec63` 465.9 s
- 4.1 `06c51653fcfb205a11fca2ed066b34b5fdf5e80938b2641c2d689eef8f8cdb8f` 456.5 s (scene 50 recorded again)
- 4.2 `0262d8f274d5fd3b83be88b035b8e626539a3ef891c636b922d127e63a91df00` 496.8 s
- 7.4 `5c990f9d720d24956e6999e5d09beacbb719f24a1c3ae669eae2997bd9030536` 531.9 s (scene 4 recorded again, it was read too fast)
- 4.3 `dc6ab946619b89e3ef819df5b2e4ba07d509c3c9c160eb58339e086fe35a06f0` 454.4 s
- 5.1 `dfc183016c337c18ef7f0bf64b5652492a9b6a2155d4e9d1e6a76f35acbc6876` 436.4 s
- 5.2 `bdf62f8dc5d7c4184d15dcf2efb3dcfbbf47e90221627e8e54b6fa74671f8d7a` 491.7 s
- 5.3 `348fb5d5f2859b194d6a391133ba60541bdad8a198600c6d2e44b7dcf1b36840` 421.8 s
- before: 1.1, 1.2, 2.1, 3.1, 3.2 and 2.3, 5.4, 6.4, 7.1

All 24 sections are delivered: the 14 new lessons above and 2.3, 5.4, 6.4, 7.1, 7.4 of this rebuild, and 6.1, 6.2, 6.3, 7.2, 7.3 of the second pass. Together 2 h 37 min 38 s.

The walk of the practice character in 5.3 is measured from the two animation files (viewport/gait.py, gait.json): four steps in 55 frames, no root motion, and its feet stand still when the body goes about 770 cm in 4 s (the 400 of the wiki makes them slide back).

`hear.py <lesson>` finds swallowed or hurried takes by their speaking rate. Run it after every narration, before `make`.

Filming people: the flicker test of the temporal smoothing leaves an orange smear behind fast limbs, so the takes of 5.3 switch `r.TSR.ShadingRejection.Flickering` off. `film.py shoot <lesson>` keeps every film that exists, also when its take was changed since; add `--again`. A layer that reaches a part of the landscape for the first time shows a gray checkerboard until its shader is loaded: `ready()` in takes_4_3.py waits for it.

Compiling the plugin: `-MaxParallelActions=2 -UBADisableWaitOnMem`; the slow part is the 2.5 GB precompiled header on disk E.

Wiki, added on 2026-12-26 after the lessons were measured: 3.4 (the G channel of the M texture as height), 4.1 (creation dialog of 5.8), 4.2 (first curve goes from 1 to 0, Position Offset), 4.3 (no menu at the plus, Blend Method), 5.2 (menus, same place at 40 and 60, colour at 25), 5.3 (distance that fits the walk, Mesh instead of Character).

Nothing was uploaded.

## State 2026-12-27 05:30

18 lessons are longer than on 2026-12-26: talking points of the user's own videos and of the book that the rebuild had dropped are back. The lengths and hashes are in the first entry of `CHECKPOINT.md` and in `second-pass.json`; the older hashes above are history.

- The early lessons are made by `early_pass.py` (`cues`, `check`, `preview`, `retake`, `narration`, `sweep`, `make`). The ten late ones keep their old scenes and add new ones drawn by `late_kit.py`; `late_mix.py` puts the two together, and `second_pass.py retake` and `rebuild` record and render them. A kept scene has `from` in its episode file.
- `second_pass.py retake 6.1` used to skip the first lesson and leave no ready-to-hear record. It now records it when the lesson is extended.
- Changing `early.py`, `late_mix.py`, `course_render.py`, `opening.py` or the lesson's own `early_X_Y.py` renders the whole lesson again.
- Three renders side by side fill the processor. A recording that runs at the same time then slows down to a few takes an hour unless the renders get a lower priority.
- A ball that rolls out of the picture before the sentence ends (7.2, scene 32) is only seen when the last second of a scene is looked at. Look there, not only at the middle.

Nothing was uploaded.
