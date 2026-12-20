# WE03 · 연습 구간 재시작 시연

`CornerPractice.cs`는 작업 태도 A03의 09·10번 장면에 쓰는 독립 Unity 시연이다. 발표 대본과 수치는 [콘티](edit-blueprint.json)의 가상 코스를 따른다. 상용 게임 클립에 이 시연의 시계나 재도전 규칙을 합성하지 않는다.

## 촬영 방법

같은 카메라 위아래에 같은 택시를 놓는다. 액셀 입력, 초당 6m/s씩 증가하는 속력, 시속 108km의 상한, 앞바퀴가 향할 경로, 코너 진입선과 굽은 길이 같다. 위는 825m 앞, 아래는 75m 앞에서 출발한다. 흰색은 출발 지점, 노란색은 코너 진입선이다. 통 두 개가 진입선을 감싼다.

직선 위치는 5초까지 3t², 그다음엔 75 + 30(t−5) m로 계산한다. 거리는 택시 중심을 기준으로 한다. 반경 230m의 커브에서 두 차가 3초 동안 같은 90m를 지나간다. 이는 가속과 구간 길이를 비교하는 수학 모형이다. 차량과 표지는 가독성을 위해 확대한다. 주행 거리는 실제 레이싱 게임에서 측정한 값으로 소개하지 않는다.

| 캡처 프레임 | 로컬 초 | 사용할 장면 |
|---|---|---|
| 0–179 | 0–3 | 같은 코너의 통과 동작. 전체 직선과 커브 위치를 본다. |
| 180–209 | 3–3.5 | 재도전 입력을 함께 제시한다. |
| 210–359 | 3.5–6 | 09번. 재시작한 두 택시의 정지 위치를 비교한다. |
| 360–419 | 6–7 | 두 줄 모두 코너 앞 직선으로 확대한다. 위는 이미 25초 달렸고 아래는 이제 출발한다. |
| 420–719 | 7–12 | 10번. 정상 속도로 진입 직전 5초를 함께 본다. |
| 720–809 | 12–13.5 | 진입선에서 정지. 30초와 5초, 같은 시속 108km를 함께 읽는다. |
| 810–989 | 13.5–16.5 | 두 차가 동시에 같은 코너를 통과한다. |
| 990–1049 | 16.5–17.5 | 같은 3초를 더한 총 33초와 8초를 확인한다. |

두 줄은 **진입 순간에 맞춰** 놓은 비교다. 6초에서 관찰 범위가 바뀌고 상단 시계가 25초로 넘어간다. 두 차가 동시에 출발했다는 설명은 넣지 않는다. 03번에서 위치와 바퀴 방향까지 짚을 때는 별도 도식을 사용한다. 05번의 세 번 재시도 시간은 별도 합계 도식에서 보여 준다.

## 채택한 촬영

- 최초 we03-v1의 차체가 어두워서 375px 폭으로 보면 도로에 묻혔다. 모델 크기를 0.58에서 0.84로 늘리고 진행 방향에 흰 꺾쇠를 달았다. we03-v2는 지붕이 희게 떠서 세 번째 시안에서 창문은 원래 재질을 유지하고 차체의 밝기를 낮췄다. 시계와 속력 글자도 42에서 48로 키웠다. [세 번째 시안](D:/YamyamProduction/sakurai-258/we03-v3/captures/WE03/pilot-375.png)은 14개 표본 중 12장을 모은 것이다.
- D 드라이브 격리 프로젝트는 we03-v1을 유지했다. 아래 명령에서 래퍼의 -Version은 we03-v1로 두고 출력과 -we03Version의 값만 we03-v3로 분리했다. [실제 녹화](D:/YamyamProduction/sakurai-258/we03-v3/captures/WE03/render/unity.mp4)와 [해시·비교 결과](D:/YamyamProduction/sakurai-258/we03-v3/captures/WE03/render/qa.json)를 확인했다. 시연 장면은 CornerPractice 3.unity에 저장됐다.
- 영상을 전부 디코드해 1,050프레임의 시각과 측정 기록을 대조했다. 719번은 진입선 약 0.5m 전이다. 두 차 모두 720번에 진입선에 도달했고 시속 108km였다. 첫 차의 시계는 30초, 둘째는 5초다. 720~809는 읽기 위한 정지다. 810번부터 같은 3초를 재생했다. 표본 14장의 RGB 평균 절대 차이는 각 1.16/255 미만이다. 게임 실측과 분리한 교육용 모형이다.
- 03은 복귀 시점이라는 별도 설명도다. 04는 위쪽 도로만 잘라 마지막 3초 뒤 210번 출발 자세로 컷을 바꾼다. 09와 10에서 두 도로를 나란히 대조한다. 가상 대사 길이 세 가지에서 372개 프레임 경계를 검사했다. 실제 발화와 정지 시점의 대조는 본편 합성 뒤 다시 진행한다.

## 복사와 실행

Unity 6000.6.0f1, URP, 편집기용 그래픽 장치, 맑은 고딕, ffmpeg와 ffprobe가 필요하다. 기존 `unity/VideoEditing` 프로젝트의 D 드라이브 작업 사본에서 실행한다. 아래 예시는 원본과 연결되지 않은 작업 사본이 이미 준비된 경우다. 사본에는 Assets와 .meta 파일, Packages, ProjectSettings가 필요하다. 대규모 외부 에셋 폴더 전체를 새로 복제하기 전에 기존 격리 작업 사본이 있는지 확인한다. 실행 전 다른 편집기와 프로젝트 잠금, 기존 렌더와 GPU 사용을 확인한다.

기존 `DsLessonStage`에서 카메라, 캔버스, 조명, 에셋 배치와 선을 재사용한다. DS01~18만 받는 `DsCapture.Run`은 호출하지 않는다. WE03에 한정한 진입점이 같은 URP 렌더 요청, 6회 예열, RGBA 입력과 FFmpeg 색 변환을 사용한다. `CornerPractice.cs`는 씬에 붙이는 컴포넌트이므로 아래 경로를 지킨다. 편집기 폴더로 옮기면 씬 컴포넌트를 생성할 수 없다.

저장소 루트의 PowerShell에서 다음 블록을 실행한다. 먼저 `pilot`으로 확인하고 아래 검수 후 `$mode`를 `render`로 바꿔 다시 실행한다. 사본 위치는 실제 경로로 지정한다.

```powershell
$version = 'we03-v1'
$mode = 'pilot'
$editor = 'C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe'
$project = 'D:/YamyamProduction/sakurai-258/we03-v1/work/VideoEditing'
$source = 'production/batches/sakurai-258/work-ethic/A03/CornerPractice.cs'
$target = Join-Path $project 'Assets/VideoScenes/work-ethic/WE03'
$settings = node scripts/production-storage.cjs --project sakurai-258 $version | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Invalid production paths' }
$output = Join-Path $settings.captures "WE03/$mode"
node scripts/production-storage.cjs $target $output | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'D drive check failed' }
if (Test-Path -LiteralPath $output) { throw 'Choose a new version to preserve existing output.' }
if (Test-Path -LiteralPath (Join-Path $project 'Temp/UnityLockfile')) { throw 'Project is busy.' }
if (-not (Test-Path -LiteralPath (Join-Path $project 'Assets/VideoScenes/design-specifics-teaching-v2/DsLessonStage.cs'))) { throw 'Missing project copy' }
[IO.Directory]::CreateDirectory($target) | Out-Null
$copy = Join-Path $target 'CornerPractice.cs'
if (-not (Test-Path -LiteralPath $copy)) { Copy-Item -LiteralPath $source -Destination $copy }
if ((Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath $source).Hash) { throw 'Different staging script already exists.' }
$arguments = @('-batchmode','-projectPath',$project,'-executeMethod','Yamyam.WorkEthic.CornerPractice.Run',
               '-we03Mode',$mode,'-we03Version',$version,'-logFile',(Join-Path $settings.work "unity-$mode.log"))
& scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version $version -Engine Unity -Command $editor -ArgumentList $arguments
if (-not (Test-Path -LiteralPath (Join-Path $output 'success.json'))) { throw "Check unity-$mode.log" }
Get-Content -LiteralPath (Join-Path $output 'success.json') -Encoding utf8
```

렌더 콜백이 완료되면 에디터가 자체 종료한다. `-quit`과 `-nographics`는 넣지 않는다. 기존 출력은 덮어쓰지 않는다. 각 실행은 독립 작업 사본의 `Assets/VideoScenes/work-ethic/WE03`에 씬을 저장한다. 같은 이름의 씬이 있으면 Unity가 새 이름을 생성한다. 실제 저장 경로는 `success.json`의 `scene`에서 확인한다.

## 첫 촬영 전 기록과 재촬영 점검 항목

- 로컬 Unity의 `Assembly-CSharp.rsp`에 포함된 참조 427개와 `DsLessonStage.cs`를 이용해 메모리에서 C# 9로 컴파일했다. 이 초기 컴파일 단계에서는 편집기 실행과 출력 화면을 확인하지 않았다. 이후 촬영 결과는 위에 기록했다.
- `At`과 `Elapsed` 함수만 분리해 CPU에서 1,050프레임을 검사했다. 원래 시계 기준 1,800과 300프레임에 진입하고 속력은 두 차 모두 초속 30m다. 편집본의 720프레임에 이 두 시각을 맞춘다.
- `pilot` 폴더에서 PNG 14장, `frames.jsonl`과 `success.json`을 확인한다. 특히 210번의 서로 다른 출발 위치, 360번의 시계, 570번의 가속 차이, 720번의 같은 위치와 속력, 888번의 방향, 990번의 끝자세를 확인한다. 위아래 차체의 앞쪽이 오른쪽을 향하고 두 개의 통이 도로를 막지 않아야 한다.
- 375px 너비로 봐도 시계와 속력을 읽을 수 있는지, 한글 누락·도형 깜박임·분홍색 셰이더·차량과 표식 겹침이 없는지 본다. 실제 편집에서는 y=890 아래에 자막을 덧입혀 확인한다.
- `render`는 무음 `unity.mp4`, 1,050개 관측치와 영수증을 만든다. 아래 확인 후 대사와 실제 화면을 이어서 검수한다.

```powershell
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames,duration -of json (Join-Path $output 'unity.mp4')
$frames = Get-Content -LiteralPath (Join-Path $output 'frames.jsonl') -Encoding utf8 | ForEach-Object { $_ | ConvertFrom-Json }
$frames[720] | ConvertTo-Json -Depth 3
```

예상 출력은 1920×1080, 60/1, 1,050프레임, 17.5초다. `success.json`의 완료는 파일 생성 상태이며 시청 검수와 공개 승인 상태는 별도로 남긴다.
