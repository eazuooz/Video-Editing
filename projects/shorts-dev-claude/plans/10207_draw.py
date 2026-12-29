"""Labels for 10207. Positions in the game pictures were read off the trailer (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '침대가 문에 꽉!' if t > 0.75 else '침대를 밖으로', 'red' if t > 0.75 else 'yellow', 50)
    if shot == 'G2': K.tag(492, 846, '쨍그랑!' if t > 0.6 else '문으로는 못 나간다', 'red', 56 if t > 0.6 else 48)
def dim(K, a, b, y, s, color, size=48):
    K.line((a, y - 20), (a, y + 20), color, 7); K.line((b, y - 20), (b, y + 20), color, 7)
    m = (a + b) / 2; K.arrow((m, y), (a, y), color, 7, 20); K.arrow((m, y), (b, y), color, 7, 20); K.tag(m, y + 48, s, color, size)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); n = int(vals.get('n', 0)); al = int(vals.get('all', 0)); w = vals.get('w', 0); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, {'hall': '다 꾸민 성', 'stuck': '왕이 문에 꼈다!'}.get(say, '문을 넓히려면'), {'hall': 'white', 'stuck': 'red'}.get(say, 'yellow'), 52)
        K.tag(492, 864, '뜯어낸 장식 %d / %d개' % (n, al) if say == 'off' else '장식 %d개' % al, 'red' if say == 'off' else 'yellow', 52)
    if shot == 'D2':
        K.tag(492, 44, {'real': '왕은 진짜 크기, 진짜 속도', 'stuck': '꾸미기 전에 알았다!'}.get(say, '회색 상자 두 개'), {'real': 'white', 'stuck': 'yellow'}.get(say, 'white'), 50)
        K.tag(492, 864, '그레이박싱 Grayboxing', 'cyan', 50)
        if say in ('real', 'stuck'): x, y = at('kr'); K.tag(min(800, x + 150), y - 60, '충돌체 Collider', 'mint', 38)
    if shot == 'D3':
        c = 'red' if w < 1.9 else 'mint'; a, b = at('dl'), at('dr')
        if vals.get('kz', 0) > -0.45: dim(K, a[0], b[0], a[1] + 26, '문 %.1f' % w, c, 52)
        K.tag(492, 44, {'pass': '통과!'}.get(say, '왕의 폭은 1.9 그대로'), 'mint' if say == 'pass' else 'white', 60 if say == 'pass' else 50)
        K.tag(492, 864, {'tight': '문 1.2 < 왕 1.9', 'num': '숫자 하나만 바꾼다', 'wide': '문 폭 1.2 → 2.4'}.get(say, '움직인 건 상자 2개뿐'), {'tight': 'red', 'pass': 'mint'}.get(say, 'yellow'), 50)
    if shot == 'D4':
        K.tag(492, 44, {'dress': '이제 꾸미기', 'again': '한 번 더 지나가기'}.get(say, '꾸민 뒤에도 통과!'), {'dress': 'white', 'again': 'yellow'}.get(say, 'mint'), 52)
        K.tag(492, 864, '장식 %d개' % n, 'yellow', 48)
