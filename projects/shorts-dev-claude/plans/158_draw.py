"""Labels for 158: the number cards of the body, how two of them change places, and what the creature became."""
import math
MINT, RED = 'mint', 'red'
def cards(K, on, nums, sw=None, hot=None):
    xs = {'w': 180, 'h': 492, 'l': 804} if 'w' in on else {'h': 312, 'l': 672}; names = {'w': ('가로', 'white'), 'h': ('높이', MINT), 'l': ('길이', RED)}
    for k, x in xs.items():
        if not on.get(k): continue
        K.box(x - 146, 778, x + 146, 888, 'yellow' if k == hot else names[k][1], 13 if k == hot else 6, 'ink'); K.text(x - 66, 833, names[k][0], names[k][1], 50)
        if sw is None or k == 'w': K.text(x + 72, 833, str(int(nums[k])), 'white', 74)
    if sw is not None:
        a, b = xs['h'] + 72, xs['l'] + 72; lift = 96 * math.sin(math.pi * sw)
        K.text(a + (b - a) * sw, 833 - lift, str(int(nums['h'])), 'yellow' if 0 < sw < 1 else 'white', 74); K.text(b + (a - b) * sw, 833 + 0.55 * lift - (1.1 * lift if sw else 0), str(int(nums['l'])), 'yellow' if 0 < sw < 1 else 'white', 74)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0)
    if shot == 'D1': K.tag(492, 48, '몸통 = 숫자 세 개', 'yellow', 52); cards(K, {'w': 1, 'h': 1, 'l': 1}, {'w': v('nw'), 'h': v('nh'), 'l': v('nl')}, None, [None, 'w', 'h', 'l'][int(v('hl'))])
    if shot == 'D2': K.tag(492, 48, '낮고 길쭉한 돼지', 'yellow', 52); cards(K, {'h': v('ch'), 'l': v('cl')}, {'h': 8, 'l': 16})
    if shot == 'D3': K.tag(492, 48, '우뚝! 넌 누구니?' if v('up') else '높이와 길이를 바꾸면?', 'red' if v('up') else 'yellow', 52); cards(K, {'h': 1, 'l': 1}, {'h': 8, 'l': 16}, v('sw'))
    if shot == 'D4':
        K.tag(492, 48, '딱 두 숫자 차이!' if v('two') else '다시 돼지!', 'mint' if v('two') else 'yellow', 52)
        if v('two'):
            for k, a, b in (('p1', 8, 16), ('p2', 16, 8)):
                x = min(max(marks[k][0], 202), 782); K.box(x - 190, 778, x + 190, 888, 'white', 4, 'ink'); K.text(x - 96, 833, f'높이 {a}', MINT, 46); K.text(x + 96, 833, f'길이 {b}', RED, 46)
        elif v('ch'): cards(K, {'h': 1, 'l': 1}, {'h': 8, 'l': 16}, v('sw'))
    if shot == 'D5': K.tag(492, 48, '으스스해... 합격!' if v('keep') else '이상하니까 지울까?', 'mint' if v('keep') else 'yellow', 52)
    if shot == 'D6':
        K.tag(492, 48, '으악, 쫓아온다!' if v('chase') else '나뭇잎 무늬를 착착', 'red' if v('chase') else 'mint', 52)
