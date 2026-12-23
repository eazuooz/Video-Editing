"""Labels for 193: the sheet, the lid, the hole in the wave, and the two distances from the eye."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900)
    if shot == 'D1': K.tag(492, 48, '배 안까지 들어왔다!' if v('wet') else '바다 = 출렁이는 천', 'red' if v('wet') else 'yellow', 52)
    if shot == 'D2':
        K.tag(492, 48, '뽀송뽀송!' if v('dry') else '투명 뚜껑 덮기', 'mint' if v('dry') else 'yellow', 52)
        if v('dry'): K.tag(492, 850, '뚜껑 자리엔 물을 안 그려요', 'mint', 46)
    if shot in ('D3', 'D5'):
        ok = shot == 'D5'; w = v('wave'); K.tag(492, 48, ('파도가 멀쩡해요!' if w else '이번엔 거리도 재기') if ok else ('파도에 구멍이 뻥!' if w else '큰 파도가 온다!'), ('mint' if w else 'yellow') if ok else ('red' if w else 'yellow'), 52)
        if w and not ok: x, y = at('hole'); K.ring(x, y, 215 + 8 * (int(t * 6) % 2), 'red', 9)
        if ok: K.tag(492, 850, '물이 앞이면 그리기', 'mint', 46)
    if shot == 'D4':
        K.tag(492, 48, '누가 먼저 만날까?', 'yellow', 52)
        if v('a'):
            x, y = at('w1'); K.tag(x + 10, y + 78, f"물 {v('dw1'):.1f}", 'mint', 44)
            K.box(30, 690, 482, 880, 'mint', 5, 'ink'); K.text(256, 745, '물이 먼저!', 'mint', 50); K.text(256, 825, '→ 그리기', 'white', 50)
        if v('b'):
            x, y = at('l2'); K.tag(x - 20, y - 62, f"뚜껑 {v('dl2'):.1f}", 'yellow', 44); x, y = at('w2'); K.tag(x + 110, y + 60, f"물 {v('dw2'):.1f}", 'red', 40)
            K.box(502, 690, 954, 880, 'yellow', 5, 'ink'); K.text(728, 745, '뚜껑이 먼저!', 'yellow', 50); K.text(728, 825, '→ 안 그리기', 'white', 50)
    if shot == 'D6':
        K.tag(492, 48, '물은 그대로, 안 그릴 뿐' if v('off') else '천은 지금도 배 안에!', 'mint' if v('off') else 'yellow', 52)
