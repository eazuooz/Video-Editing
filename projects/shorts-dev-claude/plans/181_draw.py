"""Labels for 181: visible width, angle and chosen drawing are read from the scene; the small map shows the camera's place from above.
On the footage a ring follows the standing figure. Its path was measured from the recording ten times a second; the ring and the words are editorial guides, not game data."""
import math
NAME = ['앞모습', '비스듬한 앞', '옆모습', '비스듬한 뒤', '뒷모습', '비스듬한 뒤', '옆모습', '비스듬한 앞']
SHORT = ['앞', '앞옆', '옆', '뒤옆', '뒤', '뒤옆', '옆', '앞옆']
T0 = 389.2  # source time of TRACK[0]; one entry every 0.1 s (centre of the figure, source pixels)
TRACK = [(1314,788),(1366,731),(1417,626),(1421,608),(1421,606),(1421,606),(1418,616),(1426,581),(1392,402),(1382,389),(1378,397),(1373,409),(1370,421),(1365,431),(1361,443),(1357,457),(1351,468),(1347,478),(1347,477),(1347,477),(1347,477),(1347,477),(1347,477),(1347,475),(1347,475),(1345,476),(1332,481),(1319,487),(1306,490),(1272,430),(1266,430),(1266,443),(1267,455),(1269,475),(1271,570),(1259,601),(1253,612),(1249,623),(1249,621),(1246,620),(1233,615),(1219,611),(1210,607),(1210,607),(1209,608),(1203,619),(1197,630),(1192,640),(1192,642),(1192,642),(1192,642),(1227,564),(1230,537),(1232,540),(1235,550),(1218,618),(1211,641),(1210,657),(1217,670),(1225,683),(1233,696),(1240,709),(1239,723),(1237,736),(1234,751),(1231,764),(1228,778),(1225,795),(1222,804),(1219,821),(1217,835),(1213,851),(1213,855),(1213,855),(1213,855),(1213,856),(1213,856),(1213,856),(1213,856),(1213,857),(1213,857),(1213,857),(1213,857),]
FLIP = (390.03, 392.62, 394.27)  # the drawing changes: back to front, front to back, back to front
IN = {'G1': 391.70, 'G2': 392.90}; CROP = {'G1': (930, 335, 620, 572), 'G2': (960, 455, 520, 480)}
def npc(ts):
    if ts <= T0: return TRACK[0]
    f = (ts - T0) * 10; i = min(int(f), len(TRACK) - 2); q = min(1.0, f - i); a, b = TRACK[i], TRACK[i + 1]; return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
def game(K, shot, t):
    if shot == 'P1':
        if t > 0.6: K.ring(488, 468, 112, 'gold', 6); K.tag(488, 316, '이 사람도 납작한 그림', 'yellow', 40)
        return
    if shot not in IN or t < 0.25: return
    ts = IN[shot] + t; cx, cy, cw, ch = CROP[shot]
    if ts > T0 + (len(TRACK) - 1) / 10: return
    x, y = npc(ts); x = (x - cx) / cw * 984; y = (y - cy) / ch * 908
    if not (70 < x < 914 and 60 < y < 860): return
    done = [q for q in FLIP if IN[shot] < q <= ts]; front = sum(ts >= q for q in FLIP) % 2 == 1; fresh = bool(done) and ts - done[-1] < 0.9
    if shot == 'G1': s, c = ('서 있는 사람', 'white') if not done else (('다시 ' if len(done) > 1 else '') + ('앞모습?!' if front else '뒷모습?!'), 'red')
    else: s, c = (('앞모습 그림' if front else '뒷모습 그림'), 'white') if not done else (('앞모습 그림으로 교체!' if front else '뒷모습 그림으로 교체!'), 'green')
    r = 118 * 620 / cw; K.ring(x, y, r + 8 if fresh else r, 'gold' if not done else c, 9 if fresh else 6); ty = y - r - 48 if y - r - 48 > 44 else y + r + 48; K.tag(min(max(x, 250), 734), ty, s, c, 44 if done else 38)
def view(K, x, y, r, th, card):
    """Plan view: the picture as a short line, the camera on a circle."""
    K.box(x - r - 40, y - r - 40, x + r + 40, y + r + 66, 'white', 0, 'ink'); K.ring(x, y, r, 'grey', 3)
    p = lambda a, q: (x - q * math.sin(math.radians(a)), y + q * math.cos(math.radians(a)))
    c = p(th, r); K.line((x, y), c, 'cyan', 4, (10, 8)); a, b = p(card + 90, r * .52), p(card - 90, r * .52); K.line(a, b, 'white', 9); K.arrow((x, y), (x, y + r * .62), 'orange', 6, 16); K.ring(c[0], c[1], 13, 'cyan', 12); K.text(x, y + r + 40, '위에서 본 모습', 'white', 26, 0)
def names(K, m, n, pick=-1):
    for i in range(n):
        up = i == 4 or i == pick; x, y = m(f't{i}') if up else m(f'c{i}'); K.tag(x, y - 26 if up else y + 26, SHORT[i], 'ink' if pick < 0 or i == pick else 'grey', 34 if i == pick else 28, 'gold' if i == pick else 'white')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        view(K, 838, 150, 92, v('th'), 0); w = v('w')
        if w > 96: bot('앞에서 보면 멀쩡한 사람')
        elif w > 12: bot(f"보이는 폭 {w:.0f}%", 'yellow', 50)
        else: bot(f"보이는 폭 {w:.0f}%… 종잇장이다!", 'red', 50)
    if shot == 'D2':
        view(K, 838, 150, 92, v('th'), v('th') * v('turn'))
        if v('th') > 140: bot('등 뒤로 왔는데 얼굴이 보인다?!', 'red', 48)
        elif v('turn') > 0.95: bot(f"보이는 폭 {v('w'):.0f}%, 이제 안 얇아진다", 'green', 46)
        else: bot('그림을 카메라 쪽으로 빙글!', 'yellow')
    if shot == 'D3':
        n = int(v('n')); names(K, m, n); bot(f"미리 그린 그림 {n}장", 'green' if n == 8 else 'yellow', 50)
    if shot == 'D4':
        names(K, m, 8, int(v('idx')))
        if v('deg') > 4: x, y = m('mid'); K.tag(x, y, f"{v('deg'):.0f}도", 'red', 40)
        if v('ins') > 0.5: K.box(644, 20, 966, 342, 'white', 7); K.tag(805, 314, '카메라에 보이는 모습', 'white', 28)
        bot(f"각도 차이 {v('deg'):.0f}도면, {NAME[int(v('idx'))]}!", 'yellow', 48)
    if shot == 'D5':
        for i in range(5):
            x, y = m(f'p{i}'); k = int(v(f'i{i}')); K.tag(x, y - 22, SHORT[k], 'ink', 40 if i == 0 else 30, 'gold' if i == 0 else 'white')
        bot('사람은 제자리, 그림만 바뀐다', 'green')
