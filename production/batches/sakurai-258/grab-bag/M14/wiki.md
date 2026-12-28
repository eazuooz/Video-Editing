# 초대 커비의 첫 기둥에서 개발 도구까지

높은 기둥에 걸렸을 때 어떻게 해 줄까? 발판을 낮춰도 되고 공중에서 높이를 다시 고칠 수 있게 해도 된다. 같은 문장으로 시작한 기획이 서로 다른 동작으로 이어진다. 첫 기둥의 움직임을 팀에서 먼저 보고 이야기하면 이 차이를 일찍 발견할 수 있다.

## 방을 아껴 쓰듯 그림을 담기

1. 게임보이에서 실행할 게임의 그림과 자세를 트윈 패미컴과 트랙볼로 먼저 시험했다. 초기 목표는 512킬로비트, 바이트로 바꾸면 64킬로바이트였다. 출시판은 2메가비트다. 회고에서는 작은 목표에 맞춰 먼저 작업했다고 설명한다.
2. 등장인물의 앞부분만 다르고 뒷부분은 같다면 뒷모양을 한 번 저장해서 쓸 수 있다. 조각 네 개가 세 개로 줄어든다. 반대로 8×8 공간 두 칸이 떨어져 있다면 거기에 8×16 조각 하나를 넣을 수 없다는 것도 확인한다.
3. 스테이지 그림 자료는 주인공, 여러 곳에 함께 쓰는 요소, 그 스테이지에만 나오는 적으로 나눠 볼 수 있다. 표에서 256×256은 캐릭터 그림을 펼쳐 본 크기다.

## 적이 떨어지는 지점을 바꿔 보기

절벽만 왼쪽으로 옮기자. 바닥을 매번 확인하는 쪽은 먼저 떨어진다. 미리 짜 둔 경로는 원래 위치까지 간다. 경로를 함께 고쳐야 자연스러워진다. 초기 적의 예시에서 개발 중에 손이 더 가는 선택이 플레이 중 확인할 일을 줄여 준다.

## 기획과 출시 구분하기

피격 순간 카메라 고정, 장외로 나가면 목숨 감소, 체력별로 다른 밀려나는 거리는 개발 회고에 나온 초기 구상이다. 출시판 실황 옆에 별도 원리 그림을 붙였다. 마지막에는 가면 선의 끝 모양과 기술을 미리 시험하던 사례를 거쳐 처음 본 기둥으로 돌아온다.

## 자료와 화면
[개발 회고](https://www.youtube.com/watch?v=ZUY2AtBD6Sk) · [영어 자막 전사 대조](https://raw.githubusercontent.com/flossbud/sakurai-game-design/b6ddbf46278d828affc4e625d4ae3deadb522919/episodes/transcripts/100-development-secrets-of-the-original-kirby.md) · [25주년 공연 안내](https://www.kirby.jp/news/60/) · [게임보이판 출시 자료](https://www.nintendo.com/en-gb/Games/Game-Boy/Kirby-s-Dream-Land-275682.html)

게임보이 녹화는 [Gameplay For Editors / BradentesGameRoom](https://www.youtube.com/watch?v=lhKsShEradU) 및 [Terua / LongplayArchive](https://www.youtube.com/watch?v=yc5Yp1gKzQo). 여백 제거·정지·배속 조정과 해설을 적용하고 게임 원음은 제외했다. 원작은 Nintendo / HAL Laboratory. 게시 전에 자료별 사용 조건과 녹화자 출처를 확인한다.

후속작 공식 정지 자료는 [꿈의 샘 이야기](https://www.nintendo.com/jp/famicom/software/fmc-kir/index.html) · [슈퍼 스매시브라더스 얼티밋](https://www.smashbros.com/ko_KR/fighter/27.html) · [슈퍼 디럭스 패키지](https://www.nintendo.co.jp/clvs/soft/kirby.html)에서 확인했다.
