"""Labels for 10105. The hill, the temple and the distances are the models of Ep10105.cs."""
import math
def game(K, shot, t):
    s = {'G1': '장면 1 · 닫힌 문', 'G2': '장면 2 · 어두운 굴', 'G3': '장면 3 · 거인!', 'G4': '문 하나로 새 장면!'}[shot]; K.tag(492, 846, s, 'gold', 46)
    if shot == 'G3' and t > 1.2: K.ring(458 - (t - 1.5) * 42.7, 302, 96 + 6 * math.sin(t * 9), 'yellow', 7)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        top({'open': '벽이 없는 길', 'rise': '벽 하나만 세운다', 'hide': '똑같은 길, 벽 하나', 'tada': '똑같은 길, 벽 하나'}[say], 'white' if say == 'open' else 'gold')
        K.tag(492, 108, {'open': '처음부터 다 보인다', 'rise': '길은 그대로', 'hide': '아직 안 보인다', 'tada': '짜잔!'}[say], {'open': 'red', 'rise': 'white', 'hide': 'cyan', 'tada': 'mint'}[say], 40)
        x, y = at('goal')
        if say == 'open' and y > 230: K.arrow((x, y - 74), (x, y - 8), 'yellow', 8, 24)
        K.box(20, 612, 292, 884, 'white', 4); K.tag(156, 590, '위에서 본 길', 'white', 26); x, y = at('pg'); K.ring(x, y, 13, 'yellow', 6); x, y = at('pc'); K.ring(x, y, 9, 'red', 9)
    if shot == 'D2':
        k = int(say); top(f'장면 {k}', 'gold'); K.tag(492, 108, {1: '성문', 2: '거대한 여신상', 3: '신전'}[k], 'white', 44)
        if k == 1: K.tag(492, 872, '아크로폴리스를 본떠 줄여 만든 모형', 'white', 28)
    if shot == 'D3':
        K.box(-12, 442, 996, 466, 'navy', 0, 'navy'); K.tag(140, 36, '똑바로 가면', 'white', 36); K.tag(842, 36, '장면 1개', 'red', 38)
        if say == 'front': K.box(-12, 466, 996, 920, 'navy', 0, 'navy'); K.text(492, 690, '비스듬히 가면?', 'grey', 54, 0)
        else:
            sc = int(vals.get('sc', 1)); K.tag(152, 502, '비스듬히 가면', 'white', 36); K.tag(842, 502, f'장면 {sc}개', 'mint', 38)
            for i, s in enumerate(('옆면', '모퉁이', '정면')):
                if sc > i: K.tag(108, 570 + 58 * i, f'{i + 1} {s}', 'mint' if sc == i + 1 else 'white', 36)
    if shot == 'D4': top('영화감독 에이젠슈타인의 말'); K.tag(492, 112, '“가장 오래된 영화 중 하나”', 'gold', 46); x, y = at('sc'); K.tag(x, y, f'장면 {say}', 'gold', 32)
