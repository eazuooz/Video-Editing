"""Labels for 11101. G1 one room after another, D1 everything at random, D2 a room built by hand, D3 only the room with the same door height fits, D4 the same room with other enemies and loot, D5 walking to the end, G2 other rooms, G3 a small map of what stays.
The small map in G3 is our own drawing after the biome guide named in the plan (study above, bridge to the right, dry lake below)."""
import math
IN = {'G1': 9.13, 'G2': 12.38, 'G3': 37.36}
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 12: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def height(K, a, b, c):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); shaft(K, m, a, c, 9, 30); shaft(K, m, b, c, 9, 30)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 330,0,1400,1080 leaves navy bands of 74 px
        K.tag(492, 37, '문 하나 지나면 또 다른 방', 'white', 46)
        for a, b, s, c in ((9.2, 9.72, '눈 덮인 방!', 'cyan'), (9.9, 10.95, '벽난로 방!', 'yellow'), (11.45, 12.2, '무너진 방!', 'white')):
            if a <= q < b: K.text(492, 868, s, c, int(48 + 18 * pop(q, a)), 14)
    elif shot == 'G2':
        # crop 330,0,1400,1080 leaves navy bands of 74 px
        K.tag(492, 37, '들어갈 때마다 바뀌는 방', 'white', 46); K.text(492, 868, '죽고 오면 딴 방!', 'yellow', int(50 + 16 * pop(t, 0.1)), 14)
    else:
        # crop 0,0,1920,1080 leaves navy bands of 177 px
        K.tag(492, 88, '지역의 자리는 그대로', 'white', 52); up = pop(t, 0.12); x, y = 300, 762
        for a, b in (((x, y - 34), (x, y - 100)), ((x + 60, y), (x + 210, y)), ((x, y + 34), (x, y + 76))): K.line(a, b, 'ink', 17, None); K.line(a, b, 'white', 7, None)
        K.tag(x, y, '성', 'white', 46); K.tag(x + 320, y, '긴 다리', 'white', 40); K.tag(x, y + 100, '마른 호수', 'white', 40); K.tag(x, y - 118, '서재', 'mint', int(46 + 18 * up)); K.text(x + 330, y - 118, '늘 위쪽!', 'mint', int(56 + 24 * up), 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=60): K.text(262, 848, l, 'white', 58, 5); K.text(672, 848, r, c, s, 6)
    if shot == 'D1':
        st, op, land, ch = v('st'), v('op'), v('land'), v('ch'); K.tag(492, 46, '전부 마음대로!', 'white', 52)
        if t < st: K.text(492, 160, '빙글빙글', 'yellow', 78, 16)
        elif t < op + 0.04: K.text(700, 146, '문이 천장에?', 'red', int(54 + 18 * pop(t, st)), 15)
        elif land < t < land + 0.44: K.text(800, 420, '쿵!', 'yellow', int(80 + 40 * pop(t, land)), 18)
        elif t >= land + 0.44: K.text(706, 146, '문이 천장에!', 'red', 72, 15)
        if t > ch: K.text(240, 146, '보물은 벽에!', 'yellow', int(44 + 18 * pop(t, ch)), 14)
        low('정해 둔 것', '하나도 없음', 'red')
    elif shot == 'D2':
        h = [v('h%d' % i) for i in range(4)]; K.tag(492, 46, '방 하나를 손으로', 'white', 52); d = v('done')
        for i, (x, y) in enumerate(((300, 300), (680, 250), (690, 420), (492, 210))):
            if h[i] < t < min(h[i] + 0.36, d): K.text(x, y, '뚝' if i % 2 == 0 else '딱', 'yellow', int(74 + 40 * pop(t, h[i])), 17)
        if t > d: K.text(492, 182, '완성!', 'mint', int(76 + 38 * pop(t, d)), 18)
        low('방 안쪽', '사람이 직접!', 'mint')
    elif shot == 'D3':
        no, up, fit = v('no'), v('up'), v('fit'); bad = no + 0.06 < t < up + 0.05; ok = t > fit; K.tag(330, 46, '문 높이 맞추기', 'white', 50)
        if bad or ok: a, b = p('k0'), p('k1'); c, d = p('n0'), p('n1'); height(K, a, b, 'mint'); height(K, c, d, 'red' if bad else 'mint')
        if bad: K.text(676, 168, '문이 안 맞네!', 'red', int(56 + 22 * pop(t, no + 0.06)), 16)
        if ok: K.text(300, 184, '딱 맞다!', 'mint', int(66 + 34 * pop(t, fit)), 17)
        low('다음 방', '합격!' if ok else '다른 방 찾기' if t > up else '불합격' if bad else '?', 'mint' if ok else 'yellow' if t > up or not bad else 'red')
    elif shot == 'D4':
        n = int(v('v')); c1, c2 = v('c1'), v('c2'); a = [0, c1, c2][n]; K.tag(492, 46, ['첫 번째 판', '두 번째 판', '세 번째 판'][n], ['white', 'cyan', 'yellow'][n], 54)
        K.text([640, 560, 330][n], [230, 172, 172][n], ['통통 슬라임!', '파닥파닥 박쥐!', '드르렁…'][n], 'yellow', int(54 + 24 * pop(t, a + 0.04)), 15)
        K.text(250, 848, '방은 그대로', 'white', 56, 5); K.text(690, 848, '적·보물만 교체', 'mint', 56, 6)
    else:
        hit, lift, go, end = v('hit'), v('lift'), v('go'), v('end'); K.tag(492, 46, '출발부터 도착까지', 'white', 52)
        if hit < t < go: K.text(226, 196, '막혔다!', 'red', int(62 + 30 * pop(t, hit)), 17)
        if t > end: K.text(430, 200, '끝까지 통과!', 'mint', int(66 + 26 * pop(t, end)), 17)
        low('길이 이어졌나', '이어졌다!' if t > end else '막힘!' if hit < t < go else '걷는 중…', 'mint' if t > end else 'red' if hit < t < go else 'yellow', 62)
