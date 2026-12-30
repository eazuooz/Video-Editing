"""Labels for 10308. Positions in the trailer were read off by eye (stage pixels, source seconds)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '모르는 사람과 둘이 걷는 게임', 'white', 46)
    if shot == 'G2': K.tag(492, 60, '곁에 있으면 힘이 찬다', 'mint', 48)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '계획: 밀어서 도와주기', 'yellow', 50)
        if v('heave'): x, y = at('cat'); K.tag(x - 20, y - 46, '영차!', 'mint', 54)
    if shot in ('D2', 'D3'):
        n = int(v('pushes')) - (shot == 'D3')
        K.tag(492, 44, ('개발자도 밀었다!' if shot == 'D3' else '구덩이로 밀었다!') if n else ('이번엔 같이 만든 사람' if shot == 'D3' else '테스트 시작!'), 'red' if n else 'yellow', 50); K.tag(492, 868, '동물 배우들의 재연', 'white', 36)
        if v('fell'): x, y = at('cat'); K.tag(max(150, x), y + 20, '으악!', 'red', 52)
        if shot == 'D3': x, y = at('dev'); K.tag(min(850, x), y - 14, '개발자', 'yellow', 44)
    if shot == 'D4':
        if not v('act'): x, y = at('cat'); K.tag(max(150, x), y - 30, '재밌어요?', 'cyan', 46)
        if v('yes') and not v('act'): (a, b), (c, d) = at('dog'), at('dev'); K.tag(a, b - 24, '네!', 'yellow', 50); K.tag(c, d - 24, '네!', 'yellow', 50)
        if v('act'):
            K.tag(492, 52, '말: 재밌어요!', 'white', 46); K.tag(492, 128, f"행동: 구덩이로 밀기 ×{int(v('pushes'))}", 'red', 50)
        K.tag(492, 868, '플레이테스트 Playtest: 해 보게 하고 지켜보기', 'cyan', 40)
    if shot == 'D5':
        K.tag(492, 44, '밀기는 빼고, 붙으면 힘 충전' if v('pow') else '같은 장소에서 밀기만 빼면?', 'yellow', 50)
        if v('pass'): x, y = at('dog'); K.tag(max(120, x), y - 26, '어? 통과!', 'cyan', 48)
        if 0 < v('pow') < 1:
            for k, c in (('cat', 'mint'), ('dog', 'mint')): x, y = at(k); K.bar(x - 70, y - 40, 140, 26, v('pow'), c, '')
        if v('up'): K.tag(492, 864, '이번엔 둘이 함께!', 'mint', 52)
