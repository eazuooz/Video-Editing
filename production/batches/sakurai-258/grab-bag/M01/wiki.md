# 지연 줄이기

[24초 비교 실험](D:/YamyamProduction/sakurai-258/quality-20261220/review/M01-timing-v1/jump-and-knock.mp4). 첫 점프는 어느 발이 먼저 뜨는지 본다. 16초부터는 막대가 닿는 순간과 소리만 비교한다.

1. 준비 동작이 짧고 익숙한 점프를 고른다. 같은 자리에서 해 본 뒤 게임 모드 한 가지만 바꿔 본다. 사용하던 입력에 이미 저지연 설정이 켜져 있을 수 있다.
2. 녹화 프로그램의 미리 보기에서 느리게 느껴진다면 직접 연결한 화면과 비교한다. 소리만 늦으면 출력 기기를 한 번에 하나씩 바꾼다.
3. 픽셀 응답 시간은 색이 바뀌는 데 걸린 시간이다. 버튼을 누른 뒤 보일 때까지 재면 게임이 입력을 받아 그리는 시간도 포함된다. 어떤 구간을 쟀는지 먼저 본다.

예시에선 60fps에 여섯 장 차이를 넣었다. 6 ÷ 60초 = 100ms. 노크의 지연은 15 ÷ 60초 = 250ms다. 모두 비교를 위해 설정한 값이다.

[LG 저지연 설정](https://www.lg.com/us/support/help-library/lg-tv-how-to-enable-allm-automatic-low-latency-mode-game-optimizer-and-game-dashboard-CT10000030-20154860259552) · [Dell의 픽셀 응답 시간 설명](https://www.dell.com/en-us/shopping/fast-ips-monitors) · [현장 시연 사례](https://www.youtube.com/watch?v=gjoKKyskco4) · [대조한 자막 전사](https://raw.githubusercontent.com/flossbud/sakurai-game-design/b6ddbf46278d828affc4e625d4ae3deadb522919/episodes/transcripts/008-down-with-lag.md). 유니티 녹화는 채널 자체 제작. Cartoon City Massive Pack, rg-poly. 노크는 직접 만든 효과음이다.
