# 자료와 사실 확인 — AI 복제와 인디게임

확인일: 2026-12-01. 제공된 원문 전체를 읽고 학습 논리를 대조했다. 아래 외부 자료는 웹으로 본문을 확인했다. 사용자의 원문은 재구성용 연구 자료이며 편집 영상·음원에는 포함하지 않는다.

## 원문과 재구성

- 사용자 제공 전체 대본: `production/local/source-transcript.txt` (Git 제외).
- 참고 영상: https://www.youtube.com/watch?v=m_n9q23pLOU
- 장면별 대응·생략·정정 이유: `planning/production-plan.json`.
- 광고·개인적인 매출/피해 일화·미확인 업계 비율은 제외했다. 실제 게임의 관찰 가능한 기능으로 예시를 독립적으로 설명한다.
- 논지: 복제 위험을 검토하면서도 완성·피드백·발견의 기회를 함께 확보한다. 복제 확률이나 보호 설정의 성공률을 만들어 내지 않는다.

## 실제 화면

| 게임 | 자료 | 역할 | 편집·권리 검토 |
|---|---|---|---|
| Way Too Many Fish! | [공식 Steam 페이지·게임플레이 트레일러](https://store.steampowered.com/app/4564070/) | 물고기 분류와 탐험·성장 흐름 | 관찰한 게임을 직접 비평하는 제한된 발췌. 공식 게시를 무제한 재사용 허가로 보지 않음. 별도 음악 권리 미확인으로 트레일러 음원 제외. |
| Desktop Cat Cafe | [공식 Steam 페이지](https://store.steampowered.com/app/2978180/Desktop_Cat_Cafe/) · [개발자 홈페이지](https://www.desktopcatcafe.com/) | 바탕화면 카페·배치·움직임·꾸미기 | 홈페이지는 언론/콘텐츠 제작자용 자료를 제공. 직접 분석하는 짧은 트레일러 발췌이며 포괄 허가로 확대하지 않음. 음원 제외. |
| 모여봐요 동물의 숲 | [LongplayArchive 녹화](https://www.youtube.com/watch?v=kfiiYm3iuKY) | 기다림→낚아 올림→성공 반응 | 녹화자 채널 소개의 변형·해설을 동반한 짧은 발췌와 출처 표기 허용을 확인했다. 원본3156~3178초의 영상·음원 합본을 새로 확보하고 다섯 시점의 프레임을 대조했다. 기존 영상0초는 새 합본2초에 대응한다. 같은 합본의 소리를 이 위치로 맞춰 사용하며, 실제 청취 여부는 별도로 기록한다. Nintendo 가이드와 녹화물의 권리는 별도로 기록. |

모든 선택 동영상은 디코딩 기준1920×1080이다. 출처 URL·파일 해시·원본 길이·캡처 이미지 URL은 `media.json`; 실제 사용 범위는 렌더 타임라인으로 확정한다. 공식 정지 이미지 분석은 움직이는 게임플레이 시간에 산입하지 않는다.

Nintendo 기준: https://www.nintendo.co.jp/networkservice_guideline/en/index.html . 자체 해설·비평을 동반하며 Nintendo 콘텐츠 정책을 제3자 녹화물의 포괄 허가로 대체하지 않는다.

## 기술·법률 설명의 1차 근거

| 장면 | 확인한 범위 | 근거 |
|---|---|---|
| 04 | Steam 노출은 여러 신호를 사용. 위시리스트를 추천 보장 점수로 설명하지 않음. 출시 알림과 관심 연결 역할. | https://partner.steamgames.com/doc/marketing/visibility |
| 09 | 아이디어·절차·작동 방법과 구체적인 표현 구분. 게임 이름/상표는 별도 문제. | https://www.copyright.gov/help/faq/faq-protect.html · https://www.copyright.gov/register/tx-games.html |
| 09 | 개별 요소뿐 아니라 창작적인 선택·배열·유기적 조합 검토. | 대법원2019.6.27 선고2017다212095: https://law.go.kr/LSW/precInfoP.do?precSeq=208504 |
| 10 | Steam 데모는 본편과 연결된 별도 앱으로 구성 가능. 불필요한 본편 파일을 제외하는 것은 이 영상의 배포 설계 권고이며 Steam의 일률적 의무로 말하지 않음. | https://partner.steamgames.com/doc/store/application/demos |
| 11 | IL2CPP는 C#의 IL을 C++로 변환한 뒤 네이티브 코드로 컴파일. 이미지·음원 암호화와 별도. | https://docs.unity.com/en-us/engine/6000.0/manual/programming-environment/scripting-backends/il2cpp |
| 12 | Godot 암호화 키를 포함한 내보내기 템플릿을 직접 컴파일하는 절차. | https://docs.godotengine.org/en/stable/engine_details/development/compiling/compiling_with_script_encryption_key.html |
| 12 | Unreal 프로젝트 설정의 pak 인덱스 및 데이터 암호화 범위. 엔진별 보안 순위를 주장하지 않음. | https://dev.epicgames.com/documentation/en-us/unreal-engine/project-section-of-the-unreal-engine-project-settings |

법률 설명은 위 관할·자료를 구분한 일반 개념 설명이다. 특정 게임의 침해 여부·승소·플랫폼 삭제 결과를 단정하지 않는다. 원문에 있는 ‘부자라면 아이디어를 저작권/상표로 보호 가능’ 농담은 사실로 옮기지 않는다.

## 자체 제작·음원

- 관계도·데모 패키지·컴파일 흐름·기록 도식: 얌얌코딩 자체 Motion Canvas 제작.
- 말소리: 승인된 본인 음성 레퍼런스와 로컬 Qwen3-TTS. 실제 생성과 음성 QA 상태는 제작 기록에서 구분.
- 배경음악: **Nimbus — Eveningland (YouTube Audio Library)**. 기존 승인 파일과 `shared/assets/music/youtube-audio-library/Nimbus-Eveningland.LICENSE.md` 사용. 음원 출처 설명을 최종 더보기 절대 하단에 유지.
- 인트로·멤버십: 기존 승인된 원본 브랜드/인물 식별자를 유지한 미디어 사용. 새 인물/회원 이름을 임의 생성하지 않음.
