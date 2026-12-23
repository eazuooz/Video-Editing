"""Labels for 142: what the hero turned into, one name tag for everything, and the health-bar rule."""
import math
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900)
    if shot == 'D1':
        k = int(v('form')); K.tag(492, 48, ['옆에 있는 걸 따라 하자!', '부서진 조각이 됐다?', '깃발이 됐다?', '공이 됐다?'][k], 'yellow' if k == 0 else 'red', 54)
    if shot == 'D2':
        K.tag(492, 48, '이름표가 전부 똑같네?' if v('tags') else '컴퓨터 속으로 들어가면?', 'yellow', 54); hot = int(v('hot'))
        for i in range(5):
            x, y = at(f't{i}'); K.tag(x, y, '미니언', 'black' if i == hot else 'white', 46, 'yellow' if i == hot else 'ink')
        if 't4' in marks and not v('ghost'):
            x, y = at('empty'); r = 70
            for j in range(14): a = j * math.tau / 14 + t; K.line((x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + 0.24), y + r * math.sin(a + 0.24)), 'grey', 5)
            K.text(x, y, '?', 'white', 64)
        if v('ghost'): K.tag(492, 850, '아무도 못 보는 미니언도 있어요', 'red', 48)
    if shot == 'D3':
        g = v('gone'); K.tag(492, 48, '몸이 사라졌다!' if g else '안 보이는 걸 따라 하자!', 'red' if g else 'yellow', 54)
        x, y = at('tag'); K.tag(x, y, '미니언', 'white', 46); r = 74; y += 165
        for j in range(14): a = j * math.tau / 14 + t; K.line((x + r * math.cos(a), y + r * 1.15 * math.sin(a)), (x + r * math.cos(a + 0.24), y + r * 1.15 * math.sin(a + 0.24)), 'white', 5)
        if v('bump'): x, y = at('duck'); K.tag(x, y - 10, '어? 뭐지?', 'yellow', 46)
    if shot == 'D4':
        st = int(v('st')); K.tag(492, 48, '체력 막대가 있을까?' if not v('bars') else '체력 막대가 있는 것만!', 'yellow' if not v('bars') else 'mint', 54)
        for i in range(3):
            x, y = at(f'n{i}'); done = st >= i and st >= 0
            if v('bars'):
                if done: K.tag(x, y, '딩동댕!' if i == 2 else '땡!', 'mint' if i == 2 else 'red', 60)
                else: K.tag(x, y, '있다!' if i == 2 else '없다', 'mint' if i == 2 else 'grey', 46)
