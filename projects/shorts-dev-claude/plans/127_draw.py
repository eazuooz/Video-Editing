"""Labels for 127: positions, in-between positions, distance checks, squares and row order come from the scene's own 120 soldiers. The 20-40 ms figure is what a 0 A.D. programmer wrote on the project's forum; 36 ms per turn, 5 ms of drawing and the even split into twelve files are assumed values of this scene, not measurements."""
def chart(K, sl, one):
    x0, y0, w, sc = 96, 872, 22, 4.3
    K.d.rounded_rectangle((60, 640, 924, 900), 16, fill='#0d1626', outline='#3a4a66', width=3)
    lim = y0 - 16.7 * sc
    for i in range(min(sl, 35) + 1):
        turn = i % 12 == 3 if one else True; hold = one and i % 12 in (4, 5)
        if hold: continue
        ms = 5 + (36 if turn else 0) if one else 8
        ww = w * 3 - 6 if one and turn else w - 6; x = x0 + i * w
        K.d.rectangle((x, y0 - ms * sc, x + ww, y0), fill='#ff6b5c' if ms > 16.7 else '#3fe0c0')
    K.line((84, lim), (900, lim), 'gold', 3, (14, 8)); K.text(276, 666, '한 장마다 걸린 시간 (가정한 값)', 'white', 26, 2); K.text(728, 666, '- - 화면 한 장 16.7ms', 'gold', 26, 2)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot == 'D1':
        top('계산한 자리만 그린 화면'); K.tag(492, 836, f"옮긴 횟수 {int(v('cnt'))}번  ·  {t:.1f}초", 'red', 42)
    if shot == 'D2':
        if v('part') < 1:
            ax, ay = m('mA'); bx, by = m('mB'); mx, my = m('mM')
            top('두 자리 사이를 이어 그린다'); K.tag(ax - 40, ay + 44, '방금 자리', 'red', 34); K.tag(bx + 40, by + 44, '다음 자리', 'mint', 34)
            K.tag(mx, my - 34, '화면에 그리는 자리', 'white', 34); K.bar(292, 790, 400, 30, v('fr'), 'mint'); K.tag(492, 852, '4배 느리게 본 모습', 'white', 28)
        else: top('같은 계산, 이어 그린 화면'); K.tag(492, 836, '계산 1초에 5번  ·  그림 60번', 'mint', 42)
    if shot == 'D3':
        top('가까이에 누가 있지?'); mx, my = m('mM')
        if v('cnt') < 1: K.tag(mx, my - 40, '이 병사가 살핀다면', 'gold', 34)
        if v('part') < 1: K.tag(492, 826, f"한 명이 거리를 재는 횟수  {int(v('cnt'))}번", 'white' if v('cnt') < 1 else 'red', 42)
        else: K.tag(492, 826, f"120명이 다 재면  {int(v('tot')):,}번", 'red', 46)
    if shot == 'D4':
        top('바둑판으로 나눠 옆 칸만')
        if u < .5:
            if v('on') > 0: K.tag(492, 790, f"한 명이 재는 횟수  119 → {int(v('cnt'))}번", 'mint', 40); K.tag(492, 852, f"120명 모두  14,280 → {int(v('tot')):,}번", 'mint', 36)
        else:
            K.d.rounded_rectangle((60, 640, 924, 900), 16, fill='#0d1626', outline='#3a4a66', width=3); X, W = 330, 13.4
            K.text(196, 696, '화면 한 장', 'gold', 32); K.d.rectangle((X, 674, X + 16.7 * W, 718), fill='#ffd23a'); K.text(X + 16.7 * W + 74, 696, '16.7ms', 'gold', 32)
            K.text(196, 776, '계산 한 번', 'red', 32); K.d.rectangle((X, 754, X + 20 * W, 798), fill='#ff6b5c')
            for i in range(20): K.d.rectangle((X + (20 + i) * W, 754, X + (20 + i) * W + 7, 798), fill='#ff6b5c')
            K.text(492, 850, '보통 20~40ms · 개발팀 프로그래머의 글 (2023)', 'white', 30)
    if shot in ('D5', 'D6'):
        one = shot == 'D5'; chart(K, int(v('sl')), one)
        if one:
            top('120명을 한 장에 몰아서')
            if v('frz') > 0: K.box(6, 6, 978, 630, 'red', 10); K.tag(492, 122, '덜컥! 화면이 멈춤', 'red', 48)
        else:
            top('한 장에 10명씩, 열두 조로')
            K.tag(492, 112, f"지금 계산하는 조  {int(v('sl')) % 12 + 1} / 12", 'yellow', 38)
            if u > .55: K.tag(492, 176, '대신 마지막 조는 0.18초 늦게 안다', 'red', 32)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 836, '걸음은 부드러운데…', 'gold', 38)
    if shot == 'G3': K.tag(492, 836, '세상 계산은 1초에 5번', 'red', 38)
    if shot == 'P1': K.tag(492, 836, '사이에는 뭘 보여 줄까?', 'gold', 38)
    if shot == 'G2': K.tag(492, 836, '사이는 화면이 이어 그린다', 'mint', 36)
