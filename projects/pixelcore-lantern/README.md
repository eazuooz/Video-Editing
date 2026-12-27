# 얌얌코딩 픽셀코어 실전

달 뜬 호수에 놓인 등불 하나를 움직이면서 레이어 순서, 물결, 반사광의 기준점, 게임에서 밝기로 방향을 전달하는 과정을 살펴본다. 가로 1920×1080, 초당 60프레임. 기존 세로판은 그대로 보관했다.

## 검수

프로젝트 루트에서 `node projects/pixelcore-lantern/production/review.cjs`를 실행하고 [로컬 검수 페이지](http://127.0.0.1:9365/)를 연다. 서버가 이미 열려 있으면 페이지로 바로 이동한다. 검수 파일은 `E:/YamyamProduction/pixelcore-lantern/v1/output`에 모았다. 페이지의 챕터는 설명란의 초 단위 표기보다 정확한 프레임으로 이동한다.

- [화면에 맞춘 대본](production/screenplay.ko.md)과 [한국어 설명란](publishing/description.ko.txt)
- [장면별 출처](production/sources.json)와 [편집 구간 및 확대 범위](production/cuts.json)
- [얌얌위키의 반사광과 발판 비교](https://www.yamyamcoding.com/4430b1ff-a61e-81cb-8537-de6d144f027f)
- [검수 기록](production/review-ledger.json)

## 재현

작업용 폴더는 이 프로젝트의 v1이다. 저장소의 Invoke-ProductionJob.ps1과 qwen3-tts 환경으로 실행한다. 첨부 영상, 공유 음원, 목소리와 중간 결과물은 로컬에만 둔다. `core.py`의 원본 파일 순서와 `sources.json`의 일곱 체크섬을 맞춘다. 재사용 허락은 사용자 확인에 근거한다. 개별 소셜 게시물 주소와 제3자 권리 범위는 미확인이다.

1. `work/px`에 sources.json의 커밋으로 Pixelcore를 준비한다. 각 chime, tipping, pressing에 대해 new-project.mjs로 `work/<이름>`에 320x180 예제를 만들고 `capture.mjs <이름> 240`으로 저장한다. [Pixelcore 라이선스](production/Pixelcore-LICENSE.txt)를 함께 둔다.
2. `voice.py`는 CPU에서 대사별 음성을 준비한다. 기존 동일 대사와 확정 테이크는 재사용한다. `sound.py`로 타임라인, 한영 자막, 음성 및 배경음과 혼합본을 만든다.
3. `render.py`로 두 버전의 장면을 그린다. 그림 코드만 바꾼 경우 해당 장면의 완료 기록을 별도 보관하고 다시 그린다. `render.py join`과 `package.py`로 묶는다.
4. `check.py`로 전체 디코딩과 자막 구간을 검증한다. `audit_voice.py`는 음성 및 믹스를 대본과 대조한다. 인식이 다른 구간은 직접 듣는다. 저장소의 `node scripts/collect-video-output.cjs pixelcore-lantern`은 프로젝트의 production/local/v1/sources에 복사한 완성본 4개를 수집한다. 검수 서버를 띄운 뒤 `verify_delivery.py`로 수집본과 웹 전송 결과가 일치하는지 확인한다.
5. 데이터는 `script.json`의 cues 72개와 `timeline.json`의 60fps first 이상 stop 미만 구간을 사용한다. `cuts.json`은 제공 클립이 쓰인 부분만 기록한다. 다른 테이크를 쓸 때는 자막, 시점과 음량을 다시 검수한다.

## 공개 예약

[AI로 도트 게임 만드는데 필요한 핵심 스킬들을 모아봤습니다.](https://youtu.be/yz8Bqi2njVY) · 2026년 12월 28일 오전 8시(한국시간)

[업로드 및 편성 기록](publishing/youtube-upload.json)에 검수본 해시와 공개 일정, 언어별 작업을 남겼다. 업로드한 썸네일은 youtube.jpg이며, cover.jpg는 로컬 검수 페이지용이다. 재현 작업에서 영상이나 설명을 다시 만들 때는 게시 시점의 [한국어](publishing/description.ko.txt)와 [영어](publishing/description.en.txt) 설명을 보존한다.
