"""Labels for 176."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        if v('on') < 0.5: bot('게임이 그린 화면')
        elif v('side') < 0.15: bot('찰칵!', 'yellow', 52)
        else: bot('그림 한 장으로 저장', 'mint')
    if shot in ('D1', 'D4') and (shot == 'D4' or v('side') > 0.95):
        x, y = m('pic'); w = v('w') if shot == 'D4' else -1; K.tag(x, y, '찍어 둔 그림' if w < 0 else '깨진 그림' if w < 1.8 else '뒤에 둔 검은 판', 'mint' if w < 0 else 'red' if w < 1.8 else 'grey', 34); x, y = m('cam'); K.tag(x, y, '게임 카메라', 'white', 30); x, y = m('world'); K.tag(min(x, 850), y, '진짜 세상', 'gold', 34)
    if shot == 'D2': bot('유리처럼 금 긋기' if v('ex') < 0.5 else f"조각 {v('n'):.0f}개, 저마다 제자리 그림", 'white' if v('ex') < 0.5 else 'mint')
    if shot == 'D3': bot(f"벌써 조각 {v('n'):.0f}개, 티가 안 난다" if v('w') < 0 else '조각마다 밀고 돌리기' if v('go') < 0.5 else '와장창!', 'white' if v('w') < 0 else 'red', 44 if v('go') < 0.5 else 56)
    if shot == 'D4' and v('w') > 0.3: bot('깨진 건 그림뿐' if v('k') < 0.5 else '캐릭터도 땅도 멀쩡하다', 'red' if v('k') < 0.5 else 'mint')
    if shot == 'D5': bot('선 양쪽을 반대로 조금씩' if v('cuts') < 1.5 else '공간이 갈라진 것 같다' if v('heal') > 0.5 else '되돌리면 말끔', 'white' if v('cuts') < 1.5 else 'mint')
def game(K, shot, t): pass
