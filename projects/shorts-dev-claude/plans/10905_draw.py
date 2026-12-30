"""Labels for 10905. G1/G2 fights in two regions, G3 the four regions of the way out in one take, D1/D2 three equal corridors with different materials, G4/G5 falling and waking up at home."""
IN = {'G3': 41.24}
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '지옥 탈출 액션', 'white', 54)
    elif shot == 'G2':
        K.tag(492, 60, '지도도 없는데...', 'white', 54)
        if t > 0.35: K.text(492, 800, '여긴 어디쯤?', 'yellow', int(96 + 10 * (1 - pop(t, 0.35))), 15)
    elif shot == 'G3':
        q = IN[shot] + t; n = 0 if q < 41.94 else 1 if q < 42.93 else 2 if q < 44.06 else 3
        nm = ['초록빛 돌', '붉은 용암', '푸른 들판', '보랏빛 신전'][n]; co = ['mint', 'red', 'cyan', '#c9a2ff'][n]
        K.box(70, 712, 914, 890, 'navy', 4, 'ink')
        for i in range(4): K.ring(262 + 153 * i, 850, 15, co if i == n else 'grey' if i > n else 'white', 15 if i <= n else 5)
        for i in range(3): K.line((286 + 153 * i, 850), (391 + 153 * i, 850), 'white' if i < n else 'grey', 6)
        K.text(492, 772, '%d  %s' % (n + 1, nm), co, 80, 10)
        if n == 1: K.tag(492, 60, '아까 거긴 여기!', 'yellow', 58)
        else: K.tag(492, 60, '벽과 바닥이 통째로 바뀐다', 'white', 50)
    elif shot == 'G4': K.tag(492, 60, '앗...', 'white', 54)
    else:
        K.tag(492, 60, '다시 우리 집', 'white', 54)
        if t > 0.5: K.text(492, 800, '처음부터!', 'yellow', 100, 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(232, 848, '모양 그대로', 'white', 54); x, y = p('dog')
    if shot == 'D1':
        ts, tz, ta, tb, tw = v('ts'), v('tz'), v('ta'), v('tb'), v('tw')
        K.tag(492, 46, '회색 복도 셋, 모양이 똑같다' if t < ts else '재료만 입히면...' if t < tz - 0.2 else '한 층씩 내려가 보자' if t < tw + 0.3 else '집에서 점점 멀어진다', 'white', 46)
        nm, co = ('재료  없음', 'grey') if t < ts else ('재료만 따로!', 'yellow') if t < tz - 0.2 else ('재료  나무', '#ffc07a') if t < ta else ('재료  거친 돌', '#c9d4ea') if t < tb else ('재료  녹슨 쇠', '#ff9a5c')
        K.text(676, 848, nm if t < tw + 0.3 else '점점 낯설다!', co if t < tw + 0.3 else 'yellow', 56)
        if tz - 0.15 < t < ta - 0.34: K.text(clamp(x - 40, 150), y - 38, '랄랄라~', 'yellow', 64, 11)
        elif ta - 0.3 < t < ta + 0.02 or tb - 0.3 < t < tb + 0.02: K.text(clamp(x - 210, 150), y - 10, '으아아!', 'white', 70, 12)
        elif ta + 0.12 < t < tb - 0.36: K.text(clamp(x - 90, 190), y - 38, '여긴 어디...?', 'white', 60, 11)
        elif tb + 0.12 < t < tw + 0.05: K.text(clamp(x - 90, 190), y - 38, '덜덜덜', 'cyan', 72, 12)
        for i, (k, s, c) in enumerate([('s2', '우리 집', '#ffc07a'), ('s1', '낯선 동굴', '#dfe8ff'), ('s0', '으스스한 소굴', '#ff9a5c')]):
            if t > tw + 0.42 + 0.28 * i: a, b = p(k); K.text(clamp(a + 40, 200), b, s, c, 62, 13)
    else:
        tl, tc, tk = v('tl'), v('tc'), v('tk'); K.tag(492, 46, '다시 집으로, 뿅!' if t < tl else '돌아온 우리 집' if t < tk else '누가 그랬냐면...', 'white', 48)
        if tl + 0.05 < t < tc - 0.05: K.text(clamp(x - 30, 150), y - 38, '집이다!', 'yellow', 72, 12)
        if tc < t < tk: K.text(clamp(x + 10, 110), y - 44, '헉!', 'red', 92, 15)
        if tc + 0.35 < t < tk: a, b = p('claw'); K.ring(a, b, 196, 'yellow', 9)
        if t > tk + 0.45: a, b = p('kitten'); K.text(clamp(a + 215, 170), b + 268, '벅벅벅', 'white', 74, 13)
        if t > tk + 0.9: K.text(clamp(x - 10, 190), y - 44, '너였냐!', 'yellow', 74, 13)
        K.text(676, 848, '재료  나무' if t < tc else '벽에 무슨 일?!' if t < tc + 0.9 else '벽이 다 말한다!', '#ffc07a' if t < tc else 'red' if t < tc + 0.9 else 'yellow', 56)
