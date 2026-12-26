"""Labels for 197. 'ms' is the length of the pause in Ep197.cs (30 frames = half a second in D3, none in D4); the two durations come from the developer commentary, the rest is our own model."""
def game(K, shot, t):
    if shot == 'G1' and t >= 1.4: K.tag(492, 852, '벽은 그대로인데, 상자가 지나간다', 'cyan', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 852, '벽에도, 바닥에도 열린다', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 852, '지나간 상자가 버튼을 누른다', 'green', 42)
def bars(K, red, green):
    """How long opening one portal takes, both drawn to the same scale (300 px = half a second)."""
    K.tag(190, 96, '포탈 하나를 여는 데', 'white', 26)
    if red > 0: K.box(60, 126, 60 + max(3, int(600 * red)), 150, 'red', 0, 'red'); K.tag(60 + int(600 * red) + 62, 138, f'{red:.2f}초', 'red', 28)
    if green > 0: K.box(60, 170, 60 + max(3, int(600 * green)), 194, 'green', 0, 'green'); K.tag(60 + int(600 * green) + 70, 182, f'{green:.2f}초', 'green', 28)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    w = v('w'); door = v('door') > 0.5; mode = int(v('mode'))
    x, y = m('wallTop'); K.tag(x - 30, y - 30, '벽의 충돌(초록)', 'green', 26)
    x, y = m('farTop'); K.tag(x + 40, y - 30, '반대편 방', 'white', 26)
    if shot == 'D1':
        x, y = m('doorC'); K.tag(x - 120, y - 150, '포탈 그림', 'white', 26)
        if v('bump') > 0.5:
            x, y = m('hit'); K.ring(x - 6, y - 34, 50, 'red', 6); K.tag(x - 150, y - 40, '막힌다', 'red', 36)
            bot('충돌은 그대로: 벽에 막힌다', 'red')
        else: bot('포탈 그림만 붙이면')
    if shot == 'D2':
        if mode == 0: bot('상자가 지나가려면')
        elif v('copy') < 0.5:
            x, y = m('doorC'); K.tag(x - 150, y - 150, '포탈 자리만 비운다', 'green', 26); bot('① 포탈 자리만 충돌을 비운다', 'green')
        elif v('slide') < 0.999:
            bot('② 반대편 바닥을 벽 뒤에 이어 붙인다', 'cyan')
        else:
            x, y = m('copyEnd'); K.tag(x - 30, y + 40, '반대편 바닥의 복사본', 'cyan', 26)
            if v('through') > 0.5:
                x, y = m('crateFar'); K.tag(x + 10, y - 46, '보이는 곳', 'white', 26)
                x, y = m('crateBack'); K.tag(x + 30, y - 46, '부딪히는 계산', 'cyan', 26)
                bot('상자가 벽을 지나간다', 'green')
            else: bot('② 반대편 바닥을 벽 뒤에 이어 붙인다', 'cyan')
    if shot == 'D3':
        nth = int(v('nth')); fr = v('frozen') > 0.5
        bars(K, v('ms') if nth else 0, 0)
        if fr:
            x, y = m('crate'); K.tag(x - 20, y - 46, '멈춤', 'red', 36)
            bot('충돌을 새로 계산하는 동안: 최대 0.5초', 'red')
        elif nth == 0: bot('처음 구현: 포탈을 열면')
        else: bot(f'{nth}번 열면 {nth}번 멈춘다', 'red')
        if nth and not fr: x, y = m('doorSide'); K.tag(x - 120, y - 6, '타원을 따라 정밀하게', 'white', 24)
    if shot == 'D4':
        nth = int(v('nth'))
        bars(K, 0.5, 0.01 if nth else 0)
        if v('bub') > 0.5:
            x, y = m('bubTop'); K.tag(x - 150, y + 6, '포탈 둘레만', 'cyan', 26)
            x, y = m('doorSide'); K.tag(x - 110, y - 6, '네모로 덜 정밀하게', 'cyan', 24)
        if nth == 0: bot('고친 방법')
        elif v('passed') < 0.5: bot('포탈 둘레만, 덜 정밀한 충돌로', 'cyan')
        else: bot('멈춤이 눈에 띄지 않는다', 'green')
