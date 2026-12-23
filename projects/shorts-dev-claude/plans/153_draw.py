"""Labels for 153: the pan that lets balls through, the solid layer, the grenade home run, the test build that escaped and what the pan covers."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        top('어? 안 막아 주네!' if u > 0.3 else '공을 막아 줘!', 'red' if u > 0.3 else 'yellow'); x, y = at('pan')
        if v('pass0') or v('pass1') or v('pass2'): K.tag(x + 40, y, '쑥~', 'red', 58)
        else: K.tag(x, y, '모양만!', 'white', 46)
    if shot == 'D2':
        m = v('made'); top('이제 부딪힌다!' if m else '투명한 막을 칙칙!', 'mint' if m else 'yellow'); x, y = at('pan')
        if v('bang'): K.tag(x - 60, y - 6, '깡!', 'mint', 70)
        elif m: K.tag(x, y, '충돌 판정', 'mint', 48)
    if shot == 'D3':
        h, g = v('hitg'), v('home'); top('오늘 일 끝!' if g else '넘어갔습니다~!' if h else '수류탄이 날아온다!', 'mint' if h else 'red')
        if not h: x, y = at('gr'); K.tag(min(x, 850), y, '수류탄', 'white', 44)
        if g: x, y = at('dev'); K.tag(min(x, 850), y, '퇴근~', 'white', 56)
    if shot == 'D4':
        o, j = v('outg'), v('joy'); top('모두에게 배달 완료…?!' if j else '앗, 나가면 안 되는데!' if o else '데굴데굴…', 'red' if o or j else 'yellow'); x, y = at('gate'); K.tag(x, y, '공개', 'mint', 54)
        if not j: x, y = at('box'); K.tag(x, y, '시험 중', 'yellow', 48)
    if shot == 'D5':
        n = int(v('cnt')); top(['총알이 온다!', '총알 깡!', '총알 깡깡!', '총알 깡깡깡!', '테니스공도 깡!', '수류탄도 깡!'][min(n, 5)], 'mint' if n else 'red')
        if v('bang'): x, y = at('hit'); K.tag(x, y, '깡!', 'yellow', 74)
    if shot == 'D6':
        n = int(v('cnt')); top('엉덩이 철벽 방어!' if n else '허리에 슥~', 'mint' if n else 'yellow')
        if v('bang'): x, y = at('hit'); K.tag(x + 40, y, '깡!', 'yellow', 74)
        if n: x, y = at('hero'); K.tag(x, y, '응?', 'white', 58)
    if shot == 'D7':
        n = int(v('n')); top(['어디든 막아 줄까?', '팬이 가린 곳은 멀쩡!', '등은 못 막아요!', '다리도 못 막아요!'][n], 'yellow' if n == 0 else 'mint' if n == 1 else 'red')
        for i, (k, s, c) in enumerate((('p0', 'O 막음', 'mint'), ('p1', 'X 철퍼덕', 'red'), ('p2', 'X 철퍼덕', 'red'))):
            if n > i: x, y = at(k); K.tag(x, y, s, c, 50)
def game(K, shot, t):
    if shot == 'G1' and 0.4 < t: K.tag(492, 90, '이게 방패라고?', 'yellow', 56)
    if shot == 'G2' and t > 1.6: K.tag(492, 90, '팬을 번쩍!', 'mint', 58)
