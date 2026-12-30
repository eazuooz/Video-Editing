"""Labels for 10805. The panel shows the time from the fall to the next take-off as measured in the scene (tick = the time of the far flag); positions on the footage were read from the frames."""
IN = {'G1': 31.9, 'G2': 176.85}
MAN = [(31.9, 412, 657), (32.26, 354, 611), (32.44, 364, 474), (32.62, 364, 428), (32.80, 373, 489), (32.98, 370, 626), (33.16, 385, 764), (33.52, 330, 850), (33.70, 379, 712), (33.88, 409, 651), (34.24, 428, 636), (34.42, 452, 605), (34.60, 522, 584), (36.0, 522, 584)]
def at(keys, q):
    for (a, x, y), (b, z, w) in zip(keys, keys[1:]):
        if q <= b: k = max(0, (q - a) / (b - a)); return x + (z - x) * k, y + (w - y) * k
    return keys[-1][1:]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        x, y = at(MAN, q); K.tag(492, 60, '저장 지점이 없는 게임', 'white', 54)
        if q < 32.5: K.text(x + 40, y - 150, '조금만 더…!', 'white', 68, 11)
        elif q < 33.45: K.text(x + 170, min(y - 110, 640), '으아아~!', 'yellow', 100, 14)
        elif q > 33.8: K.text(500, 430, '또 올라가야지…', 'white', 76, 12)
    if shot == 'G2':
        K.tag(492, 60, '쓰러졌는데…' if q < 179.25 else '2초도 안 돼서 다시!', 'white' if q < 179.25 else 'green', 56)
        if 177.05 < q < 177.62: K.text(330, 400, '앗!', 'red', 92, 13)
        if q > 177.6: K.ring(284, 513, 62, 'ink', 16); K.ring(284, 513, 62, 'red', 9)
        if q > 179.0:
            k = min(1, (q - 179.0) / 0.3); a, b = (356, 500), (356 + 440 * k, 500 - 40 * k)
            if k > 0.15: K.arrow(a, b, 'ink', 22, 50); K.arrow(a, b, 'green', 12, 40)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; x, y = p('cat'); n = int(v('tries') + 0.5); hit0, tj1, hit1 = v('hit0'), v('tj1'), v('hit1')
    K.tag(492, 46, '깃발이 저 멀리 있다면' if one else '깃발만 옮겼다! 나머지는 그대로', 'white', 46)
    if one:
        if hit0 < t < hit0 + 0.3: K.text(clamp(p('alien')[0] - 60, 200), p('alien')[1] - 70, '으악!', 'red', 84, 13)
        a = (t - hit0 - 0.3) / max(0.1, tj1 - hit0 - 0.3)
        if 0 < a < 0.42: K.text(clamp(x - 60, 270), max(150, y - 34), '더 멀리 뛰어야지!', 'yellow', 62, 11)
        elif 0.42 <= a < 0.7: K.text(clamp(x + 170, 160), y - 20, '더… 뭐였지?', 'white', 58, 10)
        elif 0.7 <= a < 1: K.text(clamp(x + 150, 150), y - 24, '까먹었다…', 'white', 64, 11)
        if t > hit1 + 0.25: K.text(clamp(p('alien')[0] + 40, 170), p('alien')[1] - 66, '또 왔어?', 'green', 84, 13)
    else:
        if v('plant') <= t < v('plant') + 0.45: K.text(clamp(p('flag')[0], 130), p('flag')[1] - 30, '콕!', 'yellow', 92, 13)
        if n == 1 and t > hit0 + 0.05 or n == 2 and t < tj1 + 0.35: K.text(clamp(x + 40, 190), y - 30, '더 멀리!', 'yellow', 70, 12)
        if n == 2 and t > hit1 + 0.05 or n == 3 and t < v('tj2') + 0.35: K.text(clamp(x + 40, 210), y - 30, '조금만 더!', 'yellow', 70, 12)
        if t > v('land') + 0.1: K.text(660, 236, '세 번 만에 성공!', 'green', 76, 12)
        if t > v('land') + 0.5: K.text(clamp(p('alien')[0], 140), 738, '잘 가~!', 'white', 66, 11)
    c, ref = v('clock'), v('ref'); K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(196, 848, '실패→재도전', 'white', 46, 3); K.box(362, 826, 762, 870, 'grey', 3, 'navy'); w = lambda s: int(396 * min(1, s / 2.8))
    if c > 0.01: K.box(364, 828, 364 + max(6, w(c)), 868, 'red' if one else 'green', 1, 'red' if one else 'green')
    if not one: K.line((364 + w(ref), 818), (364 + w(ref), 878), 'red', 7, None); K.text(364 + w(ref), 806, '아까', 'red', 34, 2)
    K.text(862, 846, '%.1f초' % max(0, c), 'red' if one else 'green', 68, 4)
