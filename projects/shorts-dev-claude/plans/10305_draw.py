"""Labels for 10305. Positions in the game pictures were read off the trailer (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1':
        t -= 0.3
        if t < 2.15: K.tag(492, 846, '거위를 찾아보세요', 'yellow', 50)
        else:
            x = 288 + 24 * min(1, max(0, (t - 2.3) / 0.6)) - 20 * max(0, (t - 3.6) / 0.8); y = 450 + 14 * min(1, max(0, (t - 2.3) / 0.6)); K.ring(x, y, 62, 'red', 9); K.tag(x + 4, y - 108, '찾았다!', 'red', 48)
    if shot == 'G2':
        K.tag(492, 846, '숨어서 지켜보는 중', 'mint', 50)
        if t > 2.3: K.tag(132, 352, '빼꼼!', 'yellow', 44)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); sees = v('sees') > 0.5; y0 = 513
    K.box(-6, y0 - 7, 990, y0 + 7, 'white', 4, 'ink')
    K.tag(118, y0 + 44, '고양이 눈', 'cyan', 40)
    if shot == 'D1':
        K.tag(492, 44, '두 칸 높이', 'yellow', 52); K.tag(492, 864, '왈!!' if v('crash') else '어?!' if t > 4.62 else '벽만 보인다', 'red' if v('crash') else 'yellow' if t > 4.62 else 'white', 52)
    if shot == 'D2':
        K.tag(492, 44, '개수도 자리도 그대로, 높이만 절반', 'yellow', 48)
        if v('cutdone'): K.tag(492, 864, '가독성 Readability: 한눈에 읽힌다', 'cyan', 46)
        elif t < 0.6: K.tag(492, 864, '벽만 보인다', 'white', 52)
    if shot == 'D3':
        K.tag(492, 44, '한 칸 높이', 'yellow', 52); K.tag(492, 864, '생선 획득!' if v('have') else '지금!' if v('go') else '강아지는 못 봤다' if v('hid') and not v('turned') else '돌아선다', 'mint' if v('go') else 'white', 52)
        if not v('turned'): K.text(marks['dog'][0], marks['dog'][1] - 6, '?', 'white', 64, 7)
    if shot != 'D1' and not v('go'):
        for k, s, c in (('edog', '경비', 'red'), ('efish', '생선', 'yellow')):
            x, y, ok = marks[k]
            if k == 'efish' and abs(x - marks['edog'][0]) < 120: continue
            if ok and 60 < x < 924 and y > y0 + 80 and (sees or shot == 'D3') and (shot == 'D3' or v('cutdone')): K.tag(x, max(y0 + 96, y - 26), s, c, 38)
