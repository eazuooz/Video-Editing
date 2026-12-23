"""Labels for 143: the filmed brother, the computer that cannot read tape, every third picture, the outline, the dots and the two floors."""
import math
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        w, r = v('white'), v('run'); top('자, 뛰어!' if r else '흰옷으로 변신!' if w else '동생아, 이리 와 봐!', 'mint' if w else 'yellow')
        if r and int(t * 3) % 2 == 0: K.tag(150, 130, '● 녹화 중', 'red', 46)
        elif r: K.tag(150, 130, '○ 녹화 중', 'red', 46)
        if not r: x, y = at('kid'); K.tag(max(x, 120), y, '남동생', 'white', 48)
    if shot == 'D2':
        f, c = v('fail'), v('chew'); top('영상은 못 읽어요!' if f else '우물우물…' if c else '이 영상 좀 넣어 줘!', 'red' if f else 'yellow'); x, y = at('tape')
        if not c and not f: K.tag(min(x, 820), y - 6, '비디오테이프', 'white', 42)
        if v('bonk'): x, y = at('dev'); K.tag(min(x, 850), y - 10, '아얏!', 'white', 62)
    if shot == 'D3':
        b, n = int(v('beat')), int(v('shots')); dn = v('done'); top('사진 여덟 장 완성!' if dn else ('하나…', '찰칵!', '쉬고…')[b], 'mint' if dn or b == 1 else 'yellow')
        x, y = at('cam'); K.tag(min(x, 850), y, f'{n}장', 'white', 54)
    if shot == 'D4':
        top('몸만 또렷하게 남았다!' if v('fin') else '하얀 수정액으로 몸을 쓱쓱' if v('wh') else '까만 펜으로 배경을 쓱쓱', 'mint' if v('fin') else 'yellow')
    if shot == 'D5':
        top('움직인다!' if v('move') else '색까지 칠하면 완성!' if v('col') else '한 줄씩 읽는 중…', 'mint' if v('col') else 'yellow'); x, y = at('sh'); K.tag(x, y, '손질한 사진', 'white', 46); x, y = at('sc'); K.tag(x, y, '컴퓨터 화면', 'white', 46)
    if shot in ('D6', 'D7'):
        real = shot == 'D6'; fr = int(v('frame')); K.tag(150, 44, '진짜 동생' if real else '그림 1장', 'white' if real else 'red', 50); K.tag(150, 500, '게임 주인공' if real else '그림 8장', 'mint', 50)
        for i in range(8):
            x0 = 330 + i * 78; on = i == fr; K.box(x0, 478, x0 + 58, 528, 'yellow' if on else 'white', 8 if on else 3); K.text(x0 + 29, 503, str(i + 1), 'yellow' if on else 'white', 38, 6)
        if real and u > 0.45: K.tag(620, 44, '로토스코핑', 'yellow', 62)
        if not real:
            x, y = at('a')
            if x > 330: K.tag(x - 165, max(y, 120), '뻣뻣…', 'red', 46); x, y = at('b'); K.tag(x - 165, max(y, 570), '폴짝!', 'mint', 46)
def game(K, shot, t):
    if shot == 'G1' and 0.75 < t < 1.6: K.tag(700, 150, '폴짝!', 'mint', 60)
    if shot == 'P1' and 0.7 < t < 1.8: K.tag(560, 130, '영차!', 'white', 56)
    if shot == 'P1' and t > 2.95: K.tag(330, 130, '훌쩍!', 'mint', 60)
    if shot == 'G2' and 0.4 < t < 2.6: K.tag(492, 110, '찌르고, 막고!', 'yellow', 56)
    if shot == 'G3' and 0.6 < t < 1.9: K.tag(190, 420, '으라차차!', 'white', 54)
