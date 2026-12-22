# UE5 위키 실습 영상 재촬영

위키의 짧은 동영상 11개와 로컬 원본 MP4 11개의 SHA-256이 각각 일치한다. 원본 자체가 1280×720이다. 6장과 7장에는 촬영에 쓰던 C++ 프로젝트가 있어 같은 상황을 1920×1080, 60Hz로 다시 실행할 수 있다. 이 장면들은 얌얌코딩이 UE에서 재현한 실습이다. 강의에서 편집하는 블루프린트가 직접 실행되는 모습으로 소개하려면 별도로 해당 그래프의 실행을 확인해야 한다.

## 실행

저장소 루트에서 PowerShell로 실행한다. 첫 검사는 파일을 쓰지 않는다. `build`는 D 드라이브에 실습 프로젝트 복제본을 만들고 컴파일한다. 기존 빌드가 검사를 통과하면 다시 빌드할 필요가 없다.

```powershell
$python = '.\qwen3-tts\.venv\Scripts\python.exe'
$tool = '.\production\batches\ue5-wiki-20261212\recapture'
& $python -B -X utf8 "$tool\audit.py"
& $python -B -X utf8 "$tool\stage.py" build copper meadow contact
& $python -B -X utf8 "$tool\audit.py" --built
& $python -B -X utf8 "$tool\capture.py" c61
```

영상이 실제로 필요한 시점에만 마지막 명령에 `--render`를 붙인다. 한 번에 클립 하나를 지정한다. Qwen이나 다른 프로젝트가 GPU를 쓰는 동안은 촬영을 시작하지 않는다. 이미 완료된 파일과 검증 기록이 일치하면 그대로 사용한다.

| 장면 | 선택값 | 작업 프로젝트 | 동작 확인 기준 |
|---|---|---|---|
| 6.1-24 | c61 | copper | 시작 문구 한 번, 구의 속도 100 cm/s |
| 6.2-47 | c62 | copper | 로컬 X축 회전 뒤 시점의 좌우 및 앞뒤 이동 |
| 6.3-21 | c63 | copper | 시점이 이동해도 Hello Widget!의 화면 위치 유지 |
| 6.4-21 | c64 | copper | 세 경계에 진입할 때마다 Count 증가 |
| 7.1-07 | jump | meadow | 삼인칭 템플릿에서 두 번 점프하고 착지 |
| 7.2-18 | gravity | meadow | 빨간 구의 낙하 뒤 바닥에서 캐릭터를 향해 이동 |
| 7.3-17 | hit-overlap | contact | Hit, Begin Overlap, End Overlap 순으로 발생 |
| 7.4-38 | game-over | meadow | 충돌 뒤 GAME OVER와 정지한 시간 |
| 7.4-48 | collect | meadow | 네 번째 아이템에서 FINISHED!!와 정지한 시간 |

## 재현 범위

- 원본 위치는 `E:\YamyamProduction\ue5-wiki\engine-projects` 아래의(2026-12-21 C 임시 폴더에서 이동) `YamUE6Videos`, `YamUE7Video`, `YamUE7Contact`다. 원본을 보관한 상위 경로가 바뀌면 세 명령에 같은 `--sources` 값을 지정한다. 원본 프로젝트의 Source, Config, Content, uproject만 읽는다. 7.3은 별도 프로젝트에서 충돌 처리까지 재현한다.
- 6장은 30Hz 원본의 카메라 경로와 이동 구간을 초 단위로 보존한다. 6.2는 원본의 Yaw 회전을 위키의 로컬 X축 Roll로 고쳤다. 한 틱에 10도씩 72틱, 60Hz에서 1.2초 동안 두 바퀴를 돈다. 시점 이동은 이전 촬영본의 경로를 더 촘촘하게 기록한다. 6.1의 시작 메시지는 촬영이 시작될 때 한 번 보이도록 시점을 맞췄다.
- 7장은 원본에서 이미 60Hz로 움직였다. 짝수 프레임만 저장하던 조건을 없애고 매 프레임을 저장한다. 물리 이벤트가 종료를 결정하는 장면은 실제 프레임 수를 검증해 기록한다. 기대한 길이와 다르면 정지 화면으로 채우지 않는다.
- 4.2의 `YamUE5Wiki1220/pair/spray`에는 좌우 분수 비교 150프레임이, 5.4의 `YamUE5Wiki1220/focus/record`에는 애니메이션 에디터의 미리 보기 137프레임이 남아 있다. 둘 다 720p이며 위 런타임 프로젝트와 다른 촬영 방식이다. 4.2는 Niagara의 좌우 생성 시간, 5.4는 에디터의 프리뷰 인스턴스와 상태 전환을 별도로 다시 촬영해야 한다.

## 검수 자료

`D:/YamyamProduction/ue5-wiki/v1/work/ue-native-v1`에 프로젝트별 입력 해시, 컴파일 로그와 DLL 검증 기록을 둔다. 프로젝트 내 Takes의 촬영 로그는 별도로 유지한다. 프로젝트별 촬영본과 같은 이름의 검증 JSON은 공통 `clips` 하위에 둔다. 기존 위키 촬영본은 보존한다.

각 PNG의 크기와 연속 번호, 엔진 이벤트, 인코딩 후 모든 프레임의 재생 시각과 디코딩 결과를 검사한다. 검사 통과 후 이번 촬영에서 생성한 PNG만 정리한다. 원본 프레임을 보관하려면 `--keep-frames`를 붙인다. 중간에 실패한 촬영은 파일과 로그를 남긴다. 영상은 무음 시연이며 최종 강의의 내레이션과 시각 검수 상태는 따로 관리한다.
