"""Labels for 149: the full cartridge, the freed gap, 300 letters, the sealed creature, the room without a door and the pile of entries."""
import math
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 58)
    if shot == 'D1':
        b = v('bonk'); top('자리 없어요!' if b else '차곡차곡, 꽉!' if v('full') > 0.99 else '차곡차곡…', 'red' if b else 'yellow')
        for k, s, th in (('r0', '도구', 0.14), ('r1', '음악', 0.31), ('r2', '몬스터', 0.6), ('r3', '마을·지도', 0.95)):
            if v('full') >= th and not b: x, y = at(k); K.tag(x - 172, y, s, 'white', 42)
        if b: x, y = at('pip'); K.tag(min(x, 850), y - 10, '아얏!', 'white', 60)
    if shot == 'D2':
        g = v('gap'); top('빈칸 발견!' if g else '이 도구, 이제 필요 없지?', 'mint' if g else 'yellow'); x, y = at('tool'); K.tag(x, y - 8, '개발용 도구', 'white', 44)
        if g: x, y = at('gapc'); K.text(x, y, '!', 'mint', 84 + 10 * math.sin(t * 10), 8)
    if shot == 'D3':
        n = int(v('n')); top('꽉 찼다!' if n >= 300 else f'글자 {n}개', 'mint' if n >= 300 else 'yellow')
        if u > 0.10 and 'h0' in marks:
            x0, y1 = at('h0'); x1, y0 = at('h1'); x0 += 16; x1 -= 16; y0 += 10; y1 -= 10; cw, ch = (x1 - x0) / 20, (y1 - y0) / 15
            for i in range(n): K.text(x0 + (i % 20 + 0.5) * cw, y0 + (i // 20 + 0.5) * ch, AZ[(i * 7 + i // 26) % 26], ('mint', 'yellow', 'white')[i % 3], 34, 0)
        if n >= 300 and u > 0.72: K.tag(492, 846, '3MB 사진 한 장의 1만분의 1!', 'yellow', 50)
    if shot == 'D4':
        i = v('in'); top('쏙! 아무도 모르겠지?' if i else '여기 딱 좋은데?', 'mint' if i else 'yellow')
        if i: x, y = at('dev'); K.tag(min(x, 850), y, '쉿!', 'white', 62)
    if shot == 'D5':
        x, y = at('mid')
        if v('seal'): K.tag(x, y, '검사 끝! 손대지 마시오', 'red', 46)
        l, s = v('look'), v('safe'); top('들키면 큰일!' if l else '휴~ 안 들켰다' if s else '이제 고치면 안 돼요!', 'red' if l else 'mint' if s else 'yellow')
        if l: x, y = at('insp'); K.tag(min(x, 850), y, '응?', 'white', 64)
    if shot == 'D6':
        b, f = v('bugOn'), v('freed'); top('뿅! 나와 버렸다!' if f else '벌레가 아삭아삭!' if v('bite') else '앗, 버그다!' if b else '문이 없는 방?', 'mint' if f else 'red' if b else 'yellow')
        if not b:
            for k, s, c in (('h0', '문 있음', 'white'), ('h1', '문 있음', 'white'), ('h2', '문 없음!', 'red')): x, y = at(k); K.tag(x, y - 24, s, c, 46)
        elif not f: x, y = at('bug'); K.tag(max(x, 90), y - 14, '버그', 'red', 50)
        else: x, y = at('pip'); K.tag(x, y - 24, '안녕!', 'mint', 58)
    if shot == 'D7':
        n = int(v('land')); top(f'응모 약 {n * 200:,}명!' if n else '응모 시작!', 'yellow'); x, y = at('gift'); K.tag(x, y + 92, '선물 20마리', 'white', 48)
        if n >= 380: K.tag(560, 850, '약 3,900명 중 1명만 당첨!', 'red', 52)
def game(K, shot, t):
    if shot == 'G1' and 1.2 < t < 3.4: K.ring(745, 265, 125, 'red', 9); K.tag(745, 430, '뮤!', 'red', 60)
    if shot == 'P1' and 0.4 < t: K.box(82, 396, 352, 464, 'red', 8); K.tag(492, 812, '몰래 넣은 번호!', 'red', 56)
    if shot == 'G2' and 0.5 < t < 2.4: K.tag(660, 190, '환상의 포켓몬, 뮤!', 'yellow', 52)
