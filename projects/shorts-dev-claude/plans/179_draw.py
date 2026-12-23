"""Labels for 179: a goal net made of dots and strings; the depth figures are read from our own simulation."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 56)
    if shot == 'D1':
        g = v('vGone'); top('줄을 지우면, 점만 남아요!' if g > 0.5 else '골망을 가까이 보면…', 'mint' if g > 0.5 else 'yellow')
        if g > 0.9: x, y = at('mDot'); K.ring(x, y, 24, 'mint', 5); K.tag(x + 8, y - 62, '점', 'mint', 50)
    if shot == 'D2':
        top('이웃한 점끼리 줄로 잇기')
        if v('vHi'): x, y = at('mStr'); K.tag(x, y - 64, '줄: 길이가 정해져 있어요', 'yellow', 42)
    if shot == 'D3':
        w = v('vWind'); top('흔들어도 테두리는 그대로!' if w else '골대에 닿은 점은 고정!', 'mint' if w else 'yellow')
        if v('vPin') > 0.35: x, y = at('mPin'); K.tag(x, y + 60, '고정', 'yellow', 46)
        if w: x, y = at('mFree'); K.tag(x, y + 64, '움직이는 점', 'mint', 42)
    if shot == 'D4':
        p = v('vPush'); top('공이 점을 밀었다!' if p else '공이 날아와요', 'red' if p else 'yellow')
        if p: x, y = at('mHot'); K.tag(x - 215, y + 6, '늘어난 줄', 'red', 46)
    if shot == 'D5':
        n = int(v('vPass')); top(f'줄 길이 고치기 {n}번째' if n else '늘어난 줄이 양쪽 점을 당겨요', 'mint' if n else 'yellow')
    if shot in ('D6', 'D7', 'D8'):
        top({'D6': '아주 빠르게 계속 반복!', 'D7': '줄: 잘 늘어나게', 'D8': '줄: 뻣뻣하게'}[shot], 'yellow' if shot == 'D6' else 'mint')
        if v('vHit'):
            K.tag(300, 830, f"가장 깊이 {v('vMax'):.2f} m", 'white' if shot == 'D6' else 'mint', 46)
            if shot != 'D6': K.tag(720, 830, f"처음 설정 {v('vBase'):.2f} m", 'white', 38)
def game(K, shot, t):
    if shot == 'G1' and t > 2.0: K.tag(492, 96, '골망이 출렁!', 'yellow', 56)
    if shot == 'G2' and t > 2.55: K.tag(492, 96, '공을 받아 낸 골망', 'mint', 54)
