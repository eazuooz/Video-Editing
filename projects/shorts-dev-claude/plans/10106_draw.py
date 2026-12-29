"""Labels for 10106. Door and cat sizes are those of the models in Ep10106.cs; the two doors of D4 are in centimetres."""
import math
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 852, '평범한 가게 문' if t < 2.35 else '커비한테는 대문!', 'white' if t < 2.35 else 'gold', 46)
    if shot == 'G2': K.tag(492, 852, '문이 크면 성도 커 보인다', 'gold', 46)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white', z=42: K.tag(492, 46, s, c, z); bot = lambda s, c='white': K.tag(492, 862, s, c, 42)
    if shot == 'D1':
        r = vals['r']; top(f'문 = 고양이 키의 {r:.1f}배', 'gold', 46); K.line(at('h0'), at('h1'), 'cyan', 4, (14, 10)); x, y = at('h1'); K.tag(852, y - 26, '고양이 키 그대로', 'cyan', 30); (x0, y0), (x1, y1) = at('d0'), at('d1'); K.arrow((x0, (y0 + y1) / 2), (x1, y1), 'yellow', 6, 18); K.arrow((x1, (y0 + y1) / 2), (x0, y0), 'yellow', 6, 18)
        if say == 'big': bot('고양이가 작아 보인다', 'gold')
        if say == 'small': bot('고양이가 거인 같다', 'gold')
        if say == 'bonk': bot('머리가 걸린다', 'red')
    if shot == 'D2':
        K.line(at('e0'), at('e1'), 'cyan', 4, (12, 9)); top({'walk': '고양이 키보다 높은 문', 'stuck': '어? 안 닿았는데 걸렸다', 'cap': '투명한 캡슐이 먼저 닿는다', 'raise': '문을 캡슐보다 높이면', 'pass': '통과!'}[say], {'stuck': 'red', 'cap': 'red', 'pass': 'mint'}.get(say, 'white'), 44); x, y = at('w'); K.tag(x, y, '벽', 'white', 34)
        if say in ('cap', 'raise'): x, y = at('cap'); K.arrow((x - 120, y - 92), (x - 6, y - 8), 'red' if say == 'cap' else 'mint', 6, 18); K.tag(x - 130, y - 116, '캡슐 콜라이더', 'red' if say == 'cap' else 'mint', 34)
        if say == 'cap': x, y = at('p'); K.ring(x, y, 24 + 5 * math.sin(t * 10), 'yellow', 6)
        bot('점선 = 고양이의 실제 키', 'cyan')
    if shot == 'D3':
        a, b, h = at('cm'), at('ct'), at('hit'); bl = say == 'block'; K.line(a, h if bl else b, 'red' if bl else 'mint', 6, None if bl else (16, 10))
        if bl: K.ring(h[0], h[1], 16, 'red', 6)
        K.box(-12, 442, 996, 466, 'navy', 0, 'navy'); K.tag(92, 36, '옆모습', 'white', 34); K.tag(108, 502, '게임 화면', 'white', 34)
        if bl: K.tag(492, 690, '벽에 가려 안 보인다', 'red', 48)
        if say == 'clear': K.tag(492, 872, '문을 높이면 다시 보인다', 'mint', 40)
    if shot == 'D4':
        K.line(at('l0'), at('l1'), 'grey', 4, (12, 9)); (x0, y0), (x1, y1) = at('a0'), at('a1'); K.arrow((x0, (y0 + y1) / 2), (x1, y1), 'white', 5, 16); K.arrow((x1, (y0 + y1) / 2), (x0, y0), 'white', 5, 16); (x0, y0), (x1, y1) = at('b0'), at('b1'); c = 'gold' if say == 'game' else 'grey'; K.arrow((x0, (y0 + y1) / 2), (x1, y1), c, 5, 16); K.arrow((x1, (y0 + y1) / 2), (x0, y0), c, 5, 16)
        x, y = at('ra'); K.tag(x, y - 46, '현실 문', 'white', 36); K.tag(x, y, '약 203cm', 'white', 40); x, y = at('ga'); K.tag(x, y - 46, '언리얼 게임 문' if say == 'game' else '게임 문은?', c if say == 'game' else 'white', 36)
        if say == 'game' and vals['cm'] > 219: K.tag(x, y, f"약 {vals['cm']:.0f}cm", 'gold', 40)
        x, y = at('m'); K.tag(x, y - 26, '사람 180cm', 'cyan', 28); K.tag(492, 878, '레벨 디자인 안내서에 나온 치수', 'white', 30)
