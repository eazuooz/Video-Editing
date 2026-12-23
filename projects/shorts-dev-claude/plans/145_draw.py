"""Labels for 145: tofu turf war with measured shares, the nose, hiding from above, the visible person, the puzzling rabbit and the squid."""
import math
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        top('두부 땅따먹기, 시작!'); x, y = at('w'); K.tag(x, y, '하얀 두부', 'white', 46); x, y = at('b'); K.tag(x, y, '검은깨 두부', 'white', 46)
        w, b = v('pw'), v('pb'); m = 92 + 800 * (w / (w + b) if w + b > 0.5 else 0.5); K.box(92, 812, 892, 872, '#101a2c', 4, '#101a2c'); K.box(92, 812, m, 872, '#fbfbf8', 1, '#fbfbf8'); K.box(m, 812, 892, 872, '#3a3b46', 1, '#3a3b46'); K.text(170, 842, f'{w:.0f}%', '#23242c', 46, 0); K.text(814, 842, f'{b:.0f}%', 'white', 46, 0)
    if shot == 'D2':
        n = v('hasNose'); top('먹물은 코에서 찍!' if v('squirt') else '코를 달았다!' if n else '너… 어디가 앞이야?', 'mint' if n else 'yellow')
        if not n:
            for k, s in (('L', '앞?'), ('R', '뒤?')): x, y = at(k); K.tag(x, y + 10 * math.sin(t * 9), s, 'white', 60)
        elif not v('squirt'): x, y = at('nose'); K.tag(x + 70, y - 90, '뿅!', 'yellow', 84)
    if shot == 'D3':
        h = v('hid'); top('하얀 두부가 사라졌다!' if h else '하얀 땅으로 스르륵~', 'mint' if h else 'yellow')
        if v('seek'): x, y = at('foe'); K.tag(x, y - 118, '어디 갔지?', 'white', 54)
        if h and u > 0.72:
            x, y = at('me')
            for i in range(16): a = i * math.pi / 8 + t; K.line((x + 100 * math.cos(a), y + 100 * math.sin(a)), (x + 100 * math.cos(a + 0.22), y + 100 * math.sin(a + 0.22)), 'mint', 9)
            K.tag(x, y + 150, '여기 있지롱~', 'mint', 52)
        elif not h: x, y = at('me'); K.tag(x, y + 120, '하얀 두부', 'white', 46)
    if shot == 'D4':
        m, s = v('man'), v('see'); top('숨었는데 다 티 나!' if s else '짠! 사람이 됐다' if m else '두부로는 안 팔릴 것 같아…', 'red' if s else 'mint' if m else 'yellow')
        if s: x, y = at('foe'); K.tag(x, y, '거기 있네!', 'yellow', 58)
        if m and s: x, y = at('me'); K.tag(x, y - 40, '헉!', 'white', 60)
    if shot == 'D5':
        n = int(v('why')); top('근데… 토끼가 왜?' if n else '하얀 토끼 등장!', 'red' if n else 'yellow')
        for k, (m, s) in enumerate((('a', '왜 토끼야?'), ('b', '왜 쏴?'), ('bun', '글쎄요…'))):
            if n > k: x, y = at(m); K.tag(x, y + 8 * math.sin(t * 8 + k), s, 'white', 54)
    if shot == 'D6':
        o = v('out'); top('오징어다!' if o else '가만… 먹물 하면?', 'mint' if o else 'yellow')
        if not o: x, y = at('bump'); K.text(x, y - 30 + 10 * math.sin(t * 10), '?', 'yellow', 150, 8)
    if shot == 'D7':
        s = int(v('st')); top(('쏠 땐 사람!', '숨을 땐 오징어!', '다시 사람으로 짠!')[s], ('yellow', 'mint', 'yellow')[s])
        if s == 1 and 'swim' in marks and u > 0.52: x, y = at('swim'); K.tag(x, y - 30, '쏙~', 'mint', 64)
def game(K, shot, t):
    if shot == 'G1' and 0.4 < t < 1.7: K.tag(492, 110, '먹물 발사!', 'yellow', 60)
    if shot == 'P1' and 0.35 < t < 1.1: K.tag(492, 790, '지금은 오징어!', 'yellow', 58)
    if shot == 'G2' and 0.8 < t < 1.65: K.tag(500, 640, '쏙! 숨었다', 'mint', 58)
