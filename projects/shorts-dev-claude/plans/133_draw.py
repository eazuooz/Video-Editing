"""Labels for 133: the attack bar, the roll or jump sign on each ball, the jar with its countdown, and the button name."""
import math
def sign(K, x, y, jump, grey):
    c = '#ffffff' if grey < .5 else '#e2e6ea'
    if jump: K.d.polygon([(x, y - 17), (x + 15, y + 1), (x + 6, y + 1), (x + 6, y + 16), (x - 6, y + 16), (x - 6, y + 1), (x - 15, y + 1)], fill=c); return
    r = 13; K.d.arc((x - r, y - r, x + r, y + r), 300, 210, fill=c, width=5); a = math.radians(210); px, py = x + r * math.cos(a), y + r * math.sin(a)
    K.d.polygon([(px - 9, py + 3), (px + 8, py + 4), (px - 1, py - 12)], fill=c)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0; at = lambda k: marks[k][:2] if k in marks else (492, 400)
    jump = shot == 'D5'
    for i in range(4):
        if f'b{i}' in marks: sign(K, *at(f'b{i}'), jump, v(f'g{i}'))
    b = at('btn'); K.tag(max(96, b[0] - 30), b[1], '점프' if jump else '구르기', 'cyan' if jump else 'yellow', 40)
    if -.5 < v('atk') < 1 and shot != 'D5':
        h = at('hero'); K.bar(h[0] - 92, h[1] - 12, 184, 24, v('atk'), 'red'); K.text(h[0], h[1] - 34, '공격 중', 'white', 30)
    if v('jarK') > .9 and shot in ('D2', 'D3', 'D4'):
        j = at('jar'); K.tag(j[0], j[1] - 16, '맡아 두는 통', 'cyan', 32)
    if shot == 'D1':
        if v('dead') > .5: K.tag(492, 48, '납작!', 'red', 60)
        elif v('deny') > .5: K.tag(492, 48, '공격 중이라 안 돼요!', 'red', 46)
        else: K.tag(492, 48, '버튼을 무시하는 게임', 'yellow', 46)
    if shot == 'D2':
        if v('safe') > .5: K.tag(492, 48, '선입력 성공!' if say == 5 else '구르기!', 'mint', 52)
        elif v('kept') > .5: K.tag(492, 48, '버튼 보관 중', 'mint', 46)
        else: K.tag(492, 48, '버튼을 맡아 두는 게임', 'yellow', 46)
    if shot == 'D3':
        n = int(v('rolls'))
        if v('splash') > .5: K.tag(492, 48, '풍덩!', 'cyan', 60)
        elif n: K.tag(492, 48, f'구르기 {n}번째', 'red', 50)
        else: K.tag(492, 48, f"맡아 둔 버튼 {int(v('count'))}개", 'yellow', 46)
    if shot == 'D4':
        if v('left') > 0 and 'jarC' in marks:
            x, y = at('jarC'); r = 74; K.d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * v('left'), fill='#54f0a8' if v('left') > .4 else '#ff6b5a', width=9)
        if v('safe') > .5: K.tag(492, 48, '딱 한 번만 굴러요', 'mint', 48)
        elif v('tossed') > .5: K.tag(492, 48, '오래됐어요, 버리기!', 'red', 46)
        else: K.tag(492, 48, '맡아 두는 시간이 있어요', 'yellow', 46)
    if shot == 'D5':
        if v('landed') > .5: K.tag(492, 48, '닿자마자 점프!', 'mint', 50)
        elif v('early') > .5: K.tag(492, 48, '아직 공중인데 눌렀어요', 'yellow', 46)
        else: K.tag(492, 48, '징검다리 건너기', 'yellow', 46)
