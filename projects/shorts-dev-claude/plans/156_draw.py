"""Labels for 156: the chain whose length is set by the hooking moment, by keys, and by the game itself."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        h, l = v('vHook'), v('vLand'); top('착지 성공!' if l else '지금 걸면, 줄은 이만큼!' if h else '사슬을 언제 걸까?', 'mint' if h else 'yellow')
        if v('vHang'): x, y = at('mMid'); K.tag(x + 130, y, '짧은 줄', 'mint', 50)
    if shot == 'D2':
        h, c = v('vHook'), v('vCrash'); top('줄이 길어서 쿵!' if c else '조금 일찍 걸었더니…', 'red' if c else 'yellow')
        x, y = at('mOld'); K.tag(x + 40, y + 50, '아까 건 곳', 'white', 38)
        if v('vHang'): x, y = at('mMid'); K.tag(x + 130, y, '긴 줄', 'red', 50)
        if c: x, y = at('mHero'); K.tag(x, y, '아야!', 'red', 60)
    if shot == 'D3':
        up, dn = v('vUp'), v('vDown'); top('아래 키 = 줄 풀기' if dn else '위 키 = 줄 감기' if up else '위아래 키로 줄 조절!', 'mint' if up or dn else 'yellow')
        x, y = at('mK0'); K.tag(x - 150, y, '감기', 'mint' if up else 'white', 46); x, y = at('mK1'); K.tag(x - 150, y, '풀기', 'mint' if dn else 'white', 46)
    if shot == 'D4':
        top('누를 게 너무 많아!', 'red'); x, y = at('mHero'); K.tag(max(110, x), y, ['어?', '어어?', '으악!'][int(t * 2) % 3], 'white', 54)
    if shot == 'D5':
        h, l = v('vHook'), v('vLand'); top('가뿐하게 착지!' if l else '줄이 저절로 척!' if h else '이번에도 일찍 걸었는데…', 'mint' if h else 'yellow')
        x, y = at('mX'); K.tag(x + 80, y + 50, '원래는 여기서 쿵', 'red', 40)
        if h: x, y = at('mCog'); K.tag(x, y, '자동!', 'yellow', 50)
    if shot == 'D6':
        w = int(v('vWind')); top(['사슬을 걸고…', '와인딩으로 휙!', '천장 타고 슥슥!', '도착!'][w], 'yellow' if w == 0 else 'mint')
    if shot == 'D7':
        n = int(v('vNum')); top('고친 숫자, 500개 넘게!' if n >= 500 else '고치고, 또 고치고…', 'mint' if n >= 500 else 'yellow'); K.tag(492, 846, f'{n}개' + ('+' if n >= 500 else ''), 'white', 66)
def game(K, shot, t):
    if shot == 'G1' and t > 0.9: K.tag(492, 96, '사슬 팔로 휙!', 'yellow', 56)
    if shot == 'G2' and 0.2 < t < 1.8: K.tag(492, 96, '사슬을 감아 천장으로!', 'mint', 54)
