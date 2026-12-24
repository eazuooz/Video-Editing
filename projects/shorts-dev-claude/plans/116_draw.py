"""Labels for 116."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1': bot('저마다 따로', 'red')
    if shot == 'D2': K.tag(250, 56, '흰 곳 = 센 바람', 'white', 38); K.tag(740, 56, '같은 자리의 풀', 'gold', 38); bot('흰 곳이 지나가면 풀이 눕는다', 'mint')
    if shot == 'D3':
        x, y = m('root'); K.tag(x - 190, y - 6, '뿌리는 그대로', 'gold', 36); bot('위로 갈수록 더 멀리', 'mint')
    if shot == 'D4': bot('큰 무늬 + 잔무늬' if v('two') > 0.5 else '큰 무늬만', 'mint' if v('two') > 0.5 else 'white')
    if shot == 'D5': bot('방향을 바꾸면 다 같이 돈다' if v('turned') > 0.5 else '바람은 하나', 'mint' if v('turned') > 0.5 else 'white')
def game(K, shot, t): pass
