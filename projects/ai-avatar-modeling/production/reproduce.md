# 라비의 3D 제작 과정

현재 편은 [원문 순서 편집본](article/plan.md)이다. [영상](http://127.0.0.1:9389/) · [검수 기록](article/review.md) · [설명란](article/description.md)

작업 위치는 이 폴더이며 산출물은 `local/studio/edition2` 안에서 관리한다. 캐시와 임시 파일은 저장소의 작업별 저장소 설정을 사용한다.

1. `article/assets.py`로 원문의 단락별 자료를 정리한다. 기존 자료의 지문과 배치를 먼저 확인한다. 다운로드되는 동영상에는 음원이 없다.
2. `article/part-01.txt`부터 `part-05.txt`까지 한국어 대사와 영어 번역을 확인한다. 같은 줄의 빗금으로 자막을 나눈다. 장면마다 `article/frames.txt`에서 실제 원문 사진의 범위와 비교 방향을 정한다.
3. 채널 음성 환경에서 `article/narrate.py`를 실행한다. 기본은 CPU다. 재녹음할 때는 같은 대사에 쓰는 발음과 선택한 녹음도 확인한다.
4. `article/build.py`로 한국어 대사 길이에 맞춰 화면과 자막을 만들고, 두 영상에 동일한 믹스를 넣는다. `article/inspect_output.py`로 실제 화면과 자막, 소리를 확인한다. 음성과 최종본은 공용 검수 도구의 `proof.check_words(w/'lines.json')`로 전사한 뒤 차이가 나는 구간을 들어 본다.
5. 저장소 루트에서 `node scripts/collect-video-output.cjs ai-avatar-modeling`을 실행하고 이 폴더로 돌아온다. `article/screen.py`와 `article/screen_check.py`로 다시 재생하고 `article/screen.py serve`로 로컬 검수 화면을 연다. 공개용으로 전환하기 전 제작자의 자료 이용 허락을 확인한다.

---

# 이전 실습판 보관 기록

아래는 별도 모델로 실습했던 첫 판의 작업 기록이다. 현재 납품 파일과 검수 화면은 위의 라비 편을 기준으로 한다.

이 프로젝트의 기준은 프로젝트 루트의 project.json이다. 내레이션은 lesson.txt의 한국어 문장, 자막은 cues.txt의 절 단위 분할과 영어 문장을 사용한다. script.json은 최종 녹음 이후의 시간표다. 문장이 달라지면 캡처나 음성만 바꾸지 말고 자막과 최종 믹스를 다시 확인한다.

## 제작 자료

- sources.json에 원화와 Tripo 출력, Unity 녹화본, 채널 인사 및 엔딩, 음악의 실제 파일 경로와 SHA-256을 적었다. 제작자 글의 이미지와 모델은 사용하지 않는다.
- rig.js는 이번 영상의 별도 교육용 메시다. take.js가 Three.js의 FBXLoader로 채널의 로파이 FBX를 읽는다. capture.py가 임시 루프백에서 필요한 파일만 제공하고 실제 소프트웨어 렌더러임을 확인한다. 사용한 Three.js는 0.187.0이다. 지정 경로에 없으면 같은 버전의 three 패키지를 준비해 capture.py의 three 경로만 연결한다.
- honey-greenhouse/production의 edit.py, design.py, lesson_art.py, proof.py를 공용 인코더·자막·화면 요소·검수에 불러온다. 해당 편의 게임이나 녹화본을 섞지 않는다. 인사와 멤버십 영상은 동일한 채널 공통 소재다.
- 출력과 임시 저장소는 D드라이브로 잡는다. 제작 작업 환경은 저장소의 production-storage.cjs가 발행한 ai-avatar-modeling / studio 설정을 쓴다. 녹음은 voxcpm-tts의 기존 채널 목소리와 해당 파이썬 환경을 쓴다. 이전 환경의 모델 및 캐시 원본은 수정하지 않는다.

## 실행 순서

1. production에서 채널 음성 환경으로 record.py를 실행한다. 새 대사만 CPU로 녹음한다. 고정 인사 04는 보관한 음성을 쓴다.
2. capture.py로 로파이 캐릭터와 얼굴 모형의 실제 3D 화면을 만든다. 전체 672장을 검사한다. 형상을 수정했다면 영향을 받는 프레임 묶음의 이름을 인수로 지정해 다시 촬영한다.
3. finish.py test로 실측 마스크, 대본, 자막 폭을 확인한다. finish.py ready는 준비된 구간을 조립한다. 같은 길이에서 화면 내용이 바뀌었으면 finish.py redo 뒤에 해당 키를 붙여 그 장면을 다시 만든다.
4. finish.py deliver로 최종 음성 파형과 60fps 프레임을 기준으로 자막과 영상을 만든다. ASR 검사는 finish.py asr로 별도 진행한다. 최종본이 나올 때까지 기다리고 검증된 파일만 다시 듣는다. evidence.py는 실제 자막 영상에서 자막 상자, 시작·중간·종료 시점과 문서용 화면을 추출한다.
5. 저장소 루트에서 node scripts/collect-video-output.cjs ai-avatar-modeling 으로 네 가지 파일을 모은다. review.py로 실습 정적 페이지를 만들고 verify_page.py로 재생, 탐색과 실습 탭을 검사한다. review.py serve가 루프백의 9388번 포트에서 검수 페이지를 제공한다. 동영상과 practice.html을 같은 폴더에 두면 서버 없이도 볼 수 있다.

## 숫자를 바꿀 때

- 연습용 눈 간격 차이는 양쪽 각각 모델 좌표 0.05다. 한 변이 3.2인 정투영 영역을 512픽셀로 보면 8픽셀이다. 실제 마스크의 경계로 측정한 결과를 plates.py에서 확인한다. 이 값을 바꾸면 화면 표식과 내레이션, 실습 슬라이더도 함께 바꾼다.
- 실습 예제는 한 번에 한 조건만 바꾼다. 리토폴로지 사례는 위쪽 피부와 눈꺼풀을 함께 변형하는 실습용 표면이다. 앞머리 가닥의 지연은 감쇠하는 진동의 예시다. 실제 동역학 솔버 결과나 Charakuru 자동 생성 결과로 소개하지 않는다.
- 검수 이후 게시 요청이 있으면 승인된 자막본의 해시를 다시 확인한다. 가이드 원고의 로컬 링크는 공개용으로 바꾸고, 영상 주소와 함께 위키 문서에서 실제로 열리는지 확인한다.
