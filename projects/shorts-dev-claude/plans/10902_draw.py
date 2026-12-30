"""Labels for 10902. G1 the ladders vanish and walls rise round the pool, G2 the Grim Reaper of the trailer, G3 and G4 other odd events, D1/D2 the same three things with a different first choice, G5 the lot being built."""
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 37, '사다리 없애고, 벽 세우고!', 'yellow', 52)
    elif shot == 'G2':
        K.tag(492, 60, '저승사자 등장!', 'yellow', 62)
        if t > 0.62: K.text(300, 800, '폭죽까지 펑!', 'white', 70, 12)
    elif shot == 'G3':
        K.tag(492, 60, '변기 쓰고 춤!', 'white', 60)
    elif shot == 'G4':
        K.tag(492, 60, '집엔 불까지!', 'white', 60)
    else:
        K.tag(492, 60, '재료를 하나씩 놓으면', 'white', 54)
        if t > 1.35: K.text(492, 800, '이야기는 플레이어가!', 'yellow', 78, 13)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; spl = v('spl')
    sx, sy = p('sign')
    if sx < 880: K.text(sx, sy, '개 조심!', '#c8322b', 56, 0)
    if one:
        w = [v('t1'), v('t2'), v('t3')]
        for name, word, at in zip(('ball', 'fish', 'dog'), ('공', '생선', '잠든 개'), w):
            if at <= t < v('push') - 0.05:
                x, y = p(name); s = 1 + 0.35 * max(0, 1 - (t - at) / 0.16)
                K.text(866 if name == 'dog' else clamp(x, 60), y - (66 if name == 'dog' else 0), word, 'yellow', int(66 * s), 12)
        if v('push') <= t < v('hitT'): K.text(clamp(p('ball')[0], 120), p('ball')[1] + 6, '데굴!', 'white', 64, 11)
        if v('hitT') <= t < v('hitT') + 0.5: K.text(clamp(p('dog')[0], 120), p('dog')[1] - 6, '콩!', 'red', 96, 15)
        if spl <= t < spl + 0.5: K.text(clamp(p('pool')[0], 190), 250, '풍덩!', 'cyan', 116, 17)
        for a in (0.42, 1.3):
            if spl + a <= t < spl + a + 0.6: K.text(clamp(p('dog')[0] - 78, 130), p('dog')[1] + 4, '멍! 멍!', 'white', 66, 12)
        K.tag(492, 46, '셋 다 똑같이 놓고 시작' if t < v('push') - 0.05 else '먼저 공을 굴리면?', 'white', 50)
    else:
        if t < v('p1') + 0.1 and t > 0.12: K.text(clamp(p('fish')[0], 120), p('fish')[1], '생선!', 'yellow', 66, 12)
        if v('eatT') <= t < v('eatT') + 0.42: K.text(clamp(p('dog')[0], 130), p('dog')[1] + 6, '냠냠!', 'white', 70, 12)
        if v('eatT') + 0.42 <= t < spl - 0.4: K.text(clamp(p('dog')[0] + 30, 70), p('dog')[1] - 30, '♥', '#ff5a78', 96, 14)
        if spl <= t < spl + 0.5: K.text(clamp(p('pool')[0], 190), 250, '풍덩!', 'cyan', 116, 17)
        K.tag(492, 46, '처음부터 다시!' if t < 0.55 else '먼저 생선을 주면?', 'white', 50)
    done = t > spl + 0.05; K.box(30, 796, 954, 898, 'navy', 4, 'ink'); ch = t >= (v('push') if one else 0.2); K.text(236, 848, '첫 선택  %s' % (('공' if one else '생선') if ch else '...'), 'yellow' if ch else 'grey', 56, 4)
    K.text(686, 848, (('쫓기다 풍덩!' if one else '같이 물놀이!') if done else '결과  ...'), ('red' if one else 'green') if done else 'grey', 56, 4)
