# WE06 · 한 마리를 챙길까, 미끼로 쓸까?

[콘티](edit-blueprint.json) 02·06·09·11에서 쓰는 자체 시연이다. 상용 게임에서 낚시하는 장면을 보고 생각해 낸 선택을 한 화면으로 시험한다. 잡은 물고기를 어망에 보관하면 1점, 미끼로 쓰면 큰 물고기를 잡아 3점 또는 빈손으로 0점이다. 점수는 두 선택의 대가를 설명하기 위한 가정이다. 실제 게임 장면에는 점수와 선택 버튼을 덧씌우지 않는다.

## 캡처 구성

1920×1080, 60fps, 1,620프레임, 27초, 무음. 아래는 0부터 세며 마지막 프레임까지 포함한다. 초 단위로 읽을 때는 시작은 포함하고 끝은 뺀다. 클릭 시각은 재현을 위해 코드에 고정했다.

| 프레임 | 초 | 입력 프레임 | 화면과 편집 |
|---|---|---|---|
| 0–359 | 0–6 | 180 | 09번. 미끼를 던지고 나서야 그림자가 216~305번에 지나간다. |
| 360–719 | 6–12 | 540 | 09번 후반에서 0–359번과 비교하고 11번에서 다시 살펴본다. 414~503번에 그림자를 먼저 보고 같은 선택을 한다. |
| 720–1019 | 12–17 | 810 | 02번. 물고기를 어망에 보관한다. 840번부터 1점이다. |
| 1020–1319 | 17–22 | 1110 | 02번. 미끼를 던진 뒤 큰 물고기를 낚는다. 1234번부터 3점이다. |
| 1320–1619 | 22–27 | 1410 | 02·06번. 던지고 나면 어망이 빈다. 1534번부터 0점이다. |

09와 11은 1배속으로 각 6초를 보여 준다. 두 판 모두 3초에 같은 버튼을 눌렀다. 비교하려면 같은 시점인 **112번과 472번**을 멈춰 나란히 둔다. 오른쪽에만 큰 그림자가 지나간다. 위치와 경로가 같은지 확인할 때는 **274번과 472번**을 쓴다. 두 경우 그림자만 같은 위치에 있고 입력 여부와 미끼 위치는 다르다. 선택을 유도하는 신호의 순서를 살펴보는 시연이므로 두 판의 점수나 플레이어 선호는 단정하지 않는다.

- 02의 세 결과를 한 화면에 모을 때 930·1234·1534번의 강 부분을 같은 크기로 자른다. 06은 1410번의 작은 물고기가 1450번에 사라져 빈 어망이 남는 순간에 집중한다.
- 왼쪽 위가 원점인 화면에서 강은 x 88~1832, y 155~629, 어망 중심은 (345, 389), 찌는 (1340, 444)다. 제목은 상단, 상태는 y 688, 두 선택은 y 805에 있다. 한영 자막은 y 890부터 쓴다.
- 원본 파일은 `river`로 구분한다. 위치 확인용 표본은 프레임 번호를 60으로 나눈 초에서 얻는다. 실제 파일과 사용 조건을 확인한 뒤 `source-review.json`과 편집 목록에 경로, 해상도, 재생시간, 해시와 구간을 기록한다.

## 독립 사본 준비

Unity 6000.6.0f1, URP, 맑은 고딕, 그래픽 장치와 PATH의 FFmpeg·FFprobe가 필요하다. 저장소 루트에서 PowerShell을 사용한다. 실행 전 작업 중인 에디터나 다른 렌더에 영향이 없는지 확인한다. 시연 소스가 바뀌거나 같은 출력이 있으면 버전을 새로 잡는다.

```powershell
$version = 'we06-v1'
$lesson = 'production/batches/sakurai-258/work-ethic/A06'
$python = './qwen3-tts/.venv/Scripts/python.exe'
$stage = @('-B','-X','utf8',"$lesson/stage_project.py",$version)
& $python @stage --check
if ($LASTEXITCODE -ne 0) { throw 'Check source files and version' }
```

`--check`는 사본을 만들지 않는다. 원본 프리팹의 SHA-256과 GUID, 모델·재질·텍스처 3개의 참조를 검사한다. 아래 명령을 최초 한 번 실행하면 D 드라이브에 복사한다. 이 물고기에 필요한 6개 파일과 메타데이터, 공통 스테이지와 설정만 가져온다. 에셋 팩의 외부 스크립트는 제외한다. 기존 사본이 있으면 `--check`로 촬영 전 파일 일치를 확인하고 복사 명령을 건너뛴다. 기존 사본은 덮어쓰지 않는다.

```powershell
& scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version $version -Command $python -ArgumentList $stage
if ($LASTEXITCODE -ne 0) { throw 'Staging failed' }
```

## 27개 표본 확인과 본 촬영

아래 블록을 먼저 `pilot`으로 실행한다. 표본이 통과하면 같은 사본에서 `$mode`만 `render`로 바꿔 블록을 다시 실행한다. 배치 편집기가 촬영이 끝나는 시점에 스스로 종료한다. 그래픽 장치가 필요하므로 `-nographics`와 `-quit`은 생략한다.

```powershell
$version = 'we06-v1'
$lesson = 'production/batches/sakurai-258/work-ethic/A06'
$mode = 'pilot'
$editor = 'C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe'
$settings = node scripts/production-storage.cjs --project sakurai-258 $version | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Invalid production paths' }
$project = Join-Path $settings.work 'VideoEditing'
$output = Join-Path $settings.captures "WE06/$mode"
$copy = Join-Path $project 'Assets/VideoScenes/work-ethic/WE06/RiverChoice.cs'
node scripts/production-storage.cjs $project $output | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Check D paths' }
if (Test-Path -LiteralPath $output) { throw 'Choose a fresh version' }
if (Test-Path -LiteralPath (Join-Path $project 'Temp/UnityLockfile')) { throw 'Project busy' }
if ((Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath "$lesson/RiverChoice.cs").Hash) { throw 'Restage in a fresh version' }
$arguments = @('-batchmode','-projectPath',$project,'-executeMethod','Yamyam.WorkEthic.RiverChoice.Run',
               '-we06Mode',$mode,'-we06Version',$version,'-logFile',(Join-Path $settings.work "unity-$mode.log"))
& scripts/Invoke-ProductionJob.ps1 -Project sakurai-258 -Version $version -Engine Unity -Command $editor -ArgumentList $arguments
$receipt = Join-Path $output 'success.json'
if (-not (Test-Path -LiteralPath $receipt)) { throw "Check unity-$mode.log" }
Get-Content -LiteralPath $receipt -Encoding utf8
```

결과는 `D:/YamyamProduction/sakurai-258/we06-v1/captures/WE06` 아래의 모드별 폴더에 생긴다. 각 실행은 사본 내부에 새 씬을 저장한다. 실제 씬 이름과 사용한 리소스는 `success.json`, 프레임별 판 번호·입력·그림자 좌표·점수는 `frames.jsonl`에서 확인한다.

1. `pilot`의 PNG 27장을 확인한다. 물고기 옆모습과 꼬리, 우향 실루엣, 원래 재질, 눈에 띄는 찌와 물결, 어망에 닿는 위치가 자연스러운지 본다. 분홍색 재질이나 경계 잘림이 있으면 새 버전에서 수정한다.
2. 0·360은 같은지, 120·480은 그림자가 두 번째 판에서만 보이는지, 179·539에서 선택이 아직 안 됐는지, 180·540에서 미끼가 선택되는지 확인한다. 375px 폭에서도 물고기 수와 점수·선택을 읽을 수 있어야 한다.
3. `render`의 1,620행과 27초 MP4가 일치하는지 확인한다. 결과판의 작은 물고기·큰 물고기·빈 어망을 1점·3점·0점과 대조한다. 시연은 무음이므로 최종 합성에서 내레이션, 낮은 BGM과 한영 자막을 따로 점검한다.

```powershell
$movie = Join-Path $output 'unity.mp4'
ffprobe -v error -show_entries stream=codec_type,width,height,avg_frame_rate,nb_frames,duration -of json $movie
Get-FileHash -Algorithm SHA256 -LiteralPath $movie
```

## 실제 촬영과 표본 확인

[Unity 시연](D:/YamyamProduction/sakurai-258/we06-v1/captures/WE06/render/unity.mp4) · [표본 27장](D:/YamyamProduction/sakurai-258/we06-v1/captures/WE06/pilot.jpg) · [화면 구성](D:/YamyamProduction/sakurai-258/we06-v1/review/we06-plates.jpg) · [어망 비교 수정](D:/YamyamProduction/sakurai-258/we06-v1/review/we06-stakes.jpg) · [검사 결과](D:/YamyamProduction/sakurai-258/we06-v1/captures/WE06/render/qa.json)

Unity가 별도 프로젝트에 RiverChoice 1.unity를 저장했다. 1080p60 무음 27초 전체를 디코드해 시간 순서와 1,620행의 입력·선택·그림자 좌표·득점을 검증했다. 27개 표본에서 각 프레임의 RGB 평균 절대 차이는 1.40/255 미만이다.

- 첫 선택은 180번 입력 뒤 216~305번, 다음 선택은 540번 입력 전 414~503번에 같은 경로로 그림자가 지나간다. 입력 60프레임 전인 120·480을 나란히 비교한다. 두 번 모두 같은 시간에 미끼 버튼을 누른다. 두 구간의 그림자 좌표 90쌍이 일치했고 정지 비교 시 두 판의 버튼에는 눈에 띄는 변화가 없었다.
- 어망 유지·성공·실패는 930·1234·1534번의 어망과 점수를 대조했다. 결과만 비어 있던 설명 컷에 작은 물고기 한 마리와 빈 어망을 함께 놓았다.
- 대조용 화면 오른쪽에 겹친 ‘해설용 시연’과 ‘던지기 전’은 표시 영역을 교체해 해결했다. 실제 표본 15장과 변경된 어망 그림을 확인했다. 발화 길이 세 가지에서 486개 경계를 검사했다. 최종 음성·자막과 맞춘 뒤 09와 11에서 선택 전에 큰 물고기가 지나가는지 다시 확인한다.

## 준비 단계에서 확인한 범위

기존 Unity 참조 427개와 공통 `DsLessonStage.cs`를 사용해 메모리에서 C# 9 컴파일 오류가 없음을 확인했다. 프레임 상태 1,620개를 계산해 입력, 90프레임씩 두 차례의 동일한 이동 경로, 비교 정지와 점수 전환을 검증했다. `--check`로 입력 77개를 확인했다. 이후 에디터·시연 검사는 위에 기록했다.
