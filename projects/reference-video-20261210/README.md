# 셰이더가 한 장면을 만드는 과정

게임 시작 전 셰이더 준비 화면을 질문으로 삼아, 정점·표면·깊이·물결·후처리의 역할을 같은 골목에서 설명하고 컴파일·캐시로 돌아오는 독립 제작 영상이다.

- [전체 대본](script/full-script.ko.md)
- [참고 영상과 새 화면의 대응표](planning/correspondence.md)
- [사실 검증](research/fact-checks.json) · [자료 출처](research/sources.json)
- [기존 제작 규칙과 비교 및 반영 결과](planning/rules-comparison.md)
- [실제 Unity 시연 검사](planning/native-capture-qa.json) · [도식 영상 검사](planning/diagram-capture-qa.json)
- [제작 상태](planning/production-checkpoint.json)

미디어 작업 경로는 `D:/YamyamProduction/reference-video-20261210/analysis-v1`이다. `LocalUnity/Assets/VideoScenes/ShaderJourney`에는 재편집 가능한 씬 17개가 있고, `unity-motion`에는 실제 1920×1080·60fps 촬영본이 있다. `diagrams`는 관계 설명 영상, `edit/graphics`는 실제 깊이·블룸·가중치·UV 데이터를 보여 주는 화면이다.

`production/voice.py`는 승인된 동일 목소리로 문단별 음성을 만들고, `readback.py`는 완성된 PCM을 다시 인식한다. `edit.py`는 실제 음성 길이에 화면과 한영 자막을 연결한다. `verify_delivery.py`는 최종 MP4 자체를 디코딩해 프레임 수·음성 위치·자막 화면을 검사한다. 원본 참고 영상의 낮은 해상도 영상이나 도식을 새 편집에 재사용하지 않는다.

최종 파일은 `delivery`에 모인다. 검수용 페이지와 한글 자막 영상·무자막 영상·한영 SRT를 함께 제공한다. YouTube 업로드는 이번 요청 범위에 포함되지 않았으며, 사람의 전체 재생·청취와 사용자 승인은 자동 검사와 구분해 기록한다.
