# 점멸 효과 | 하얗게 빛냈는데 왜 캐릭터가 사라질까?

[공개 영어 자막 전사](https://raw.githubusercontent.com/flossbud/sakurai-game-design/b6ddbf46278d828affc4e625d4ae3deadb522919/episodes/transcripts/223-flashing-effects.md)를 검토하고, 화면 전체와 캐릭터의 변화, 가산 합성, 밝은 배경에서의 대비, 카메라 거리와 상태, 림 라이트 순서로 설명을 설계했다.

## 실험 촬영 전 결정

1. [메트로이드 드레드](https://www.youtube.com/watch?v=jArH7sNGnB4)의 크레이드 상처, [컵헤드](https://www.youtube.com/watch?v=ULZbwZUIDUM)의 피격과 체력, [ARMS](https://www.youtube.com/watch?v=5YfjnU40JWg)의 푸른 윤곽을 정지 발췌한다. 실황에서 관찰한 밝은 영역과 게임 내부 규칙을 분리한다. 빠른 섬광을 재생하지 않는다.
2. 한 화면에서 검은 배경과 밝은 배경을 번갈아 가리지 않고, 좌우로 한꺼번에 보여 준다. 화면 전체 효과는 작은 사진 두 장으로 비교한다. 편집 중 화면 가득한 흰색 전환과 반복 점멸은 사용하지 않는다. [W3C의 점멸 설명](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)을 참고했다.
3. 유니티에서 머리와 몸의 밝기가 다른 정찰 로봇을 만든다. 카메라는 고정하고 한 번의 밝기 변화를 천천히 관찰한다. 균일한 흰빛, 어두운 띠와 밝은 면, 그림자를 유지한 밝기 변경을 비교한다. 선형 공간의 더하기와 표시 범위 상한도 따로 계산한다.
4. 같은 로봇을 두 거리에서 찍고 같은 빛이 차지하는 화면 비율을 비교한다. 흰색과 노란색을 각각 다른 상태에 배정한 예를 보이며 글자와 모양도 함께 표시한다. 실제 셰이더에서 시선과 표면의 법선으로 림 라이트를 만든 뒤 실루엣에서 읽히는 부분을 비교한다.
