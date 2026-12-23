"""Labels for 139: looks like a hit from the front, the real gap from the side, the bossy arrow, the camera rule and the early jump."""
import math
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        h = v('hit'); top('딱 맞은 것 같죠?' if h else '당근 칼로 얍!', 'mint' if h else 'yellow')
        if h: x, y = at('c'); K.ring(x + 20, y, 96, 'yellow', 9)
    if shot == 'D2':
        s = v('side'); top('이만큼이나 떨어져 있었다!' if s else '카메라를 옆으로 빙~', 'red' if s else 'yellow')
        if s:
            (x0, y0), (x1, y1) = at('c'), at('j'); y = (y0 + y1) / 2; n = 9
            for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 0.6) / n; K.line((a, y), (b, y), 'red', 11)
            K.line((x0, y - 34), (x0, y + 34), 'red', 9); K.line((x1, y - 34), (x1, y + 34), 'red', 9); K.tag((x0 + x1) / 2, y - 74, '텅~', 'red', 62)
            x, y = at('bun'); K.tag(x, y, '토끼', 'white', 48); x, y = at('jel'); K.tag(x, y, '젤리', 'white', 48)
    if shot == 'D3':
        m = v('miss'); top('안 닿았으니 무효!' if m else '진짜 닿아야만 인정!', 'red' if m else 'yellow')
        if v('lick'): x, y = at('jel'); K.tag(x + 20, y - 10, '메롱~', 'white', 60)
        elif m: x, y = at('c'); K.tag(x + 60, y - 150, '휙~', 'white', 66)
    if shot == 'D4':
        b = v('boss'); top('어? 화살표가 주인공?!' if b else '화살표로 앞을 알려 주자!', 'red' if b else 'yellow')
        x, y = at('arr'); K.tag(min(max(x, 170), 814), min(y + 70, 850), '나만 따라와!' if b else '앞은 여기', 'yellow', 52)
    if shot == 'D5':
        x, y = at('cam'); K.tag(max(x, 130), y, '카메라', 'white', 48)
        top('맞은 걸로 쳐 주자! 퍽!' if v('done') else '칼이 저 뒤까지 닿은 셈!' if v('ext') else '여기서 보면 겹쳐 보이네?' if v('see') else '카메라 눈으로 판정하자!', 'mint' if v('see') or v('ext') or v('done') else 'yellow')
        if v('ext'): x, y = at('mid'); K.tag(x, y - 110, '쭉~', 'yellow', 72)
        if v('pow'): x, y = at('j'); K.tag(x - 20, y - 120, '퍽!', 'red', 96)
    if shot == 'D6':
        n = int(v('n')); top('두 방 연속 성공!' if n > 1 else '화면에서 닿았으면 인정!', 'mint' if n else 'yellow')
        if v('pow'): x, y = at('j'); K.tag(x + 120, y - 190, '퍽!', 'red', 104)
    if shot == 'D7':
        f, ok, go = v('frz'), v('ok'), v('go'); top('점프 성공!' if go else '이 정도면 착지로 인정!' if ok else '앗, 아직 공중인데!' if f else '점프, 또 점프!', 'mint' if ok or go else 'red' if f else 'yellow')
        x, y = at('btn'); K.text(x, y, '꾹!' if f else '점프', 'white', 54, 6)
        if f:
            (x, y0), (_, y1) = at('foot'), at('floor'); K.line((x - 150, y0), (x - 150, y1), 'red', 9); K.line((x - 172, y0), (x - 128, y0), 'red', 9); K.line((x - 172, y1), (x - 128, y1), 'red', 9); K.tag(x - 250, (y0 + y1) / 2, '요만큼', 'red', 46)
            if ok: K.tag(x + 210, y0 + 4, '바닥 취급!', 'mint', 50)
FOE = [(0.52, 448, 220), (0.77, 410, 288), (1.02, 345, 270), (1.27, 361, 305), (1.52, 412, 317), (1.8, 400, 330)]   # winged enemy, crop pixels, seconds after 206.4 s
def game(K, shot, t):
    if shot == 'P1' and 0.75 < t < 1.75:
        for (a, x0, y0), (b, x1, y1) in zip(FOE, FOE[1:]):
            if a <= t <= b: q = (t - a) / (b - a); x, y = (x0 + (x1 - x0) * q) * 0.984, (y0 + (y1 - y0) * q) * 0.984; K.ring(x + 20, y, 104, 'yellow', 9); K.tag(x + 40, y + 160, '진짜 닿았을까?', 'yellow', 54)
