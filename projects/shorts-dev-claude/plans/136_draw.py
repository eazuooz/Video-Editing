"""Labels for 136: arrival times, levels and the tone bars are read from the wave model in the scene."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    def pulse(key, p, c):
        if p > 0: x, y = m(key); K.ring(x, y, 34 + 46 * p if p < 1 else 30, c, max(3, round(12 * (1 - p)) + 3))
    if shot == 'D1':
        if v('intro'): x, y = m('nose'); K.tag(x, y - 74, '코(앞)', 'white', 34); K.line((x, y - 48), (x, y - 14), 'white', 5); x, y = m('top'); K.tag(x + 250, y + 10, '위에서 본 머리', 'white', 36)
        if v('said'): x, y = m('who'); K.tag(x, y - 6, '저기요!', 'ink', 38, 'white')
        pulse('el', v('hl'), 'yellow'); pulse('er', v('hr'), 'orange')
        if v('hl') > 0: x, y = m('el'); K.tag(x - 128, y + 128, '왼쪽 귀: 먼저, 크게', 'yellow', 36)
        if v('hr') > 0: x, y = m('er'); K.tag(x + 134, y + 128, '오른쪽 귀: 나중, 작게', 'orange', 36)
        if v('end'): bot('먼저 + 크게 = 왼쪽!', 'mint')
        elif v('hr') > 0: bot(f"오른쪽 귀는 {v('gap') / 1000:.4f}초 늦게", 'orange')
        elif v('hl') > 0: bot('왼쪽 귀에 먼저!', 'yellow')
        else: bot('소리가 물결처럼 퍼진다')
    if shot == 'D2':
        sec = v('second') > 0.5
        if v('said'): x, y = m('wb' if sec else 'wf'); K.tag(x + 165, y + (-14 if sec else 50), '저기요!', 'ink', 38, 'white')
        c = 'red' if sec else 'yellow'; pulse('el', v('hit'), c); pulse('er', v('hit'), c)
        if v('hit') > 0:
            for k, dx in (('el', -40), ('er', 40)): x, y = m(k); K.tag(x + dx, y + 112, '동시에!', c, 38)
        bot('앞일까, 뒤일까? 구분이 안 된다' if v('end') else ('뒤에서 불러도: 두 귀에 동시에' if sec else '앞에서 부르면: 두 귀에 동시에') if v('hit') > 0 else ('이번엔 뒤에서' if sec else '먼저 앞에서'), 'red' if v('end') else c if v('hit') > 0 else 'white')
    if shot == 'D3':
        def chart(y, title, key, prog, c):
            K.box(592, y, 966, y + 300, 'grey', 3, 'ink'); K.text(779, y + 34, title, c, 34, 0); base = y + 252
            for i in range(8):
                q = max(0, min(1, prog * 1.6 - i * 0.075)); h = max(4, (v(f'{key}{i}') + 14) / 19 * 172 * q); x = 616 + i * 42; K.box(x, base - h, x + 30, base, c, 1, c)
            K.text(650, y + 276, '낮은 소리', 'white', 26, 0); K.text(908, y + 276, '높은 소리', 'white', 26, 0)
        chart(56, '앞에서 온 소리', 'f', v('pf'), 'yellow'); chart(384, '뒤에서 온 소리', 'b', v('pb'), 'cyan')
        if v('end'): K.box(780, 470, 958, 640, 'red', 6); bot('뒷소리는 높은 소리가 작아졌다', 'red')
        else: bot('뒤에서: 귓바퀴에 가려진다' if v('second') else '앞에서: 귓구멍으로 바로', 'cyan' if v('second') else 'yellow')
        x, y = m('flap'); K.tag(x - 110, y + 96, '귓바퀴', 'white', 38); K.arrow((x - 90, y + 68), (x - 12, y + 6), 'red', 8, 24)
    if shot == 'D4':
        x, y = m('mic'); K.tag(x, y - 66, '귀가 달린 마이크', 'yellow', 42); x, y = m('rec'); K.tag(x + 10, y - 20, '양쪽 귀를 따로 녹음', 'mint', 32)
        bot(['한쪽 귀 옆에서 속삭이고', '등 뒤에서 속삭이고', '반대쪽에서도 속삭이고'][int(v('stop'))])
    if shot == 'D5':
        if v('gh') > 0.5: x, y = m('ghost'); K.tag(x - 10, y, '저기요…', 'ink', 38, 'white')
        if v('jump') and not v('gone'): x, y = m('head'); K.tag(x + 60, y - 14, '뒤에 누구야?!', 'red', 42)
        if v('gone'): x, y = m('head'); K.tag(x, y - 14, '아무도 없네?', 'yellow', 42)
        bot('녹음된 소리가 만든 가짜 방향' if v('gone') else '뇌: 뒤에 누가 있다!' if v('gh') > 0.5 else '왼쪽 녹음은 왼쪽 귀, 오른쪽은 오른쪽 귀', 'mint' if v('gone') else 'red' if v('gh') > 0.5 else 'white', 46 if v('gone') or v('gh') > 0.5 else 40)
