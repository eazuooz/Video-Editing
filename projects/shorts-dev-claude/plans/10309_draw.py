"""Labels for 10309."""
def game(K, shot, t):
    if shot == 'G1' and t > 0.9: K.tag(492, 846, 'PC에서 명령어를 써야만 갈 수 있다', 'white', 44)
    if shot == 'G2': K.tag(492, 44, '무기, 갑옷까지... 종류별 상자에!', 'yellow', 46)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0))
    if shot == 'D1':
        K.tag(492, 44, '장치가 맵 끝에 있으면', 'yellow', 50)
        if v('run') and not v('err'):
            K.line((170, 118), (814, 118), 'ink', 22, None); K.line((170, 118), (814, 118), 'grey', 8, None); K.line((170, 118), (170 + 644 * v('prog'), 118), 'gold', 10, None); K.ring(170 + 644 * v('prog'), 118, 15, 'gold', 9)
        K.tag(492, 864, '안 되네... 처음부터 다시!' if v('err') else ('확인하러 또 달리는 중' if v('round') > 1 else '확인하러 달리는 중') if v('run') else '장치 고치는 중', 'red' if v('err') else 'white', 50)
    if shot == 'D2':
        if v('room'): K.tag(492, 44, '토이 박스 Toy Box: 장치만 모은 시험 방', 'cyan', 44)
        if v('ok'): K.tag(492, 864, '물 + 용암 = 징검돌! 합격', 'mint', 52)
    if shot == 'D3':
        K.tag(492, 44, '물 + 전기 = 찌릿! 탈락' if v('err') else '물 + 전기 = ?', 'red' if v('err') else 'yellow', 52)
    if shot == 'D4':
        K.tag(492, 44, '합격한 장치만 진짜 맵으로', 'yellow', 50)
        if v('won'): K.tag(492, 864, '보물까지 도착!', 'mint', 52)
