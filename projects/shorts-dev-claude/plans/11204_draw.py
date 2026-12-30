"""11204 (level design 12.04) labels: four miners in one pod, four separate starting spots, one shared spot, gear by the exit, the long walk."""
import math
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1': big('다닥다닥', 0.3, 'white')
    if shot == 'G2': big('우르르!', 0.35, 'gold')
    if shot == 'G3': big('시작 자리', 0.12, 'yellow')
    if shot == 'G4': big('번쩍!', 0.95, 'gold')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, a=52, s=58): K.text(232, 848, l, 'white', a, 5); K.text(660, 848, r, c, s, 6)
    def say(k, s, c, a, z, m=140, dy=26): x, y = p(k); K.text(clamp(x, m), max(60, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    if shot == 'D1':
        low('시작 자리 4곳', f"보이는 친구 {int(v('seen'))}명", 'red'); s = v('scare')
        for i, (w, a) in enumerate((('얘들아?', 1.02), ('어디야?', 1.18), ('나 혼자야?', 1.34), ('여보세요?', 1.5))):
            if a <= t < s: say('c%d' % i, w, 'white', a, 50, 135, 0)
        for k in ('x0', 'x1'):
            if v('line') + 0.25 <= t < v('lineEnd'):
                x, y = p(k); r = int(34 * (0.6 + 0.4 * pop(t, v('line') + 0.25)))
                for w, c in ((26, 'ink'), (14, 'red')): K.line((x - r, y - r), (x + r, y + r), c, w, None); K.line((x - r, y + r), (x + r, y - r), c, w, None)
        for i in range(4):
            if t >= s + 0.09 * i + 0.05: say('c%d' % i, '으악!', 'gold', s + 0.09 * i + 0.05, 70, 125, 0)
    elif shot == 'D2':
        if t < v('out'): low('시작 자리', '1곳으로!', 'yellow', 58, 62)
        else: low('시작 자리 1곳', f"보이는 친구 {int(v('seen'))}명", 'green')
        if v('m1') + 0.05 <= t < v('land') - 0.1: K.text(492, 300, '여기로!', 'yellow', int(44 + 26 * pop(t, v('m1') + 0.05)), 6)
        if v('land') + 0.05 <= t < v('open') - 0.05: K.text(492, 150, '덜컹덜컹', 'white', int(48 + 28 * pop(t, v('land') + 0.05)), 6)
        if v('open') + 0.05 <= t < v('open') + 0.75: K.text(492, 150, '낑낑…', 'white', int(50 + 30 * pop(t, v('open') + 0.05)), 6)
        for j, i in enumerate((2, 3, 1)):
            a = v('ar') + 0.14 * j
            if t >= a: say('c%d' % i, str(j + 1), 'yellow', a, 74, 60, 0)
        if t >= v('ar'): say('c0', '나', 'white', v('ar'), 54, 60, 0)
        if t >= v('ar') + 0.42: K.text(492, 150, '셋 다 보인다!', 'gold', int(56 + 32 * pop(t, v('ar') + 0.42)), 7)
        if 'bat' in marks and t >= v('bo'): say('bat', '넷이나?!', 'white', v('bo'), 52, 150, -150)
    elif shot == 'D3':
        g = int(v('got')); low('장비 챙긴 친구', f'{g}명', 'green' if g == 4 else 'yellow', 56, 74)
        if v('take') - 0.15 <= t < v('take') + 0.75: say('yam', '앗, 내 곡괭이!', 'white', v('take') - 0.15, 52, 210, 4)
        if t >= v('cheer') + 0.05: K.text(492, 150, '다 모였다!', 'gold', int(56 + 32 * pop(t, v('cheer') + 0.05)), 7)
    else:
        q = v('prog'); a, b = 196, 790; K.text(108, 848, '시작', 'white', 50, 5); K.text(876, 848, '목표', 'cyan', 50, 5); K.line((a, 848), (b, 848), 'grey', 12, None); x = a + (b - a) * q
        if x - a > 6: K.line((a, 848), (int(x), 848), 'yellow', 14, None)
        K.ring(int(x), 848, 15, 'ink', 14); K.ring(int(x), 848, 12, 'gold', 11)
        if v('late') + 0.1 <= t < v('flop'): K.text(492, 130, '한참 뒤…', 'white', int(48 + 26 * pop(t, v('late') + 0.1)), 6)
        if 'snail' in marks and v('late') + 0.5 <= t < v('flop') + 0.1 and 60 < p('snail')[0] < 930: say('snail', '먼저 갈게~', 'yellow', v('late') + 0.5, 50, 160, 0)
        if t >= v('flop') + 0.1: K.text(492, 250, '털썩!', 'gold', int(60 + 36 * pop(t, v('flop') + 0.1)), 7); K.text(492, 130, '아직 절반…', 'red', int(46 + 26 * pop(t, v('flop') + 0.3)), 6) if t >= v('flop') + 0.3 else None
