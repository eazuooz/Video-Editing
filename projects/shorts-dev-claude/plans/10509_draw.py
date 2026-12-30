"""Labels for 10509. The two numbers never change; the ring shows which ground lies under a crown, and the last shot names what the two kinds of ground are good for."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '하나하나 심은 것처럼 보이는 숲', 'white', 48)
    if shot == 'G2': K.tag(492, 852, '붉은 풀숲에 몸을 숨긴다', 'yellow', 50)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); n = int(v('n'))
    count = '나무 15그루 · 풀 %d포기' % n
    if shot == 'D1':
        K.tag(492, 50, count, 'white', 50); x, y = p('cat')
        if t < v('tplanted'): K.text(x, y - 40, '골고루! 골고루!', 'yellow', 74, 10)
        elif t > v('tplanted') + 0.38: K.text(492, 330, '인조 잔디…?', 'red', 128, 14)
        else: K.text(x, y - 40, '완벽해!', 'green', 84, 11)
    if shot == 'D2':
        K.tag(492, 50, count + ' 그대로', 'yellow' if v('tk2') < t < v('tk2') + 1.3 else 'white', 50)
        if 0.2 < t < v('tdone') - 0.1:
            x, y = p('ring2'); K.text(x, y - 40, '그늘', 'yellow', 66, 10); x, y = p('ring'); K.text(x, y - 40, '그늘', 'yellow', 66, 10)
        if v('tdone') < t < v('tk2') + 1.2: K.text(492, 330, '숲이다!', 'green', 140, 14)
        if t > v('tk2') + 1.35: K.tag(492, 780, '수관(Canopy) 아래엔 심지 않기', 'white', 48); K.tag(492, 862, '배치 규칙 (Placement Rule)', 'cyan', 52)
        elif t > v('tmv'): K.tag(492, 862, '그늘의 풀 %d포기만 햇빛으로' % int(v('moved')), 'yellow', 50)
    if shot == 'D3':
        K.tag(492, 50, '빈 땅은 길, 풀숲은 숨을 곳', 'white', 50); x, y = p('cat')
        if t < v('thide'): K.text(clamp(x, 140), y - 6, '다다다!', 'yellow', 74, 10)
        elif t > v('thide') + 0.45: K.text(x + 40, y + 2, '쉿!', 'green', 92, 11)
        x, y = p('dog')
        if v('lost') > 0: K.text(clamp(x - 20, 170), y - 10, '어디 갔지?', 'white', 74, 10)
        elif 60 < x: K.text(clamp(x, 100), y, '거기 서!', 'red', 66, 10)
