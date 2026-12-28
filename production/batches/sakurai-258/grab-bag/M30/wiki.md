# 브라운관 디스플레이 | 옛날 게임을 새 TV에 연결하면 왜 다르게 보일까?

파란 칸과 노란 칸이 촘촘히 번갈아 있는 무늬를 상상해 보세요. 멀리서 볼 때 두 색이 섞여 보인다면 그 사이 색을 한 가지 더 표현할 수 있습니다. 점의 배치를 이용하는 디더링입니다. 점 하나하나를 아주 잘 구분하는 화면으로 옮기면 무늬의 느낌도 달라집니다.

## 빛 한 점을 따라가 봅시다

브라운관은 전자 빔이 형광체에 닿은 자리를 밝힙니다. 화면을 훑으면서 한 줄씩 그림을 그립니다. 이때 빛이 언제 생기는지까지 지켜보는 주변 기기도 있었습니다. 닌텐도의 광선총 재퍼는 예를 들어 검게 꺼진 화면 다음에 표적 자리만 밝아졌을 때 빛을 읽습니다. 표시가 늦으면 같은 곳을 겨눠도 게임이 기다리던 때를 놓칠 수 있습니다. [컬러 브라운관 구조](https://www.cns.nyu.edu/~david/courses/perceptionGrad/Readings/WandellApp.pdf#page=13) · [닌텐도 특허](https://patents.google.com/patent/US4813682A/en)

## 두 필드와 240p

컬러 NTSC 방송의 한 프레임은 그림을 그리지 않는 구간까지 525줄입니다. 한 번씩 내려가는 묶음인 필드는 초당 약 59.94개입니다. 한 프레임을 이루는 두 필드가 엇갈리므로 움직이는 장면을 단순히 포개면 가장자리가 빗살처럼 보일 수 있습니다. 북미판 NES는 연속된 두 번의 주사에서 같은 위치의 줄을 사용합니다. 흔히 240p라고 부르는 신호입니다. [ITU 방송 규격](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.470-6-199811-S%21%21PDF-E.pdf#page=2) · [NES 출력](https://www.nesdev.org/wiki/NTSC_video)

## 직접 비교하기

점수판이 왼쪽 끝에 붙어 있다면 테두리로 화면 일부를 가려 보세요. 집마다 다른 TV에서 가장자리가 가려질 때도 숫자를 읽을 수 있도록 중요한 정보를 안으로 들여놓습니다. 소닉 오리진스의 게임 화면에 가상의 테두리를 씌운 실험입니다. [가장자리 표시](https://www.nesdev.org/wiki/Overscan) · [게임 장면 제공 LongplayArchive](https://www.youtube.com/watch?v=clx9AhqOXq4)

[관련 강연](https://www.youtube.com/watch?v=9FDDPZtWvhM) · [영문 자막 전사](https://raw.githubusercontent.com/flossbud/sakurai-game-design/b6ddbf46278d828affc4e625d4ae3deadb522919/episodes/transcripts/252-crt-displays.md) · [디스플레이 시간 측정](https://pubmed.ncbi.nlm.nih.gov/29532446/)
