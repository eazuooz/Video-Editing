"""Labels for 11302. Press places, distances and the crash come from Ep11302.cs, our own runner. The 50 ms in the tapping scene is an example inside the "tens of milliseconds" of Repp and Su (2013)."""
def game(K, shot, t):
    if shot == 'G1' and t > .5: K.tag(492, 852, '저절로 달리고, 나는 누르기만', 'yellow', 40)
    if shot == 'G2': K.tag(492, 852, '맵 = 눈으로 보는 악보', 'gold', 42)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    def gaps(color, label=None):
        base = color
        for i in range(5):
            if vals.get(f'g{i}', 0) <= 0: continue
            a, b = at(f'p{i}'), at(f'p{i + 1}'); y = 762
            if b[0] < 20 or a[0] > 964 or a[0] < -400: continue
            color = base if isinstance(base, str) else base(vals[f'g{i}'])
            x0, x1 = max(a[0], -20) + 6, min(b[0], 1010) - 6; K.line((x0, y), (x1, y), color, 7); K.line((x0, y - 16), (x0, y + 16), color, 6); K.line((x1, y - 16), (x1, y + 16), color, 6)
            if label and b[0] - a[0] > 150 and 120 < (a[0] + b[0]) / 2 < 870: K.text((a[0] + b[0]) / 2, y - 34, label(vals[f'g{i}']), color, 32)
    if shot == 'D1':
        top('발판이 흐르는 빠르기는 늘 그대로' if say == 'speed' else '누르는 자리마다 음표를 달면')
        if say != 'speed': gaps(lambda g: 'cyan' if g > .8 else 'gold', lambda g: '멀다' if g > .8 else '가깝다')
        bot('캐릭터는 저절로 달린다' if say == 'speed' else '멀면 느린 박자' if say == 'far' else '가까우면 빠른 박자', 'white' if say == 'speed' else 'cyan' if say == 'far' else 'gold')
    if shot == 'D2':
        top('간격을 똑같이 놓으면'); gaps('mint' if say != 'know' else 'cyan', lambda g: '같다'); bot({'same': '누르는 때도 똑같이 돌아온다', 'beat': '톡, 톡, 톡', 'know': '다음에 누를 자리를 이미 안다'}[say], {'same': 'white', 'beat': 'gold', 'know': 'cyan'}[say])
    if shot == 'D3':
        if say == 'move':
            top('장애물 하나만 뒤로'); bot('나머지는 그대로', 'white')
            if vals.get('shown', 0) > .5: x, y = at('moved'); K.ring(x, y + 14, 52, 'red', 6)
        else:
            top('손은 외운 박자대로 누른다'); x, y = at('learned')
            if 60 < x < 924: K.tag(x, y + 74, '외운 자리', 'gold', 30)
            bot('다음 음은 여기쯤이었는데…' if say == 'run' else '너무 일찍 내려왔다!', 'white' if say == 'run' else 'red')
    if shot == 'D4':
        slow = vals.get('slow') == '1'; top('여덟 배 느리게 보면' if slow else '규칙적인 소리에 맞춰 누르기'); x, y = at('rowA'); K.tag(x + 56, y + 12, '소리', 'cyan', 30); x, y = at('rowB'); K.tag(x + 56, y + 12, '손가락', 'gold', 30)
        if slow:
            for k, s, c, dy in (('tapAt', '먼저 누름', 'gold', 56), ('toneAt', '소리', 'cyan', -56), ('lateAt', '듣고 누르면', 'white', 56)):
                if k in marks and 230 < marks[k][0] < 900: K.tag(marks[k][0], marks[k][1] + dy, s, c, 28)
            bot('손가락이 소리보다 먼저' if vals.get('sound') else '소리가 나기 전인데 벌써 눌렀다' if vals.get('press') else '소리는 아직', 'gold' if vals.get('press') else 'white')
        else: bot('소리를 듣고 나서 누르는 걸까?')
    if shot == 'D5':
        top({'old': '외운 박자로 달리다가', 'sign': '모양과 소리가 바뀌면', 'new': '새 박자로 갈아탄다'}[say], {'old': 'white', 'sign': 'mint', 'new': 'gold'}[say]); x, y = at('gate')
        if 60 < x < 924: K.tag(x, y, '신호', 'mint', 34)
        a, b = at('ga'), at('gb')
        if b[0] > 30 and a[0] < 960: x0, x1 = max(a[0], -20), min(b[0], 1010); K.line((x0, 762), (x1, 762), 'mint', 7); K.line((x0, 746), (x0, 778), 'mint', 6); K.line((x1, 746), (x1, 778), 'mint', 6); (K.text((x0 + x1) / 2, 728, '기다릴 틈', 'mint', 34) if x1 - x0 > 170 else None)
        bot({'old': '간격은 아까와 똑같이', 'sign': '아, 바뀌는구나!', 'new': '이번에는 맞춰 뛰었다'}[say], {'old': 'white', 'sign': 'mint', 'new': 'gold'}[say])
