# 패미컴과 NES에서 소리가 잠시 사라지는 이유

게임기가 소리를 낼 자리는 정해져 있어요. 그 자리를 채널이라고 합니다. 음악과 효과음이 같은 자리를 쓰려면 어느 쪽을 들려줄지 정해야 합니다.

| 기본 채널 | 살펴볼 것 |
|---|---|
| 펄스 1과 2 | 성벽처럼 위와 아래로 움직입니다. 높이를 유지하면서도 한 주기에서 높은 쪽에 머무는 비율인 듀티 사이클을 바꾸면 느낌이 달라집니다. |
| 삼각파 | 작은 계단을 따라 올라갔다 내려옵니다. 베이스를 따라가며 들어 보세요. |
| 노이즈 | 거친 소리가 사라지는 속도를 바꾸면 짧은 타격이나 긴 바람처럼 들릴 수 있어요. |
| DMC | 델타 변조로 기록한 표본을 재생할 수 있습니다. 값을 조금씩 올리거나 내려 소리를 따라갑니다. |

## 어떤 차이를 들어 볼까요?

- 동전이 튀어 오를 때 낮은 음이 끊기는지 귀를 기울여 보세요. 처음엔 한 자리를 비우고 두 번째엔 두 소리를 겹쳤어요. 영상의 소리는 이 차이를 가르치기 위한 별도 실험입니다.
- 같은 목소리를 원래 녹음과 계단으로 따라간 버전으로 들어 보세요. 시연에서는 초당 8천 번, 한 번에 두 단위만 움직이게 했어요. 원래 기기와 구분해 이해하기 위한 단순화입니다.
- 카트리지의 저장 공간을 늘리면 더 긴 녹음을 담을 수 있어요. 소리 칩을 더하는 방법은 새 소리가 본체와 섞이는 연결도 필요합니다.

## 자료

- [패미컴과 NES의 음원 구성과 당시 게임 사례](https://www.youtube.com/watch?v=eyQSb_tC0Fg)
- Mesen2의 [펄스](https://github.com/SourMesen/Mesen2/blob/master/Core/NES/APU/SquareChannel.h), [삼각파](https://github.com/SourMesen/Mesen2/blob/master/Core/NES/APU/TriangleChannel.h), [노이즈](https://github.com/SourMesen/Mesen2/blob/master/Core/NES/APU/NoiseChannel.h), [델타 변조](https://github.com/SourMesen/Mesen2/blob/master/Core/NES/APU/DeltaModulationChannel.cpp), [디스크 시스템](https://github.com/SourMesen/Mesen2/blob/master/Core/NES/Mappers/FDS/FdsAudio.cpp) 구현
- [슈퍼 마리오브라더스 녹화](https://www.youtube.com/watch?v=HGmyQS09VGQ) · Gameplay Project · [YouTube CC BY](https://support.google.com/youtube/answer/2797468?hl=ko) · 게임 Nintendo. 일부 발췌, 원음 제거, 여백 정리, 속도 조절 및 해설과 자체 실험음 추가.
