"""Labels for 202. The painted surfaces are computed by our own projection shader (Stamp.shader); the picture and the sizes are ours.
That floor marks in Elden Ring are drawn as decals is from a third-party frame analysis; how the game keeps them off characters is not stated there."""
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 70, '무늬는 몸에 안 찍힌다', 'yellow', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 70, '핏자국 = 데칼로 그린 그림', 'gold', 42)
    if shot == 'G2' and t >= 0.8: K.tag(492, 852, '중요한 것은 누가 받을지', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; w = v('w'); bot = lambda s, c='white': K.tag(492, 852, s, c, 42)
    if shot == 'D1':
        x, y = m('box'); K.tag(x + 60, y - 30, '비추는 상자', 'cyan', 32)
        if w < 0.22: bot('그림 한 장을 들고')
        elif w < 0.62: bot('상자 안을 훑으며 비춘다', 'gold')
        else: bot('돌이든 턱이든 다 찍힌다', 'green')
    if shot == 'D2':
        if w < 0.50: bot('그런데 상자에 들어서면')
        else: x, y = m('hero'); K.tag(x, y - 20, '몸에도 찍혔다!', 'red', 36); bot('표면이면 가리지 않는다', 'red')
    if shot == 'D3':
        if w < 0.50: bot('상자를 납작하게 누르면', 'gold')
        else:
            x, y = m('hero'); K.tag(x, y - 20, '몸은 깨끗', 'green', 34); x, y = m('rock'); K.tag(x - 70, y - 46, '돌은 잘렸다', 'red', 34); bot('울퉁불퉁한 곳이 비어 버린다', 'red')
    if shot == 'D4':
        x, y = m('ground'); K.tag(x, y + 34, '땅: 받는다', 'green', 34); x, y = m('hero')
        if w < 0.38: K.tag(x, y - 20, '캐릭터: 받는다', 'red', 34); bot('물체마다 이름표를 단다', 'gold')
        else: K.tag(x, y - 20, '캐릭터: 안 받는다', 'green', 34); bot('상자 안에 서 있어도 깨끗하다', 'green')
    if shot == 'D5':
        x, y = m('hero')
        if w < 0.30: bot('거꾸로, 땅은 안 받게 하면')
        else: K.tag(x, y - 20, '캐릭터만 받는다', 'gold', 34); bot('몸에만 무늬가 남는다', 'green')
