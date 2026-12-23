# 코덱스에 보낼 프롬프트 — 영상 작업 저장 공간을 E 드라이브로 옮긴 뒤 이어서 작업하기

아래 `---` 사이를 그대로 코덱스에 붙여 넣는다. 이동은 2026-12-21~22에 끝났고 검증(409개 폴더 일치)까지 마쳤다.

---

영상 작업 저장 공간이 E 드라이브로 옮겨졌다(2026-12-21, 사용자 요청). C와 D 용량을 비우기 위한 이동이다. 이 메시지를 먼저 읽고 아래 확인을 마친 다음, 멈춰 있던 작업을 이어서 진행해 줘.

## 바뀐 것

- **새 제작 미디어는 전부 `E:\YamyamProduction`에 만든다.** `shared/production-storage.json`의 `mediaRoot`가 `E:/YamyamProduction`, `requiredOutputDrive`가 `E:`로 바뀌었고, `allowedOutputDrives`는 `["E:", "D:"]`다. `scripts/production-storage.cjs` 검사는 E와 D만 허용하고 C는 계속 금지한다. 새 작업은 계속 `scripts/Invoke-ProductionJob.ps1`로 실행하면 TEMP/TMP와 도구 캐시가 E로 잡힌다.
- **저장소 주소는 그대로 `D:\Github\VideoEditing`이다.** E는 사용자 결정으로 exFAT 그대로 두었고, exFAT에는 연결 폴더(junction)를 만들 수 없다. 그래서 git이 추적하는 폴더, `.git`, 안에 연결 폴더가 있는 폴더, `Assets` 폴더는 D에 그대로 두었다. 용량이 큰 추적 안 되는 폴더(`production/.../local`, `unity/VideoEditing/Library`, 모델, 출력 등)만 `E:\Github\VideoEditing\<같은 상대 경로>`로 옮기고, D의 원래 자리에는 E를 가리키는 연결 폴더를 남겼다.
- **`D:\YamyamProduction`의 프로젝트 폴더도 같은 방식이다.** 실제 파일은 `E:\YamyamProduction\<같은 상대 경로>`에 있고 D 자리는 연결 폴더다. 그래서 기록·영수증·코드 안의 옛 `D:\...` 경로는 고치지 않아도 그대로 열린다. 옛 기록은 고치지 말고, 새로 쓰는 경로만 E로 쓴다.
- **C 임시 폴더의 엔진 프로젝트 9개를 옮겼다.** 12-20에 `C:\Users\1\AppData\Local\Temp`에 만들었던 UE5 강의·CS50 프로젝트 복사본 9개(`YamUE5Wiki1220`, `YamUE5Sequencer`, `YamUE7Video`, `YamUE6Videos`, `YamUE7Contact`, `YamUE7Shots`, `YamUE6Shots`, `YamUE6ShotsCompact`, `YamCS50Unity_20261220A`, 약 34GB)는 `E:\YamyamProduction\ue5-wiki\engine-projects\<이름>`으로 옮기고 C에서는 지웠다.
  - `production/batches/ue5-wiki-20261212/recapture/stage.py`의 `ORIGINAL`과 README의 원본 위치를 이 E 경로로 바꿨다.
  - `YamUE5Wiki1220\fig7\rev3\Yam\Content`는 원래 `fig7\Yam\Content`를 가리키는 연결 폴더였는데, exFAT에서는 연결 폴더를 만들 수 없어서 실제 복사본으로 바꿨다.
  - **C 드라이브 TEMP에 엔진 프로젝트·빌드 파일·캡처를 다시 만들지 마.** 엔진 작업 폴더도 `E:\YamyamProduction\<프로젝트>\...` 아래에 만든다.
- **이동하느라 멈춘 프로세스가 있다.** `projects/shorts-dev-catalog/run_remaining.py --run`, `production/batches/ue5-wiki-20261212/course_portal.py --run`(127.0.0.1:9395), `production/batches/ue5-wiki-20261212/walk_control.py --run`(127.0.0.1:9396)을 껐다. 필요하면 다시 시작해.

## 먼저 확인할 것

1. `git -C D:\Github\VideoEditing status`로 추적 파일 변화가 없는지 본다. 최신 커밋 중에 Claude의 이동 커밋("Move new production media to the E drive …")이 있는지 확인한다.
2. `D:/YamyamProduction/shorts-dev-catalog/v1/output/status.json`을 열어 `newReady`, `remaining`, `excludedClaude`가 이동 전과 같은지 확인한다. Claude가 만든 101·102·104·105·107·108·109편은 계속 제외 대상이다.
3. `node --test scripts/tests/production-storage.test.cjs`가 통과하는지 확인한다.
4. Unity·Unreal은 첫 실행 때 외장 하드라서 느릴 수 있다. Unity `Library`도 E에 있다.
5. E는 외장 하드다. 연결이 빠지면 D의 연결 폴더가 전부 열리지 않으니, 그럴 때는 작업을 멈추고 사용자에게 알린다. C로 우회 저장하지 않는다.

## 이어서 할 일

- **마사히로 재생목록(`production/batches/sakurai-258`)은 이어서 하지 마.** 2026-12-23 사용자가 이 제작을 Claude에게 넘겼다. A13부터 Claude가 만든다. 진행 위치와 바뀐 점은 그 폴더 README의 "2026-12-23 인계 (Claude)" 절과 state.json에 있다.

- 쇼츠 카탈로그: `status.json`의 `remaining` 순서대로 이어서 만든다. Claude 완성본 제외 규칙은 그대로다.
- UE5 강의: 재촬영 작업과 강의 포털을 새 위치에서 이어 간다.
- 다른 규칙은 그대로다. 사용자 검수 전에는 업로드하지 않는다. 커밋은 분리된 인덱스로 필요한 경로만 올리고, 미디어 파일은 커밋하지 않는다. GPU는 임대 파일 `shared/output/GPU_HANDOFF.json`으로 협조한다.
- 이동 기록과 검증 결과는 `E:\YamyamProduction\_move-20261221`(copy/verify/swap 기록)에 있다.

## 이동 뒤에 확인된 것 (2026-12-22~23, Claude)

- **`qwen3-tts/models`는 다시 D의 실제 폴더다.** `qwen3-tts/render_narration.py`는 manifest의 경로를 실제 위치로 풀어 본 뒤 저장소(`D:\Github\VideoEditing`) 밖이면 거부한다. 모델 폴더가 E로 가는 연결 폴더였을 때 이 검사에 걸려서, 검사 코드는 고치지 않고 모델 폴더만 D의 실제 폴더로 되돌렸다. `shared/output/narration/<프로젝트>`도 같은 이유로 D의 실제 폴더로 둔다(현재 연결 폴더 없음). TTS가 읽고 쓰는 경로를 E 연결 폴더로 바꾸지 마.
- `E:\Github\VideoEditing\qwen3-tts\models`에 같은 모델 복사본(약 6.6 GB)이 남아 있다. 쓰이지 않는다. 지울지는 사용자가 정한다.
- `scripts/collect-video-output.cjs`는 `output/<slug>`가 연결 폴더면 멈춘다. 새 영상의 완성본을 E에 두려면 `project.json`의 `delivery.localStorageRoot`를 `projects/<slug>/production/local/delivery`로 두고(실제 위치 E), 필요하면 `output/<slug>`에 그 폴더를 가리키는 연결 폴더를 D에 만든다. `gpt-ada-game-dev-claims`가 이 방식이다. 이미 `output/<slug>`가 연결 폴더로 바뀐 옛 프로젝트를 다시 수집할 때도 같은 방법을 쓴다.

---
