"""Labels for 115: every count is read from the running grid."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        free, diag = v('free') > 0.5, v('diag') > 0.5; bot(('옆 아래가 비었다' if diag else '아래가 비었다') if free else ('옆 아래도 막혔다' if diag else '아래가 막혔다'), 'mint' if free else 'red')
    if shot == 'D2':
        for k, s, c in (('l', '위에서부터', 'red'), ('r', '아래에서부터', 'mint')): x, y = m(k); K.tag(x, y, s, c, 38)
        a, b = round(v('fl')), round(v('fr')); bot(f"{int(v('pass'))}번째 훑기   {a}칸  /  {b}칸", 'white')
    if shot in ('D3', 'D4', 'D5'): bot(f"살피는 칸 {int(v('look')):,} / 27,000", 'mint' if v('look') > 0 else ('red' if shot == 'D4' else 'gold'), 42)
    if shot == 'D4' and v('dug') > 0.5: x, y = m('gap'); K.tag(x, y, '밑이 비었다', 'red', 40)
    if shot == 'D5' and v('woke') > 0.5 and t < 1.35: x, y = m('hit'); K.tag(x - 190, y + 74, '톡!', 'gold', 46)
def game(K, shot, t): pass
