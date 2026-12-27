# 물에 비친 빛도 도트로 한 칸씩 찍을까?

사용자가 제공한 무음 영상 일곱 편에서 아홉 구간을 발췌했다. 첫 장면에서 습지의 금빛을 보고, 직접 그린 호수에서 등불을 옮긴다. 배와 물결의 같은 순간에 빛의 위치만 바꾼다. 화면 아래의 색과 막대는 호수의 같은 픽셀을 읽는다. 실제 도구 화면과 게임 플레이는 제공 클립이고 호수는 설명용 코드 시연이다. Pixelcore에서 똑같은 결과물이 나온다는 보장은 없다.

## 검수

- [검수 페이지](file:///E:/YamyamProduction/shorts-pixelcore-light/v1/output/index.html)와 [관련 글](https://www.yamyamcoding.com/4430b1ff-a61e-81cb-8537-de6d144f027f)
- [원본 구간](production/sources.json)과 [대본](production/script.json), [시간표](production/timeline.json), [검수 기록](production/review-ledger.json)
- 최종본은 1080×1920, 60 fps, 3,831프레임이다. 제공 영상은 720×960, 30 fps라 원래 크기 안에 배치했다. 한글 자막을 입힌 버전과 내레이션이 같은 무자막 버전, 한국어와 영어 자막 파일을 함께 보관한다.
- 현재 단계는 로컬 검수다. 공개 전 제공 영상에 대한 재사용 권한과 출처를 확인하고 설명란의 출처를 확정한다. 위키 그림 두 장은 직접 구현한 부분에서만 발췌했다.

## 다시 편집할 때

기존 검수본과 음성은 그대로 보존한다. 채널의 제작 작업 실행기로 버전별 경로를 분리하고 새 버전으로 옮길 때 core.py의 버전 검사와 project.json의 경로를 함께 맞춘다. 개인 음성, 승인 대조 자료, 배경음과 원본 일곱 개는 로컬 전용이다.

1. source_check.py에서 원본 일곱 개의 순서, 해시, 크롭과 장면을 확인한다. 기존 sources.json의 해시와 대조한다.
2. voice.py는 CPU에서 대본을 읽는다. 음성을 바꿨다면 sound.py로 장면 길이, 한영 자막, 배경음과 최종 믹스를 다시 맞추고 audit_voice.py로 원음과 믹스를 비교한다.
3. preview.py와 render.py pilot으로 시안을 검사한 뒤 render.py로 두 버전을 출력한다. check.py로 전체 디코드와 자막 위치, 오디오 일치를 확인한다.
4. 결과물 네 개를 project.json의 상대 경로로 복사하고 저장소의 collect-video-output.cjs에 이 프로젝트 이름을 넘긴다. review.html은 출력 폴더에 index.html로 복사한다. review.cjs를 Node로 실행하면 이 PC의 9364 포트에서 재생할 수 있다. verify_delivery.py로 서버 응답, 탐색, 해시, 자막 개수를 확인한다.
