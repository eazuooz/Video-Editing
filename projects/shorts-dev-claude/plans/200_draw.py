"""Labels for 200. Counts of boxes, cut pieces and copies are read from Ep200.cs, our own model. The marks on the rewind bar are what the footage shows;
that anything that changes is recorded and that this doubled the complexity of the code is what the lead programmer said in an interview."""
def game(K, shot, t):
    if shot == 'G1':
        if 1.4 <= t < 2.4: K.tag(492, 852, '출구가 지워졌다!', 'red', 42)
        elif 2.4 <= t < 4.8: K.tag(492, 852, '되감는 중', 'yellow', 42)
        elif t >= 4.8: K.tag(492, 852, '출구가 돌아왔다', 'green', 42)
    if shot == 'P1' and t >= 0.5: K.tag(492, 70, 'X = 사진을 붙인 순간', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 70, '바뀌는 것은 전부 기록한다', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z); w = v('w'); n = int(v('cutN'))
    if v('rew') > 0.5: K.tag(130, 76, '되감는 중', 'yellow', 36)
    if shot == 'D1':
        if w < 0.42: x, y = m('gate'); K.tag(x, y - 26, '출구', 'cyan', 32)
        if w < 0.10: x, y = m('photo'); K.tag(x, y - 24, '사진', 'gold', 30)
        if w < 0.42: bot('사진에 겹치는 부분이', 'gold')
        elif w < 0.70: bot(f'통째로 도려내진다: 조각 {n}개', 'red')
        else: bot('빈자리에 사진 속 공간이 들어간다')
    if shot == 'D2':
        if w < 0.14: bot('잘라 낸 조각을 버렸다면')
        elif w < 0.52: bot('사진 속 공간만 사라지고', 'gold')
        else:
            x, y = m('hole'); K.tag(x, y - 40, '출구가 없다', 'red', 34); bot('구멍이 그대로 남는다', 'red')
    if shot == 'D3':
        c = int(v('copyN'))
        if c: x, y = m('copies'); K.tag(492, 76, f'저장한 세상 {c}벌 = 상자 {c * int(v("boxes")):,}개', 'red' if c > 9 else 'white', 38)
        bot('한 걸음마다 통째로 저장하면', 'gold') if c < 14 else bot('바뀐 게 없어도 계속 쌓인다', 'red')
    if shot == 'D4':
        x, y = m('tray')
        if w >= 0.10: K.tag(492, 76, f'기록: 잘라 낸 조각 {int(v("moved"))}개', 'gold', 38)
        if w < 0.22: bot('바뀐 것만 적어 두자', 'gold')
        elif w < 0.66: bot('잘라 낸 조각만 보관한다', 'green')
        else: bot('그대로인 상자는 적지 않는다', 'green')
    if shot == 'D5':
        if w < 0.20: bot('① 사진 속 공간을 빼고', 'gold')
        elif w < 0.62: bot('② 조각을 제자리에 도로 끼운다', 'green')
        else: x, y = m('gate'); K.tag(x, y - 26, '출구', 'cyan', 32); bot('출구가 돌아왔다', 'green')
