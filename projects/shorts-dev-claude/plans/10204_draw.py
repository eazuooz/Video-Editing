"""Labels for 10204. Positions in the game pictures were read off the recordings (stage pixels)."""
def ray(K, a, b):
    K.line(a, b, 'ink', 15, (20, 14)); K.line(a, b, 'yellow', 8, (20, 14))
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '1985년, 첫 번째 맵' if t < 2.07 else '고친 맵은 다음 날에', 'white' if t < 2.07 else 'red', 48)
    if shot == 'G2': K.tag(492, 846, '종이 조각을 돌려 놓고' if t < 1.9 else '새 땅을 걷는다', 'mint' if t < 1.9 else 'yellow', 48)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '모눈종이에 그린 맵' if say == 'draw' else '종이 위를 걷기', 'white', 46)
        if say in ('fork', 'one', 'two', 'none'): x, y = at('fork'); K.tag(x + 30, y - 200, '갈림길', 'yellow', 46)
        e = at('eye')
        for k, w in (('t1', 'one'), ('t2', 'two')):
            if say in (w, 'none') or (w == 'one' and say == 'two'): x, y = at(k); ray(K, e, (x - 34, y)); K.text(x + 4, y - 4, '?', 'yellow', 92, 7)
        if say == 'none': K.tag(492, 864, '나무에 가려 안 보인다', 'red', 48)
    if shot == 'D2':
        K.tag(492, 44, {'rub': '지우개로 슥슥', 'move': '갈림길만 옮긴다'}.get(say, '시작과 성은 그대로'), 'yellow' if say in ('rub', 'move') else 'white', 46)
        if say in ('rub', 'move'): x, y = at('fk'); K.tag(x, y + 84, '갈림길', 'yellow', 40)
        if say == 'see': ray(K, at('eye'), at('gate')); x, y = at('castle'); K.tag(min(800, x) - 285, max(140, y - 60), '성이 보인다!', 'mint', 48)
        if say == 'home' or (say == 'see' and t > 4.85): K.tag(492, 864, '고를 이유가 생겼다', 'mint', 48)
    if shot == 'D3':
        if say == 'built': K.tag(492, 44, '벽까지 다 세운 맵', 'white', 46)
        if say == 'crash': K.tag(492, 74, '와르르!', 'red', 76)
        if say == 'again': K.tag(492, 74, '다시 쌓을 벽돌 %d개' % int(vals.get('n', 0)), 'red', 56); K.tag(492, 864, '종이였다면 지우개 한 번', 'white', 46)
    if shot == 'D4':
        K.tag(200, 76, '종이 그림 하나', 'white', 42); x, y = at('la'); K.tag(x, y, '중력 약하게', 'cyan', 42); x, y = at('lb'); K.tag(x, y, '중력 세게', 'red', 42)
        if t > 1.46: x, y = at('rb'); K.tag(x, y, '탁!', 'red', 56)
        if t > 2.15: x, y = at('ra'); K.tag(x, y, '둥실~', 'cyan', 56)
