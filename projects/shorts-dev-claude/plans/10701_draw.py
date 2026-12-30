"""Labels for 10701. The walked distance is the measured length of the cat's route in the scene (1 unit = 1 m)."""
import json, os
IN = json.load(open(os.path.join(os.path.dirname(__file__), '10701.json'), encoding='utf-8'))['shots']
CHEST = [(23.5, 276, 606), (24.0, 340, 640), (24.6, 404, 688), (25.2, 462, 730), (25.8, 500, 752), (26.1, 505, 756)]
def at(keys, q):
    for (a, x, y), (b, z, w) in zip(keys, keys[1:]):
        if q <= b: k = max(0, (q - a) / (b - a)); return x + (z - x) * k, y + (w - y) * k
    return keys[-1][1:]
def game(K, shot, t):
    if shot == 'G1':
        x, y = at(CHEST, IN[shot]['in'] + t); K.ring(x, y, 58, 'yellow', 8)
        if t < 1.2: K.tag(492, 60, '어? 저 밑에 보물상자!', 'yellow', 54)
        else: K.tag(492, 60, '근데 내려가는 길은…?', 'white', 54)
    if shot == 'G2': K.tag(492, 60, '상자에서 동전이 와르르~!', 'yellow', 52)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); m = int(v('metres') + 0.5); fx, fy = p('fish')
    if m: K.tag(492, 858, '걸은 거리 %d m' % m, 'red' if shot == 'D1' else 'green', 56)
    a, b = p('exit'); K.tag(clamp(a, 62), b, '출구', 'white', 42)
    if shot == 'D1':
        K.tag(492, 48, '창문 바로 옆에 보물방 문', 'white', 50)
        if t > v('topen') + 0.5: K.text(clamp(x + 150, 170), y - 10, '벌써 끝?', 'white', 76, 11)
    if shot == 'D2':
        K.tag(492, 48, '문만 옮겼다! 보물·출구는 그대로', 'white', 46)
        if 0.1 < t < 0.8: a, b = p('portal'); K.text(clamp(a, 170), max(125, b - 26), '문 이사~!', 'yellow', 62, 10)
        if v('twin') - 0.2 < t < v('tthud') - 0.02: K.text(clamp(x, 170), y + 225, '보물이다!', 'yellow', 66, 10)
        if v('tthud') < t < v('tleave') + 0.1: K.text(clamp(x + 240, 215), y + 120, '쿵! 못 가네…', 'white', 66, 10)
        if v('texit') - 0.12 < t < v('tback') + 0.25: K.text(clamp(x - 235, 215), y - 26, '그래도 궁금해!', 'yellow', 62, 10)
        if v('tgap') < t < v('topen') - 0.35: K.text(clamp(x + 40, 215), y - 30, '어? 샛길이다!', 'yellow', 62, 10)
        if t > v('topen') + 0.15: K.text(clamp(fx, 180), max(158, fy - 60), '찾았다~!', 'green', 88, 12)
