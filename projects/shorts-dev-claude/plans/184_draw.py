"""Labels for 184."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1': x, y = m('box'); K.tag(x, y, '게임기 기억 공간', 'mint', 36); bot('여기에 도시 전체는 못 담는다' if v('cut') < 0.5 else '상자 밖은 비워 둔다', 'red' if v('cut') < 0.5 else 'mint')
    if shot in ('D2', 'D3'): x, y = m('disc'); K.tag(x, y, '디스크에서 읽기', 'white', 32)
    if shot == 'D2': x, y = m('drop'); K.tag(max(178, x), min(780, y), '지나온 길은 지우기', 'grey', 32); bot('앞길이 늘 먼저 와 있다', 'mint')
    if shot == 'D3':
        if v('slow') > 0.5: K.tag(860, 40, '느린 화면', 'white', 32)
        if v('over') > 0.5: x, y = m('edge'); K.tag(min(850, x + 135), y, '길이 없다!', 'red', 46)
        bot('읽기보다 차가 빠르다' if v('v') > 4 or v('stop') > 0.5 else '아직은 읽기가 앞선다', 'red' if v('v') > 4 or v('stop') > 0.5 else 'white')
    if shot == 'D4':
        K.tag(492, 40, '곧은 길', 'white', 36); bot('굽은 길', 'white', 36)
        if v('wait') > 0.5: x, y = m('es'); K.tag(x, y, '길 기다리는 중!', 'red', 36)
        x, y = m('eb'); K.tag(x, y, f"초속 {v('vb') * 4:.0f} m", 'gold' if v('vb') < 4.6 else 'white', 30)
    if shot == 'D5':
        x, y = m('pt'); K.tag(x if v('k') < 0.5 else 492, y, '엔진 소리는 그대로' if v('k') < 0.5 else '바람을 키우면 소리는 그대로', 'mint', 34)
        if v('k') > 0.6: x, y = m('pr'); K.tag(x, y, '엔진 힘을 줄이면 소리가 약해진다', 'red', 34)
        bot('공기 저항을 5퍼센트쯤 키우기' if v('k') < 0.5 else '둘 다 똑같이 느려진다', 'mint' if v('k') < 0.5 else 'white', 40)
def game(K, shot, t): pass
