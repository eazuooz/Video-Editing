"""Labels for 167: the clock, late or on time, pushes and chest counts are read from the model in the scene.
On the footage a ring follows the walking villager: the camera scroll was measured from the recording ten times a second and her walk is a straight line fitted to three positions read off the frames.
The chest on the fenced road is our own drawing of the question, not something in the recording. Rings, words and the drawn chest are editorial guides, not game data."""
T0G, CG = 1533.0, [(0, 0), (32, 1), (63, 1), (95, 1), (121, 0), (143, -8), (165, -23), (187, -42), (213, -64), (245, -76), (277, -81), (309, -82), (341, -83), (372, -83), (404, -83), (436, -83), (467, -83), (499, -83), (531, -83), (562, -83), (594, -83), (626, -83), (657, -83), (689, -83), (721, -83), (752, -83), (784, -83), (816, -83), (847, -83), (879, -83), (911, -83), (942, -83), (974, -83), (1006, -83), (1038, -83), (1069, -83), (1094, -81), (1116, -70), (1138, -53), (1159, -27), (1169, 4), (1172, 35), (1173, 67), (1181, 88), (1196, 110), (1215, 132), (1235, 154), (1256, 176), (1278, 198), (1301, 221), (1312, 233)]
T0P, CP = 1158.0, [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (-2, 0), (-22, 0), (-49, 0), (-79, 0), (-110, 0), (-142, 0), (-174, 0), (-206, 0), (-238, 0), (-268, 0), (-298, 0), (-312, 0), (-318, 0), (-320, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0), (-321, 0)]
WX, TM, YM, WV = -408.6, 1536.03, 399.3, -115.6   # the villager in world pixels: fixed x; y = YM + WV * (time - TM)
IN = {'G1': 1533.75, 'G2': 1533.60, 'P1': 1158.70}; CROP = {'G1': (0, 0, 1170), 'G2': (0, 130, 1010), 'P1': (750, 0, 1170)}
def scroll(tab, t0, ts):
    k = max(0.0, min(len(tab) - 1.001, (ts - t0) * 10)); i = int(k); q = k - i; return tab[i][0] + (tab[i + 1][0] - tab[i][0]) * q, tab[i][1] + (tab[i + 1][1] - tab[i][1]) * q
def chest(K, x, y, s=1.0):
    w, h = 62 * s, 46 * s; K.box(x - w, y - h, x + w, y + h, 'yellow', 7 if s > 0.7 else 5, 'ink'); K.line((x - w, y - h * .25), (x + w, y - h * .25), 'yellow', 6); K.box(x - 10 * s, y - h * .25 - 8 * s, x + 10 * s, y - h * .25 + 14 * s, 'yellow', 0, 'yellow')
def game(K, shot, t):
    ts = IN[shot] + t; cx, cy, cw = CROP[shot]; k = 984 / cw
    if shot in ('G1', 'G2'):
        ox, oy = scroll(CG, T0G, ts); x = (WX + ox - cx) * k; y = (YM + WV * (ts - TM) + oy - cy) * k
        if ts > 1537.93 or x < 46 or t < 0.2: return
        r = 78 * k; c = 'yellow' if shot == 'G1' else 'green'; K.ring(x, y, r, c, 8)
        if y - r - 150 > 40: K.arrow((x, y - r - 12), (x, y - r - 132), c, 8, 22)
        K.tag(min(max(x + 150, 190), 800), y + r + 6, '걸어가는 주민' if shot == 'G1' else '오늘도 제 갈 길로', c, 40)
    if shot == 'P1':
        ox, oy = scroll(CP, T0P, ts); x = (2150 + ox - cx) * k; y = (678 + oy - cy) * k
        if x <= 950:
            for i in (-1, 0, 1): chest(K, x, y + i * 52, 0.5)
            K.tag(min(x, 740), y - 136, '상자로 길을 막으면?', 'red', 44)
        elif t > 0.3: a = 600; K.arrow((a, 548), (a, 436), 'yellow', 7, 18); K.arrow((a, 548), (a, 664), 'yellow', 7, 18); K.tag(a, 384, '울타리 사이 좁은 길', 'yellow', 40)
def cross(K, x, y, r=26):
    K.line((x - r, y - r), (x + r, y + r), 'red', 9); K.line((x - r, y + r), (x + r, y - r), 'red', 9)
def clock(K, m, x=820, y=64, late=False):
    m = int(m); K.tag(x, y, f"지금 {9 + m // 60}:{m % 60:02d}", 'red' if late else 'white', 46)
def card(K):
    K.box(22, 22, 430, 196, 'white', 0, 'ink'); K.text(226, 54, '주민의 시간표', 'gold', 34, 0)
    for i, (a, b) in enumerate((('9:30', '시각'), ('가게', '장소'), ('8번 칸', '칸'))): x = 92 + i * 134; K.text(x, 112, a, 'white', 40, 0); K.text(x, 162, b, 'mint', 26, 0)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        card(K); clock(K, v('min'))
        if v('r') > 7.5: x, y = m('g'); K.tag(x - 10, y + 62, '8번 칸', 'yellow', 34)
        if v('arr') > 0.5: x, y = m('shop'); K.tag(x - 40, y - 34, '제시간에 도착!', 'green', 42); bot('9시 30분 전에 가게 앞 도착', 'green')
        elif v('go') > 0.5: bot('길을 따라 한 칸씩 걷는다')
        else: bot('집에서 가게 앞까지, 갈 길을 찾는다', 'cyan', 44) if v('r') > 0.3 else bot('시간표: 몇 시에, 어디로, 어느 칸으로')
    if shot == 'D2':
        late = v('late') > 0.5; clock(K, v('min'), late=late); x, y = m('c')
        if v('drop') < 0.05 and v('stuck') < 0.5: K.tag(x, y - 30, '플레이어가 놓은 상자', 'yellow', 36)
        if v('stuck') > 0.5:
            for k in ('w1', 'w2'): a, b = m(k); K.line(m('s'), (a, b), 'red', 6, (14, 10)); cross(K, a, b)
            a, b = m('v'); K.tag(a - 30, b - 34, '지각!' if late else '막혔다!', 'red', 54 if late else 46)
            bot('옆은 물, 돌아갈 칸이 없다 → 지각' if late else '다리는 한 칸 폭, 옆은 물', 'red', 46)
        else: bot('다리 한가운데에 상자를 놓았다', 'yellow')
    if shot in ('D3', 'D4'):
        clock(K, v('min')); old = shot == 'D3'; K.tag(190, 64, '예전 규칙: 부순다' if old else '지금 규칙: 민다', 'red' if old else 'green', 40)
        a, b = m('far'); left = 0 if old and v('gone') > 0.5 else 1; K.tag(a + 10, b - 30, f"내 상자 {left}개", 'red' if left == 0 else 'white', 38)
        if old:
            if v('arr') > 0.5: bot('주민은 제시간, 그런데 내 상자는?!', 'red')
            elif v('gone') > 0.5:
                if v('q') < 1.3: x, y = m('c'); K.tag(x, y - 40, '와장창!', 'red', 50)
                bot('길을 막은 상자를 부수고 지나간다', 'red', 44)
            else: bot('같은 다리, 같은 상자')
        else:
            n = int(v('push'))
            if v('arr') > 0.5: bot('주민도 제시간, 상자도 그대로!', 'green')
            elif v('aside') > 0.5: x, y = m('c'); K.tag(x, y - 30, '길 밖으로!', 'green', 42); bot('상자는 빈 칸으로 비켜났다', 'green')
            elif n > 0: x, y = m('c'); K.tag(x, y - 30, '쓱!', 'green', 46); bot('앞이 막히면 다음 빈 칸으로 민다', 'green', 44)
            else: bot('같은 다리, 같은 상자')
    if shot == 'D5':
        K.line((0, 454), (984, 454), 'white', 6); K.tag(170, 44, '부수는 규칙', 'red', 40); K.tag(150, 498, '미는 규칙', 'green', 40)
        if v('arr') > 0.5: K.tag(820, 44, '도착 9:21', 'white', 38); K.tag(820, 498, '도착 9:21', 'white', 38)
        else: K.tag(820, 44, f"지금 9:{int(v('min')):02d}", 'white', 38); K.tag(820, 498, f"지금 9:{int(v('min')):02d}", 'white', 38)
        if v('gone') > 0.5: x, y = m('ca'); K.tag(x, y - 96, '남은 상자 0개', 'red', 38)
        if v('aside') > 0.5: x, y = m('cb'); K.tag(x + 40, y - 30 - 60 * v('open'), '남은 상자 1개', 'green', 38)
        bot('도착은 같고, 상자만 다르다', 'green' if v('arr') > 0.5 else 'white') if v('arr') > 0.5 else None
