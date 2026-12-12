# 게임 개발 쇼츠 013–204

2026-12-13 요청. 225개 게임 개발 참고작을 208개 주제로 묶었다. 001–012의 기존 v3 검수본과 205–208의 예약 기록을 유지하고 013–204의 192편을 하나의 제작 목록으로 진행한다. 186–204는 기존작과 비교해 새로운 게임 사례와 실험을 설계한다. 레벨디자인 111편 등 별도 목록, 다른 예약과 플랫폼은 대상 밖이다.

- [전체 작업표](file:///D:/YamyamProduction/shorts-dev-catalog/v1/output/work.html) · [재생 가능한 검수본](file:///D:/YamyamProduction/shorts-dev-catalog/v1/output/review.html) · [225개 출처 연결](file:///D:/YamyamProduction/shorts-dev-catalog/v1/output/references.csv)
- [고정 목록](queue.json) · [원본 자동 전사 진행](reference-checkpoint.json) · [공통 제작 규칙](../../docs/VIDEO_WORKFLOW.md#대본-단계의-시연-엔진-선택)
- 원본과 새 제작 정보를 분리한다. 로컬 입력·저장·캐시는 D:/YamyamProduction/shorts-dev-catalog/v1 아래에 두고 원본 저장소, 기존 납품 파일 및 작업 중인 파일을 보존한다. 게시, 업로드, 예약, 사용자 승인은 범위에 없다.

## 재개 방법

D:/Github/VideoEditing에서 아래 실행기를 사용한다. 각 실행 전 프로젝트, 자원, 실제 프로세스·동일 작업의 실행 흔적과 산출물을 먼저 확인한다.

```powershell
& ./scripts/Invoke-ProductionJob.ps1 -Project shorts-dev-catalog -Version v1 -Command 'D:/Github/VideoEditing/qwen3-tts/.venv/Scripts/python.exe' -ArgumentList @('-B','-u','-X','utf8','projects/shorts-dev-catalog/board.py')
```

1. work/batch.json, worker.json, batch-progress.json, review/reference/asr 및 reference-checkpoint.json을 대조한다. batch.py는 남은 참고작 음성을 12개씩 순차 전사하고 각 구간이 끝나면 표를 갱신한다. 이미 실행 중이면 겹쳐 실행하지 않는다. 전사 완료는 제작 완료가 아니다. 다른 작업이 GPU를 쓰면 다음 편 초안과 분석을 진행한다. 공통 규칙과 원본 전사, 해시가 동일한 근거는 재사용한다.
2. 실제 미완료 편의 queue.json 항목, 연결된 모든 원본을 확인한다. 소리, 원인과 결과, 설명 순서, 장면 크기, 컷 전환, 시작과 끝을 대조한다. 전사 오류를 바로잡고 원문을 복제하지 않는다. 편별 독자적인 표현으로 질문 → 실제 게임 관찰 → 통제된 시연 → 예외 → 처음 질문에 대한 답을 구성한다. 화면으로 확인할 수 없는 원작 구현은 단정하지 않는다. footage.py의 query, fetch는 독립 영상 후보를 찾는 절차다. observe.py의 표본과 메타데이터는 선별용이다. 채택 전에 해당 장면을 연속 확인하고 출처와 사용 범위를 기록한다.
3. plans/013.json처럼 초안을 먼저 쓴다. G는 실제 게임 후보, D는 자체 시연이다. script-demo-engine-choice-v1에 따라 대사 번호에 해당하는 질문, 한 가지 변화, 보일 결과를 정하고 Unity와 Unreal에서 같은 입력을 재현하는 방법과 비용을 비교한다. 선택한 엔진, 프로젝트, 이유, 후보 에셋과 확인할 점을 기록한다. decisions.py로 누락을 찾는다. 엔진 이름만으로 장면을 배정하지 않는다. 프로젝트 에셋과 설치 확인을 시험 촬영과 구분한다.
4. 다음 실제 제작은 013의 HUD와 탑승 전후 원본 대조, 조종석과 시야 경고 이동 시험부터 잇는다. 014는 Unreal의 입력 이미지와 출력 좌표를 비교한다. 015의 시차, 016의 머리카락 관통도 계획의 대사와 연결한다. 어려운 구간을 기존 자원 가드로 먼저 시험한다. 파일 경로·해시, 진단, 시점·가림·375픽셀 가독성을 검증하고 필요한 수정을 마친다. 실제 게임의 장면별 gameShots와 review/번호/pilot.json 근거를 대조한다. decisions.check의 lock 검사는 대본과 근거를 결합한다. 대본을 수정하면 영향 구간의 장면·음성·타이밍도 맞춘다.
5. 기존 projects/shorts-dev-twelve/production/spatial의 음성·실제 게임 교차 편집·양식과 검수 방법을 참조해 새 경로에서만 실행한다. 이전 스크립트를 그대로 실행해 기존 결과를 덮지 않는다. 승인된 목소리로 녹음하고 실제 발화 경계로 촬영 길이와 자막을 맞춘다. 배경음악과 끝 크레딧, 게임명이 담긴 제목, 해시태그, 한영 자막과 설명, 실제 게임 표지, 자막본과 클린본 1080×1920 60fps를 확인한다.
6. 렌더 후 3회 대조한다. 1차는 원본의 설명과 인과 누락, 2차는 시연·실제 게임·대사·음향의 동기와 가독성, 3차는 수정 반영과 재생·파일·링크를 확인한다. 편별 review/번호/pass-1.json부터 pass-3.json까지 관찰·수정·재검증을 보존한다. delivery/번호.json을 dashboard.confirmed로 검사한 편만 검수표에 추가한다. 자동 검사·표본·전체 청취·사람 승인을 구분한다. board.py로 갱신하고 test_decisions.py로 검사한다. 192편의 검수본 전체를 한 PC 검수표에 연결해 전달하거나 사용자 중단 시에만 이 제작의 자동 재개를 종료한다.

전용 Git 브랜치는 codex/shorts-four-mechanics-20261212다. 원격과 같은 부모에서 별도 인덱스와 명시한 파일만 사용해 의미 단위로 저장한다. 공용 문서는 해당 항목만 반영한다. 원본, 음성·영상, 캐시, 사용자의 개별 검수 의견은 커밋하지 않는다.
