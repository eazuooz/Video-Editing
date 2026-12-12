# 얌얌코딩 게임 개발 쇼츠 제작 목록

2026년 12월 12일 한국 시간 기준 공개 Shorts 탭을 대상으로 한 기획 자료다. 일반 동영상과 라이브는 포함하지 않았다.

| 공개 목록 | 공개 쇼츠 | 게임 개발 관련 |
| --- | ---: | ---: |
| [저세상개발자](https://www.youtube.com/@저세상개발자/shorts) | 78 | 65 |
| [데브조생](https://www.youtube.com/@데브조생/shorts) | 95 | 95 |
| [Gamit](https://www.youtube.com/@gamit_log/shorts) | 65 | 65 |
| 합계 | 238 | 225 |

## 검토 방법

- 공개 목록을 yt-dlp의 extract_flat으로 기본 언어와 한국어에서 대조했다. 원본 ID와 주소를 보존하고 여행, 일반 개발 이야기 등 13개는 제외 사유를 기록했다.
- 해당 영상 225편에서 길이를 열 등분하고 각 구간의 중앙 부근을 한 장씩 추출했다. 모든 영상의 약 5%, 35%, 65%, 95% 지점 화면을 순서대로 살폈고 일부는 열 장을 추가로 검토했다. 이 검토는 표본 관찰이며 편집점 실측, 전편 실시간 시청, 전체 청취는 남아 있다.
- 원본 225개를 소재와 시연 질문이 겹치는 경우 묶어 208개 주제로 정리했다. 신규 185개 중 조건을 바꿔 결과를 쉽게 비교할 수 있는 12개를 앞에 놓고 관찰한 전개를 요약했다. 기존작과 대조할 19개 및 이미 예약된 4개는 별도 구분했다. 분류와 우선순위는 편집 제안이다.
- 새 가제와 Unity 시연안은 자체 기획이다. 원본 영상과 소리는 사용자 요청에 따른 로컬 분석용이다. 재배포하거나 완성본에 삽입하지 않는다. 제작 단계에서 기술 검증, 발화와 전개 확인, 사용할 영상과 오디오에 대한 권리 확인을 거친다.

## PC에서 확인

- [제작 목록](file:///D:/YamyamProduction/shorts-game-dev-catalog/v1/output/index.html)에서 제목과 기술을 검색하고 원본별 시간순 표본 및 분석용 MP4를 볼 수 있다. 컷 버튼은 표본 근처로 재생 위치를 옮긴다. 원본 제목은 해당 공개 YouTube 주소를 연다.
- [CSV](file:///D:/YamyamProduction/shorts-game-dev-catalog/v1/output/목록.csv)는 원본별 238행이다. 동일한 기획 순번으로 묶인 행은 한 주제에 연결된 여러 출처다.
- output과 work 폴더는 같은 상위 폴더에 둔다. 미디어는 D 드라이브에만 저장한다. catalog.json의 sha256은 무음 원본 영상 스트림 파일 기준이다.

## 기존 로컬 자료로 다시 생성

D:/Github/VideoEditing에서 실행한다. D:/YamyamProduction/shorts-game-dev-catalog/v1/work 안에 A·B·C 목록 JSON, 영상별 메타데이터와 무음 MP4, M4A, JPG가 필요하다. FFmpeg와 FFprobe를 사용한다. 예약 정보와 기존작 대조에는 해당 프로젝트 파일을 사용한다.

```powershell
$folder = 'production/batches/shorts-game-dev-catalog-20261212'
& ./qwen3-tts/.venv/Scripts/python.exe -X utf8 "$folder/combine.py" all
& ./qwen3-tts/.venv/Scripts/python.exe -X utf8 "$folder/catalog.py"
```

combine.py는 기존 분석본을 덮어쓰지 않는다. 영상과 음성을 재인코딩 없이 결합하고 각 파일에 두 스트림이 있으며 길이 차이가 1초 미만인지 검사한다. catalog.py는 원본 파일 해시, 원본 URL 중복, 기획별 연결 누락을 검사하고 catalog.json, HTML, CSV를 갱신한다.
