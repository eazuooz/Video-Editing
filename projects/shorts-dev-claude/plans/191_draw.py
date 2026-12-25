"""Labels for 191. 'on', 'live', 'open' come from the rules actually run in Ep191.cs (our own teaching model, not game data)."""
def mark(K, x, y, ok, s=24):
    if ok: K.line((x - s, y), (x - s * 0.3, y + s * 0.75), 'green', 9); K.line((x - s * 0.3, y + s * 0.75), (x + s, y - s * 0.7), 'green', 9)
    else: K.line((x - s, y - s), (x + s, y + s), 'red', 9); K.line((x - s, y + s), (x + s, y - s), 'red', 9)
def gate(K, marks, key, ok, text):
    x, y = marks[key][:2]; mark(K, x, y - 16, ok); K.tag(x - 10, y + 40, text, 'green' if ok else 'red', 30)
def game(K, shot, t):
    if shot == 'G1' and t >= 1.5: K.tag(492, 852, '전기 화살을 맞자 장치가 켜졌다', 'cyan', 42)
    if shot == 'P1' and t >= 1.0: K.tag(492, 852, '전기가 흐르는 상자를 직접 옮긴다', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 852, '정해 둔 답 대신, 답이 생기는 규칙', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        K.tag(250, 64, '정답 목록', 'yellow', 36); K.tag(250, 114, '① 전기 상자를 받침에 놓는다', 'white', 30)
        if v('part') < 0.5:
            if v('open0') > 0.3: gate(K, marks, 'gate0', True, '문이 열린다')
            bot('답을 하나씩 정해 두는 방식')
        else:
            if v('hit0') > 0.5: x, y = m('cap0'); K.tag(x - 170, y - 110, '화살: 목록에 없음', 'red', 34); gate(K, marks, 'gate0', False, '안 열린다'); bot('목록에 없는 방법은 통하지 않는다', 'red')
            else: bot('이번엔 전기 화살을 쏘면?')
    if shot == 'D2':
        K.tag(250, 64, '규칙', 'yellow', 36); K.tag(250, 114, '전기가 닿으면 켜진다', 'white', 34)
        if 'sp0' in marks and 150 < m('sp0')[1] < 900: x, y = m('sp0'); K.tag(x - 96, y, '전기', 'yellow', 34)
        if v('on0') > 0.5: x, y = m('cap0'); K.tag(x - 140, y + 20, '켜짐', 'cyan', 36)
        if v('open0') > 0.3: gate(K, marks, 'gate0', True, '문이 열린다')
        bot('답 대신 규칙을 정한다')
    if shot == 'D3':
        K.line((0, 454), (984, 454), 'white', 4)
        for k, name, y0 in (('1', '전기 상자를 놓는다', 0), ('0', '전기 화살을 쏜다', 454)):
            K.tag(190, y0 + 44, name, 'white', 32)
            if v('open' + k) > 0.3: gate(K, marks, 'gate' + k, True, '열린다')
        bot('전기이기만 하면 켜진다', 'cyan')
    if shot == 'D4':
        K.tag(250, 64, '규칙 추가', 'yellow', 36); K.tag(250, 114, '금속은 전기를 통한다', 'white', 34)
        x, y = m('gap0'); n = int(v('live0'))
        if v('put0') > 0: K.tag(x, y + 70, f'전기가 흐르는 칼 {n}/3', 'cyan', 32)
        if v('open0') > 0.3: gate(K, marks, 'gate0', True, '문이 열린다')
        bot('칼을 늘어놓아 전기를 잇는다')
    if shot == 'D5':
        K.tag(230, 64, '적어 둔 규칙 2줄', 'yellow', 34); K.tag(730, 64, f'통하는 풀이 {int(v("sols"))}가지', 'green', 36)
        x, y = m('gap0'); k = int(v('setk'))
        if v('put0') > 0 and 0 <= k <= 2: K.tag(x, y + 70, ('쇠 삽 세 자루', '쇠사슬 한 줄', '칼, 도끼, 삽')[k], 'cyan', 32)
        if v('open0') > 0.3: gate(K, marks, 'gate0', True, '열린다')
        bot('도구가 늘어도 규칙은 그대로')
