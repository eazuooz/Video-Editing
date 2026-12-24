"""Labels for 128: every position, speed, turn count and contact count comes from the scene's own model (each walker picks the velocity closest to its wish that stays clear of the others for tau seconds, taking a share k of the needed change); nothing here is a measured game value or Unity's NavMesh Agent running. Marks on the game shots are editorial guides read off the footage by eye."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot in ('D1', 'D2'):
        ax, ay = m('mA'); bx, by = m('mB'); one = shot == 'D1'
        top('둘 다 필요한 만큼을 전부 비키면' if one else '필요한 만큼을 절반씩')
        if v('met') < 1:
            if one:
                s, c = ('비킨다', 'red') if v('dod') else ('똑바로', 'white')
            else: s, c = ('절반', 'mint') if v('dod') else ('똑바로', 'white')
            K.tag(ax, ay - 34, s, c, 34); K.tag(bx, by - 34, s, c, 34)
        K.tag(492, 792, f"크게 방향을 튼 횟수 {int(v('turns'))}번", 'red' if one else 'mint', 42)
        K.tag(492, 852, '노랑 사람 기준 · 1초에 네 번 판단 (우리 모형)' if one else '붉은 선 = 전부 비켰을 때의 자국', 'white', 28)
    if shot == 'D3':
        top('코앞만 보기 vs 몇 초 앞 보기')
        K.tag(492, 126, f"0.3초 앞만 본다 · 지금 초속 {v('sa'):.1f} m", 'red' if v('sa') < 1.3 else 'white', 34)
        K.tag(492, 420, f"2.5초 앞을 본다 · 지금 초속 {v('sb'):.1f} m", 'mint', 34)
        if u > 0.62: K.tag(492, 836, f"가장 느려졌을 때  {v('ma'):.1f}  vs  {v('mb'):.1f}", 'gold', 38)
        else: K.tag(492, 836, '바닥의 띠 = 미리 보는 거리 (우리 모형)', 'white', 28)
    if shot == 'D4':
        top('모두 같은 약속만 지킨다')
        K.tag(280, 836, f"건너편에 도착 {int(v('arr'))} / 24", 'gold', 36); K.tag(724, 836, f"부딪친 횟수 {int(v('hits'))}", 'mint', 36)
    if shot == 'D5':
        top('유니티 길찾기도 쓰는 방법 (RVO)', 'yellow', 42)
        K.tag(492, 110, '반대로 걷는 두 무리 · 우리 모형', 'white', 30)
        K.tag(492, 784, f"엇갈려 지나간 사람 {int(v('arr'))} / 16  ·  부딪친 횟수 {int(v('hits'))}", 'mint', 34)
        K.tag(492, 846, '플래닛 주 2가 쓰는 방식은 공개되지 않음', 'red', 32)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 836, '오가는 사람들로 붐비는 길', 'gold', 36)
    if shot == 'P1': K.tag(492, 836, '누가 비켜야 할까?', 'gold', 38)
    if shot == 'G2': K.tag(492, 836, '북적여도 계속 흐르는 길', 'white', 34)
