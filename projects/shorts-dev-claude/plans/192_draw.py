"""Labels for 192. 'dist', 'step', 'lock' come from the positions actually stepped in Ep192.cs (our own teaching model, not game data)."""
def stick(K, x, y, pressed):
    K.tag(x, y - 74, '입력', 'white', 26); K.ring(x, y, 44, 'white', 5); kx = x + (26 if pressed else 0); K.ring(kx, y, 15, 'yellow' if pressed else 'grey', 15)
    K.tag(x, y + 72, '오른쪽' if pressed else '손 뗌', 'yellow' if pressed else 'grey', 26)
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '적은 가운데, 배경만 옆으로 흐른다', 'cyan', 42)
    if shot == 'P1' and t >= 1.0: K.tag(492, 852, '고정 전: 가는 쪽으로 몸을 돌려 달린다', 'yellow', 40)
    if shot == 'G2' and t >= 1.0: K.tag(492, 852, '옆으로 가도 눈은 적에게', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    stick(K, 890, 150, v('go') > 0.5)
    lock = int(v('lock')); dist = v('dist')
    if lock >= 0:
        x, y = m('tgt'); K.ring(x, y, 28, 'white', 4); K.tag(x + 74, y - 4, '고정', 'cyan', 30)
    if shot == 'D1':
        x, y = m('ena'); K.tag(x, y - 10, '적', 'red', 32); K.tag(210, 64, '고정 안 함', 'yellow', 36); K.tag(210, 114, f'적과의 거리 {dist:.1f} m', 'white', 30)
        if v('ax') > 0.6 and u < 0.5: x, y = m('tip'); K.tag(x + 60, y - 50, '오른쪽 = 화면의 오른쪽', 'yellow', 30)
        if u < 0.55: bot('고정하지 않고 오른쪽을 누르면')
        else: bot('적을 지나쳐 멀어진다', 'red')
    if shot == 'D2':
        K.tag(210, 64, '적을 고정', 'yellow', 36)
        if v('grow') > 0.9: x, y = m('mid'); K.tag(x + 84, y + 26, '기준선', 'cyan', 30)
        if v('ax') > 0.6:
            x, y = m('tipF'); K.tag(x - 44, y - 30, '앞', 'cyan', 32); x, y = m('tip'); K.tag(x + 30, y + 40, '새 오른쪽', 'yellow', 32); x, y = m('tipS'); K.tag(x + 112, y - 4, '화면의 오른쪽', 'grey', 28)
        if u < 0.5: bot('적을 고정하면 기준이 바뀐다')
        else: bot('나와 적을 잇는 선이 새 기준', 'cyan')
    if shot == 'D3':
        n = int(v('step')); K.tag(210, 64, '한 걸음씩', 'yellow', 36); K.tag(210, 114, f'걸음 {n}/4', 'white', 32)
        bot('선의 직각으로 한 걸음, 그리고 다시 잰다')
    if shot == 'D4':
        K.tag(230, 64, '오른쪽만 누르고 있다', 'yellow', 34); K.tag(230, 114, f'적과의 거리 {dist:.1f} m', 'white', 30)
        if u < 0.5: bot('이걸 매 순간 되풀이하면')
        else: bot('직선이 원이 된다', 'green')
    if shot == 'D5':
        x, y = m('ena'); K.tag(x, y - 14, 'A', 'red', 36); x, y = m('enb'); K.tag(x, y - 14, 'B', 'pink', 36); K.tag(230, 64, '오른쪽만 누르고 있다', 'yellow', 34)
        if v('sw') > 0.5: x, y = m('swp'); K.ring(x, y, 12, 'white', 5); K.tag(x, y + 44, '여기서 대상을 바꿈', 'white', 26)
        if v('sw') < 0.5: bot('대상 A를 고정한 동안은 A 주위')
        else: bot('대상을 B로 바꾸면 원의 중심도 B', 'green')
