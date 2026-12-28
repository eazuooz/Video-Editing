# 손맛을 만드는 이펙트, 세 장으로 읽어 보기

싸우는 캐릭터가 한곳에 겹치면 큰 불꽃만 기억에 남습니다. 이때 잠깐 멈추고 물어보세요. 방금 무슨 일이 일어났나요? 어느 쪽으로 날아갔나요?

## 장면 하나를 세 장으로 나누기

| 고를 때 | 눈여겨볼 곳 | 영상에서 볼 수 있는 단서 |
|---|---|---|
| 빛이 켜지기 직전 | 동작을 시작한 손발 | 칼을 든 손과 바닥에 닿기 전의 발 |
| 가장 크게 바뀐 순간 | 빛이 모인 곳, 퍼지는 방향 | 태도가 남기는 선, 착지점에서 솟는 파편 |
| 빛이 빠진 뒤 | 다음 행동을 알려 주는 흔적 | 날아가는 연기, 바퀴 옆 불꽃, 수면의 파문 |

처음엔 보통 속도로 보세요. 동작이 잘 읽히는지 먼저 판단합니다. 다음에는 속도를 4분의 1로 낮춰 세 장을 고릅니다. 영상에서 왼쪽이 멈춰 있는 장면은 오른쪽에서 그 순간의 앞뒤를 5분의 1 속도로 재생합니다. 게임 내부의 충돌 판정을 확인하려면 플레이 화면과 별도로 게임 기록을 살펴봐야 합니다.

## 같은 움직임에 효과를 넣고 빼는 실험

유니티에서 [KayKit Adventurers](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/tree/672074b73ba276876a19e8816ecdc5241817ab47)의 기사에게 마법 발사와 착지 동작을 재생했습니다. 클립은 그대로 두고 네 번씩 찍었습니다.

- 마법은 손만 보이게 한 다음 빛 한 점, 꼬리, 미리 켜지는 고리를 차례로 더했습니다. 멈춰 있는 화면만 봐도 꼬리의 어느 쪽 끝이 앞인지 짐작할 수 있습니다.
- 착지는 몸만 보이는 모습, 흙먼지, 돌 조각이 함께 튀는 모습, 마지막 효과를 늦춘 모습으로 나눴습니다. 초당 60장을 기준으로 12장을 뒤로 밀면 0.2초가 됩니다. 실제로 발이 닿는 시각은 네 번 다 같습니다.

직접 만들어 본다면 마지막에 효과를 모두 꺼 보세요. 쏜 방향이 흐릿해졌다면 꼬리부터, 손을 내미는 걸 놓쳤다면 미리 모이는 빛부터 다시 켜세요.

## 자료와 녹화 출처

- [슬로 모션으로 보는 이펙트](https://www.youtube.com/watch?v=353K_6kPqeE)
- [슈퍼 스매시브라더스 얼티밋 · 용사](https://www.youtube.com/watch?v=oX3RHKcbCnE) · SpectreBull / LongplayArchive · Nintendo
- [슈퍼 스매시브라더스 얼티밋 · 피치와 비탈](https://www.youtube.com/watch?v=663UvTXbzbM) · LongplayArchive · Nintendo
- [몬스터 헌터 월드 아이스본](https://www.youtube.com/watch?v=xfIAKZ_dwwg) · RayNoS · Capcom
- [스트리트 파이터 6 장기에프 소개](https://www.youtube.com/watch?v=p42eilV3Cyk) · Capcom France · Street Fighter 6 ©CAPCOM · YouTube CC BY 표시
- [데드 셀](https://www.youtube.com/watch?v=pCsbEAwCrTc) · Marrevca
- [컵헤드](https://www.youtube.com/watch?v=ULZbwZUIDUM) · LongplayArchive
- [마리오 카트 8 디럭스](https://www.youtube.com/watch?v=byjxUYfdXrY) · Spazbo4 / LongplayArchive · Nintendo
- [모여봐요 동물의 숲](https://www.youtube.com/watch?v=kfiiYm3iuKY) · LongplayArchive · Nintendo
- [스플래툰 3 새먼 런](https://www.youtube.com/watch?v=lMZ4imltwcw) · Squid, Kid, Salmonid · Splatoon 3 ©Nintendo · YouTube CC BY 표시
- [클레르 옵스퀴르 33 원정대](https://www.youtube.com/watch?v=lfrg85f6TyI) · Zutch Korr / Sandfall Interactive
- 게임 화면은 필요한 구간을 발췌해 원음을 빼고 감속·정지·확대와 해설 표시를 더했습니다. 단색 무대는 얌얌코딩이 직접 연출해 촬영했습니다.
