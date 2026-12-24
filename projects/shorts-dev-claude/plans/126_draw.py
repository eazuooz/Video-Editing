"""Labels for 126: reads, finished puffs and walked distance come from the scene's own reader. 256 and 32 bytes are the sizes Wube published in Friday Facts #209. 14.3 ms and 1.7 ms were measured on the production PC with records/126-bench.ps1 (medians, one million puffs)."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot == 'D1':
        hx, hy = m('mH'); K.ring(hx, hy, 62, 'gold', 7)
        if v('g') > .95:
            cx, cy = m('mC'); K.tag(cx, max(44, cy - 26), '연기 하나 = 256바이트', 'yellow', 42)
            if v('split'):
                nx, ny = m('mN'); rx, ry = m('mR'); K.tag(nx + 90, ny + 44, '꼭 필요한 32바이트', 'mint', 36); K.tag(rx - 60, ny + 106, '연기엔 없어도 되는 224바이트', 'red', 36)
        else: K.tag(hx, hy - 92, '이 연기 한 점', 'gold', 36)
    if shot == 'D2':
        top('한 번에 64바이트씩 읽는다'); fx, fy = m('mF')
        if t < 1.6: K.tag(fx, fy + 30, '노란 틀 = 64바이트', 'gold', 32)
        K.tag(492, 846, f"읽은 횟수 {int(v('rd'))}번  ·  계산한 연기 {int(v('pf'))}점", 'red', 42)
    if shot == 'D3':
        if u < .5: top('필요 없는 칸은 버리고'); K.tag(492, 846, '256바이트 → 32바이트', 'mint', 46)
        else: top('빈틈없이 한 줄로'); K.tag(492, 846, '연기 40점이 나란히', 'mint', 46)
    if shot == 'D4':
        top('한 번 읽으면 두 점씩'); K.tag(492, 846, f"읽은 횟수 {int(v('rd'))}번  ·  계산한 연기 {int(v('pf'))}점", 'mint', 42)
    if shot == 'D5':
        lx, ly = m('mL'); qx, qy = m('mQ'); K.tag(lx, 44, '흩어진 큰 카드', 'red', 40); K.tag(qx, 44, '붙여 둔 작은 카드', 'mint', 40)
        K.tag(lx, 104, f"{int(v('pf'))}점 계산", 'white', 34); K.tag(qx, 104, f"{int(v('p2'))}점 계산", 'white', 34)
        K.d.rounded_rectangle((60, 508, 924, 900), 16, fill='#0d1626', outline='#3a4a66', width=3); K.text(492, 560, '연기 백만 점을 한 번 계산하는 시간', 'white', 40, 2)
        X, W, g = 300, 32.5, min(1, max(0, (u - .12) / .3)); a, b = 14.3 * g, min(1.7, 14.3 * g)
        K.text(182, 656, '흩어진 큰 것', 'red', 36, 2); K.d.rectangle((X, 620, X + a * W, 692), fill='#ff6b5c'); K.text(182, 764, '붙인 작은 것', 'mint', 36, 2); K.d.rectangle((X, 728, X + b * W, 800), fill='#3fe0c0')
        if g >= 1: K.text(X + 14.3 * W + 72, 656, '14.3ms', 'red', 38, 2); K.text(X + 1.7 * W + 72, 764, '1.7ms', 'mint', 38, 2)
        K.text(492, 856, '제작 컴퓨터에서 직접 잰 값 · 게임의 수치는 아님', 'grey', 28, 2)
    if shot == 'D6':
        lx, ly = m('mL'); qx, qy = m('mQ'); K.tag(lx, 44, '큰 기록 그대로', 'yellow', 38); K.tag(qx, 44, '작게 접은 로봇', 'yellow', 38)
        K.tag(lx, 852, f"맞은 횟수 {int(v('hits'))}번", 'red', 42); K.tag(qx, 852, '맞은 횟수 0번', 'white', 42)
        if u > .5: K.tag(qx, 790, '포탄이 그냥 지나간다', 'red', 32)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 852, '이 연기, 계산은 누가 하죠?', 'gold', 38)
    if shot == 'P1': K.tag(492, 60, '한 점 한 점이 계산 거리', 'red', 38)
    if shot == 'G2': K.tag(492, 852, '작게 접어서, 나란히', 'mint', 40)
