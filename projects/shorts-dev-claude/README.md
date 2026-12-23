# shorts-dev-claude

게임 개발 쇼츠 시리즈(`projects/shorts-dev-catalog`, GPT 제작)의 목록 가운데 Claude가 만든 편과 그 제작 도구다. 어느 번호를 맡았는지는 `claims.json`에 적는다. GPT 쪽 대기열·기록·출력은 읽기만 했고 고치지 않았다.

## 현재 상태 (2026-12-23)

| 편 | 참고작 | 게임 | 상태 |
|---|---|---|---|
| 101 | B46 | 카운터 스트라이크 2 | 완성 · 자동 검사 통과 |
| 102 | B47 | 8 볼 풀 | 완성 · 자동 검사 통과 |
| 103 | B49 | 커벌 스페이스 프로그램 | **만들지 않음.** 대본·셰이더·장면 초안만 있다(`plans/103.json`, `Ep103.cs`, `Atmo.shader`). C# 컴파일만 확인했고 촬영·화면 확인은 하지 않았다. GPT 작업 목록에 남은 편이다. |
| 104 | B50 | True Surf | 완성 · 자동 검사 통과 |
| 105 | B51 | A Short Hike | 완성 · 자동 검사 통과 |
| 106 | B52 | – | 만들지 않음. GPT 작업 목록에 남은 편이다. |
| 107 | B53 | 발로란트 | 완성 · 자동 검사 통과 |
| 108 | B54 | 동키콩 바난자 | 완성 · 자동 검사 통과. 마지막 게임 장면 양쪽 가장자리에 잘린 HUD 글자가 조금 보인다. |
| 109 | B55 | Peggle | 완성 · 자동 검사 통과 |
| 110 | B58 | – | 만들지 않음. GPT 작업 목록에 남은 편이다. |
| 120 | B74 | 테트리스 이펙트 | 완성 · 자동 검사 통과 |
| 171 | C47 | 젠레스 존 제로 | 완성 · 자동 검사 통과 |
| 185 | C65 | 마인크래프트 | 완성 · 자동 검사 통과 |

- 자동 검사는 `kit/verify.py`의 디코딩·PTS·오디오 무결성, 음량(−16 LUFS ±1, 피크 −1 dBFS 이하)과 구간 간 크기 차, 최종 믹스 음성 인식 대조다. 편별 결과는 `records/<편>.json`과 외부 폴더의 `review/<편>/checks.json`에 있다.
- 검수표(`review/<편>/sheet-*.jpg`)는 Claude가 직접 열어 봤다. **사람이 직접 보고 듣는 검수는 전편 아직이다.**
- 업로드·예약은 하지 않았다.
- 101편 설명란의 기술 출처 주소 3개는 직접 열어 확인하지 않았다. 107편은 본문에서 언급한 사례의 출처 주소 일부가 빠져 있다. 102·103·107·108편의 참고작 주소는 비어 있다.

## 산출물 위치

- 영상·자막·표지·제목·설명: `D:/YamyamProduction/shorts-dev-claude/v1/output/<편>/`
- 검수 자료: `D:/YamyamProduction/shorts-dev-claude/v1/review/<편>/`
- GPT 089–098과의 비교 페이지: `D:/YamyamProduction/shorts-dev-claude/v1/review/compare/index.html`
  - 다시 만들기: `bash projects/shorts-dev-claude/run.sh qwen3-tts/.venv/Scripts/python.exe -X utf8 projects/shorts-dev-claude/kit/compare.py`
  - 보기: `node projects/shorts-dev-claude/kit/serve.cjs` 실행 후 `http://localhost:4317/` (두 출력 폴더와 비교 페이지만 읽기 전용으로 내보낸다)

## 만드는 순서

`build.sh <편> [voice|asr|capture|mix|compose|package|verify]`

1. `plans/<편>.json` — 질문, 답, 장면(게임 `G*`, 시연 `D*`), 문장별 한·영 대사, 엔진 선택 이유, 설명란.
2. `kit/voice.py` — Qwen3-TTS로 문장 단위 녹음 후 음성 인식으로 단어 시각을 맞춘다.
3. `kit/unity_run.py` — `unity/VideoEditing/Assets/Editor/ClaudeShorts/Ep<편>.cs`를 Unity 6000.6.0f1 배치 모드로 촬영한다(984×908, 표식 좌표는 `trace.jsonl`).
4. `kit/mix.py`, `kit/compose.py`, `kit/package.py`, `kit/verify.py` — 믹스, 1080×1920/60fps 합성, 출력 묶음, 검사.

시연은 모두 직접 만든 모형·셰이더·시뮬레이션이며 해당 게임의 실제 구현을 재현한 것이 아니다. 보유 에셋 라이브러리는 171편의 사람과 권투 동작에만 썼다.

## GPT 089–098과 다른 점 (같은 스크립트로 잰 값)

| | GPT 089–098 | Claude 7편 |
|---|---|---|
| 길이 | 평균 135.7초 (115.0–146.1) | 평균 50.6초 (43.4–61.6) |
| 시연 장면 | 41–52개 | 5–10개 |
| 실제 게임 구간 | 6개, 화면의 11–15% | 2–3개, 화면의 18–27% |
| 통합 음량 | 평균 −16.4 LUFS | 평균 −16.0 LUFS |
| 제작자 검수 | 3차 대조 | 자동 검사 1회 + 검수표 |
