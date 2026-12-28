"""Per-paragraph picture plan: PLAN[scene id] = one entry per narration paragraph.

clips  what is on screen, in order. `to` = the word at which the next clip starts (otherwise relative shares).
         G(name, at)     an independent recording of the game / the game's own store trailer, from `at` seconds
                         (at=None goes on where that recording was last left; hit=(source second, word) places a
                         moment of the recording on a spoken word; crop = magnified part of the picture)
         M(name, text)   our own page recording, parked on the quoted sentence (highlight drawn on the real text)
         Rt(name, at)    our own page recording from `at` seconds
         U(shot, **p)    our own Unity demonstration; parameters given as words become the second they are spoken
over   explanation layers; `cue` is a word of the caption (the layer appears when it is spoken)
         or seconds after the paragraph starts; `end` likewise; `until=n` keeps it n paragraphs longer
chip   topic chip title from this paragraph on for pages and demos (game clips carry the game's own name)
Every number and quotation on a card is taken from the sources listed in sources/SOURCES.md.
"""
T, B, N = 'title', True, False
ZT = '1528:860:0:120'   # Tears of the Kingdom: leaves out the recorder's face camera
def G(name, at=None, share=1, to=None, hit=None, crop=None, chip='auto'): return {'src': 'G:' + name, 'at': at, 'share': share, 'to': to, 'hit': hit, 'crop': crop, 'chip': chip}
def M(name, text, share=1, to=None, chip='topic'): return {'src': 'R:' + name, 'mark': text, 'share': share, 'to': to, 'chip': chip}
def Rt(name, at, share=1, to=None, chip='topic'): return {'src': 'R:' + name, 'at': at, 'share': share, 'to': to, 'chip': chip}
def U(shot, share=1, to=None, chip='직접 만든 데모', **p): return {'src': 'U:' + shot, 'p': p, 'share': share, 'to': to, 'chip': chip}
def num(big, caption, cue, y=170, x='right', note=None, until=0, color='yellow', end=None): return {'fn': 'number_card', 'a': [big, caption, x, y], 'k': {'note': note, 'color': color}, 'cue': cue, 'until': until, 'end': end}
def quote(ko, who, cue=0.6, y=560, until=0, x='center', end=None, max_width=1320): return {'fn': 'quote_card', 'a': [ko, who, y], 'k': {'x': x, 'max_width': max_width}, 'cue': cue, 'until': until, 'end': end}
def card(lines, cue, x='center', y=560, until=0, accent='yellow', max_width=980, end=None): return {'fn': 'text_card', 'a': [lines, x, y], 'k': {'accent': accent, 'max_width': max_width}, 'cue': cue, 'until': until, 'end': end}
def question(lines, cue=0.3, y=340, end=None): return {'fn': 'question_card', 'a': [lines, y], 'k': {}, 'cue': cue, 'until': 0, 'end': end}
def head(text, cue=0.3, y=160, x='center', until=0, end=None): return {'fn': 'heading', 'a': [text, x, y], 'k': {}, 'cue': cue, 'until': until, 'end': end}
def items(rows, x=370, y=250, width=1180, until=0, color='yellow', start=1): return {'fn': 'LIST', 'rows': rows, 'x': x, 'y': y, 'width': width, 'until': until, 'color': color, 'start': start}
def columns(left, right, y=250, until=0): return {'fn': 'COLUMNS', 'left': left, 'right': right, 'y': y, 'until': until}
def row(cells, y=520, until=0, gap=36): return {'fn': 'ROW', 'cells': cells, 'y': y, 'until': until, 'gap': gap}
def bars(rows, cue, y=500, title=None, until=0, end=None): return {'fn': 'bars', 'a': [rows, 'center', y], 'k': {'title': title}, 'cue': cue, 'until': until, 'end': end}
def dim(cue=0.0, until=0, strength=0.5, end=None): return {'fn': 'dim', 'a': [], 'k': {'strength': strength}, 'cue': cue, 'until': until, 'end': end}
def label(top, main, color='ink', size=40): return [(top, 26, 'muted', N), (main, size, color, B)]
def era(name, title, lines, i, cue, until=0, color='yellow', end=None): return {'fn': 'icon_card', 'a': [name, title, lines, 90 + i * 440, 190], 'k': {'w': 420, 'color': color}, 'cue': cue, 'until': until, 'end': end}
def node(name, title, x, y, cue, end=None, until=0, **k): return {'fn': 'node', 'a': [name, title, x, y], 'k': k, 'cue': cue, 'until': until, 'end': end}
def arrow(x0, y0, x1, y1, cue, end=None, until=0, **k): return {'fn': 'arrow', 'a': [x0, y0, x1, y1], 'k': k, 'cue': cue, 'until': until, 'end': end}
def ring(cx, cy, rx, ry, cue, end=None, text=None, **k): return {'fn': 'ring', 'a': [cx, cy, rx, ry], 'k': dict(k, text=text), 'cue': cue, 'until': 0, 'end': end}
def stamp(name, text, x, y, cue, until=0, end=None, color='red'): return {'fn': 'stamp', 'a': [name, text, x, y], 'k': {'color': color}, 'cue': cue, 'until': until, 'end': end}
def ask(text, cue, end=None): return card(label('AI에게 부탁', text, 'teal', 40), cue, x=640, y=700, accent='teal', end=end)
QUESTION = ['같은 AI인데', '누구에게는 위기, 누구에게는 축복?']

PLAN = {
'01': [
    {'clips': [G('slotbound', hit=(7.4, '슬롯머신을'), to='몰려오는'), G('slotbound', 26.4)]},
    {'clips': [G('slotbound', 17.0, to='매출은'), Rt('inven', 0.4, to='그런데'), G('slotbound', None, to='컴퓨터공학과에'), M('inven', '영국에서 컴퓨터공학과에', to='코드는'), M('inven', '코드는 사실상')], 'chip': '슬롯바운드 개발자 인터뷰',
     'over': [num('20만 장', '출시 일주일 판매량', '20만 장', x=96, y=560, end='그런데'), num('약 18억 원', '출시 일주일 매출', '18억 원', x='right', y=560, end='그런데'),
              card(label('이 게임을 만든 사람', '코딩을 할 줄 모르는 1인 개발자', size=44), '코딩을', y=700, end='컴퓨터공학과에'),
              card(label('개발 경험', '없음 · 이 게임이 첫 작품', size=40), '게임 개발 경험', y=640, end='코드는'),
              card(label('코드를 쓴 쪽', '사실상 전부 AI', 'teal', 44), '코드는', y=640)]},
    {'clips': [Rt('techexpress', 0.3, to='같은 AI인데'), G('slotbound', 31.2, chip=None)], 'chip': '신입 개발자 자리',
     'over': [card(label('같은 시기 회사에서는', '신입 개발자 자리가 빠르게 감소', 'red', 42), '신입', y=640, accent='red', end='같은 AI인데'), dim('같은 AI인데', strength=0.45), question(QUESTION, '같은 AI인데')]},
    {'clips': [G('slotbound', 41.0, to='먼저'), G('aoe2', 412.5, to='다음으로', crop='1280:720:400:80'), G('totk', 535.0, to='마지막으로', crop=ZT), G('splatoon3', 34.0)],
     'over': [card([('오타쿠', 56, T, B), ('누가 시키지 않아도 한 가지를 끝까지 파고드는 사람', 36, 'ink', B)], '오타쿠', y=560, max_width=1200, end='먼저'),
              items([('시대가 원하는 사람은 어떻게 바뀌었나', '먼저', None), ('AI가 축복인 사람들의 공통점', '다음으로', None), ('나만의 일을 찾는 방법, MMF', '마지막으로', None)], x=96, y=250, width=920)]},
],
'02': [
    {'clips': [G('aoe2', 191.4, crop='1280:720:440:160')],
     'over': [card([('에이지 오브 엠파이어 2', 44, T, B), ('작은 마을에서 시작해 시대를 올리는 전략 게임', 32, 'ink', B)], '작은', x='right', y=56, end='첫 시대'),
              card(label('첫 시대', '암흑 시대: 손으로 하는 일이 전부', size=38), '암흑 시대', x='right', y=56), ring(790, 500, 260, 170, '양을', end='손이', text='마을 회관: 여기서 주민을 뽑음')]},
    {'clips': [G('aoe2', hit=(366.7, '한꺼번에'), crop='1280:720:400:80', to='잘하던'), G('aoe2-compare', 1.6, chip=None)],
     'over': [card(label('봉건 시대가 되는 순간', '건물이 한꺼번에 바뀜', size=40), '한꺼번에', x='right', y=56, end='새 건물과'), card(label('새로 열린 것', '새 건물 · 새 병사', 'green', 40), '새 건물과', x='right', y=56, accent='green', end='잘하던'),
              card([('암흑 시대', 40, T, B), ('이기는 조건: 양을 잘 잡기', 32, 'ink', B)], '잘하던', x=190, y=60), card([('봉건 시대', 40, 'teal', B), ('이기는 조건: 새로 열린 것 쓰기', 32, 'ink', B)], '이기는', x=1150, y=60, accent='teal')]},
    {'clips': [G('aoe2', 339.5, chip=None)],
     'over': [dim(0.0, until=1, strength=0.55), head('시대마다 달랐던 “원하는 사람”', 0.4, y=70, until=1),
              era('axe', '원시 시대', ['힘센 사람'], 0, '원시', until=1), era('clock', '산업화 시대', ['시간 엄수 · 매뉴얼'], 1, '산업화', until=1), era('exam', '정보화 시대', ['암기 · 빠른 정답'], 2, '정보화', until=1)]},
    {'clips': [G('aoe2', 296.3, chip=None, share=14.2), G('aoe2', 311.3, chip=None, share=3.4)],
     'over': [card(label('학교와 부모님의 조언', '“시키는 대로 성실하게, 정답을 정확하게”', size=40), '시키는', x=90, y=640, max_width=1300, end='그런데'),
              era('chip', 'AI 시대', ['매뉴얼 · 정답은', 'AI가 훨씬 빠름'], 3, 'AI가', color='teal'), card(label('그래서', '평생 통하던 조언이 힘을 잃음', 'red', 40), '평생', y=640, accent='red')]},
],
'03': [
    {'chip': '스탠퍼드 AI 인덱스 2026', 'clips': [Rt('hai', 4.85, to='스탠퍼드'), M('hai', 'Employment among')],
     'over': [row([{'fn': 'number_card', 'a': ['약 -20%', '22~25살 개발자 고용'], 'k': {'note': '2024년 이후 · 미국 급여 자료', 'color': 'red'}, 'cue': '20%'},
                   {'fn': 'number_card', 'a': ['증가', '나이가 더 많은 개발자'], 'k': {'note': '같은 기간', 'color': 'green'}, 'cue': '오히려'}], y=560)]},
    {'chip': '신입 채용 조사', 'clips': [M('signalfire', 'down ~76%', to='세일즈포스는'), M('techexpress', 'Salesforce did not', chip='세일즈포스 채용 기사')],
     'over': [num('-76%', '초기 스타트업의 신입 채용', '76%', y=560, x='center', note='2019년과 비교 · 시그널파이어 조사', color='red', end='세일즈포스는'),
              num('0명', '세일즈포스가 새로 뽑은 개발자', '한 명도', y=560, x='right', note='2026년 1월에 끝난 회계 연도', color='red')]},
    {'clips': [G('factorio-hand', 141.0, crop='1280:720:400:200', to='화로에'), G('factorio-hand', 346.2, crop='1280:720:400:200')],
     'over': [card([('팩토리오', 44, T, B), ('낯선 행성에 떨어져 공장을 짓는 게임', 32, 'ink', B)], '낯선', x='right', y=56, end='처음에는'),
              card(label('1단계', '내 손으로 캐고, 내 손으로 넣기', size=40), '처음에는', x='right', y=56), ring(885, 465, 110, 100, '돌도', end='화로에', text='돌을 직접 캐는 중')]},
    {'clips': [G('factorio-hand', hit=(465.4, '놓는'), crop='1280:720:400:200', to='나르는'), G('factorio-mega', 99.5, to='그다음부터'), G('factorio-mega', 270.0)],
     'over': [card(label('2단계', '캐는 일은 채굴기가', size=40), '캐는', x='right', y=56, end='나르는'), ring(555, 390, 120, 115, '캐는', end='나르는', text='채굴기'), card(label('3단계', '나르고 넣는 일도 기계가', size=40), '나르는', x='right', y=56, end='그다음부터'),
              card([('공장의 크기를 정하는 것', 28, 'muted', N), ('손의 개수  →  무엇을 어디에 놓을지 정하는 사람', 42, 'teal', B)], '무엇을', y=700, max_width=1300, accent='teal')]},
    {'clips': [G('pikmin4', 209.0, chip=None, to='피크민에서'), G('pikmin4', hit=(246.0, '허물고'), to='시킨'), G('pikmin4', 256.4, chip=None)],
     'over': [dim(0.2, strength=0.8, end='피크민에서'), head('회사에서 일을 시키는 구조', 0.4, y=60, end='피크민에서'),
              node('person', '시니어', 420, 280, '예전에는', end='피크민에서'), arrow(540, 270, 900, 270, '나눠', end='피크민에서', text='예전: 일을 나눠 맡김'), node('person', '주니어', 1180, 280, '주니어에게', end='피크민에서', count=3, size=100, color='muted'),
              node('person', '시니어', 420, 620, '이제는', end='피크민에서'), arrow(540, 610, 1000, 610, '그 일을', end='피크민에서', color='teal', text='지금: 바로 시킴'), node('chip', 'AI', 1180, 620, 'AI에게', end='피크민에서', color='teal', size=140),
              card(label('피크민 4', '대장 한 명이 여러 손을 직접 지휘', size=40), '대장', x='right', y=170, end='시킨'), ring(955, 610, 75, 105, '한 명이', end='짐을', text='대장'), dim('시킨', strength=0.45), card(label('가장 먼저 빈 자리', '시킨 일을 그대로 해 오던 자리', 'red', 46), '시킨', y=420, accent='red', max_width=1200)]},
    {'chip': '세일즈포스의 발표 · 2026년 4월', 'clips': [M('fortune', 'hiring 1,000', to='사라지는'), G('pikmin4', 94.0, chip=None)],
     'over': [num('1,000명', 'AI 에이전트를 만들 신입 · 인턴', '1,000명', y=560, x='center', color='green', end='사라지는'), dim('사라지는', strength=0.55),
              columns(('사라지는 자리', ['지시를 기다리는 자리'], '지시를', 'red'), ('새로 생기는 자리', ['AI에게 일을 시키는 자리'], '새로', 'green'), y=360)]},
],
'04': [
    {'chip': '슬롯바운드 개발자 인터뷰', 'clips': [G('factorio-mega', None, to='다시', chip=None), G('slotbound', 38.42, to='김민'), M('inven', 'wasd로 움직이는', to='정말'), U('SquareToGame:one', appear='네모 하나가')],
     'over': [dim(0.1, strength=0.5, end='다시'), question(['AI에게 일을 잘 시키는 사람은', '어떤 사람일까?'], 0.3, end='다시'), card(label('첫 부탁', '키보드로 움직이는 네모가 있는 게임', 'teal', 44), '키보드로', y=640, accent='teal', end='정말'), card(label('결과', '네모 하나', size=44), '네모 하나가', y=700)]},
    {'clips': [U('SquareToGame:grow', to='한 번', t2='벽을', t3='적을', t4='때리는', t5='그림을', t6='해 보고'), U('SquareToGame:split', split=1, warm=600, t2=-3, t3=-3, t4=-3, t5=-3, t6=-3)],
     'over': [ask('벽을 세워 줘', '벽을', end='적을'), ask('적을 붙여 줘', '적을', end='때리는'), ask('때리는 맛을 넣어 줘', '때리는', end='그림을'), ask('그림을 입혀 줘', '그림을', end='해 보고'),
              row([{'fn': 'text_card', 'a': [[('해 보기', 44, 'ink', B)]], 'k': {}, 'cue': '해 보고', 'end': '한 번'}, {'fn': 'text_card', 'a': [[('→ 고치기', 44, 'ink', B)]], 'k': {}, 'cue': '고치고', 'end': '한 번'}, {'fn': 'text_card', 'a': [[('→ 다시 시키기', 44, 'teal', B)]], 'k': {'accent': 'teal'}, 'cue': '다시', 'end': '한 번'}], y=740),
              card(label('한 번 시키고 멈추면', '네모', size=44), '멈추면', x=300, y=700), card(label('계속 욕심을 내면', '게임', 'teal', 44), '계속', x=1290, y=700, accent='teal')]},
    {'clips': [Rt('playforum', 0.4, to='졸리면'), M('inven', '졸리면 자고', to='억지로'), U('SquareToGame:late', t2=-3, t3=-3, t4=-3, t5=-3, t6=-3, warm=900)],
     'over': [{'fn': 'timeline', 'a': [[[0, '2025년 10월', '개발 시작'], [0.615, '8개월쯤', '무료 체험판'], [1, '13개월', '출시']], 'center', 620, 1240], 'k': {'title': '슬롯바운드가 나오기까지'}, 'cue': 0.6, 'until': 0, 'end': '졸리면'},
              dim('억지로', strength=0.4), columns(('억지로 배우는 사람', ['시킬 일이 떨어지면 멈춤'], '억지로', 'red'), ('만들고 싶어서 못 견디는 사람', ['고칠 것이 계속 보임'], '만들고', 'green'), y=360)]},
    {'chip': '이음오피스', 'clips': [Rt('ieumstory', 0.4, to='컴퓨터를'), M('ieumstory', '코딩 강의를', to='처음'), M('ieumstory', '최종 목표로', to='지금까지'), Rt('ieum', 9.4)],
     'over': [card(label('만든 사람', '현직 국어 교사 · 전공자 아님', size=42), '박준일', y=640, end='처음'), num('3,000', '처음 목표로 잡은 내려받기', '3,000', x=96, y=560), num('16만+', '지금까지 내려받은 횟수', '16만', x='right', y=560, note='공식 누리집 숫자 161,474 · 2026년 12월 29일', color='green')]},
    {'clips': [G('totk', 463.2, crop=ZT, to='많은'), G('totk', 526.6, crop=ZT)],
     'over': [card([('젤다의 전설 티어스 오브 더 킹덤', 40, T, B), ('부품을 붙여 탈것과 기계를 만드는 게임', 32, 'ink', B)], '젤다의', x='right', y=56, end='모두가'),
              card(label('조건', '모두가 똑같은 부품을 받음', size=42), '모두가', x='right', y=56, end='많은'), card(label('많은 사람은', '길을 건널 탈것 하나로 끝', size=42), '길을', x='right', y=56)]},
    {'clips': [G('totk', 616.0, crop=ZT, to='각도를'), G('totk', 647.2, crop=ZT, to='받침'), G('totk', 657.0, crop=ZT, to='스스로'), G('totk', 742.6, crop=ZT)],
     'over': [card(label('만들고 싶은 게 있는 사람은', '거기서 멈추지 않음', 'teal', 42), '멈추지', x='right', y=56, accent='teal', end='광선'), card(label('1', '광선 부품을 줄지어 붙이기', size=40), '광선', x='right', y=56, end='각도를'), card(label('2', '각도 돌려 맞추기', size=40), '각도를', x='right', y=56, end='받침'), card(label('3', '받침 위에 세우기', size=40), '받침', x='right', y=56, end='스스로'),
              card(label('완성', '스스로 겨누고 쏘는 포탑', 'teal', 42), '스스로', x='right', y=56, accent='teal', end='부품이'), card(label('달라진 것', '부품이 아니라 머릿속의 그림', size=42), '머릿속에', y=680)]},
    {'chip': '앤트로픽 경제 지표 보고서', 'clips': [M('anthropic', 'High tenure', to='성공한'), M('anthropic', 'long-tenure', to='AI의'), G('totk', 751.3, crop=ZT, chip=None)],
     'over': [card(label('6개월 넘게 쓴 사람', '주고받으며 고치는 경우가 많음', size=42), '주고받으며', y=640, end='성공한'), num('약 +5%포인트', '성공한 대화의 비율', '5%포인트', y=560, x='center', note='6개월 넘게 쓴 사용자 · 성공 여부는 Claude가 판정한 값', color='green', end='AI의'),
              dim('AI의', strength=0.4), card(label('AI의 한계를 끌어내는 사람', '사용법을 외운 사람  <  끝까지 붙잡고 있는 사람', 'teal', 44), '사용법을', y=440, accent='teal', max_width=1300)]},
],
'05': [
    {'clips': [G('aoe2', 274.5, crop='1280:720:440:160', chip=None, to='방금'), G('aoe2', 321.5, crop='1280:720:440:160')],
     'over': [dim(0.2, strength=0.5, end='방금'), question(['“나는 그렇게까지 좋아하는 일이 없는데?”'], '나는', y=300, end='AI가'),
              num('2~3년', 'AI가 실무에 본격적으로 쓰인 기간', '2~3년', x='center', y=280, end='방금'), card(label('예전의 정답', '고수가 짜 둔 순서를 그대로 외우기', size=42), '고수가', x='right', y=56, end='학교와'), card(label('예전의 정답', '학교와 회사의 매뉴얼대로 살기', size=42), '학교와', x='right', y=56)]},
    {'chip': '유튜브의 시작', 'clips': [G('splatoon3', 73.5, chip=None, to='유튜브도'), M('tubefilter', 'was meant to')],
     'over': [dim(0.0, strength=0.6, end='유튜브도'), card([('PMF · Product Market Fit', 50, T, B), ('시장이 원하는 제품이 될 때까지 고치는 방법', 34, 'ink', B)], 'PMF', y=130, max_width=1300, end='유튜브도'),
              row([{'fn': 'text_card', 'a': [[('내놓기', 46, 'ink', B)]], 'k': {}, 'cue': '내놓고', 'end': '유튜브도'}, {'fn': 'text_card', 'a': [[('→ 반응 보기', 46, 'ink', B)]], 'k': {}, 'cue': '반응을', 'end': '유튜브도'}, {'fn': 'text_card', 'a': [[('→ 방향 바꾸기', 46, 'teal', B)]], 'k': {'accent': 'teal'}, 'cue': '방향을', 'end': '유튜브도'}], y=420),
              row([{'fn': 'text_card', 'a': [label('처음', '데이트 상대를 찾는 영상 사이트', size=40)], 'k': {}, 'cue': '데이트'}, {'fn': 'text_card', 'a': [label('방향을 바꾼 뒤', '무슨 영상이든 올리는 곳', 'teal', 40)], 'k': {'accent': 'teal'}, 'cue': '무슨'}], y=640)]},
    {'chip': '스플래툰 개발진 인터뷰', 'clips': [G('splatoon3', 26.0, to='개발팀은'), M('iwata0', 'We had at least', to='그중'), M('iwata0', 'There was a white', to='잉크를'), U('TofuTurf:turf', warm=240, chip='직접 만든 재현')],
     'over': [num('약 70개', '6개월 동안 낸 아이디어', '70개', x='right', y=560, end='그중'), card(label('그중 하나', '두부처럼 생긴 흰 블록과 검은 블록', size=44), '두부처럼', y=640, end='잉크를')]},
    {'chip': '스플래툰 개발진 인터뷰', 'clips': [M('iwata1', 'I think having', to='두부는'), G('splatoon3', 473.0)],
     'over': [card(label('뽑힌 이유', '기획서가 아니라, 직접 해 볼 수 있는 시제품', 'teal', 42), '직접', y=640, accent='teal', max_width=1200, end='두부는'), card(label('그대로 남은 규칙', '땅을 칠해서 이기기', 'teal', 42), '땅을', y=700, accent='teal')]},
    {'clips': [G('splatoon3', 105.0, chip=None)],
     'over': [dim(0.0, strength=0.6), card([('MMF · Me Market Fit', 50, T, B), ('Product(제품) 자리에 Me(나)를 넣은 말 · 내 안의 반응을 확인하기', 32, 'ink', B)], 'MMF', y=60, max_width=1400),
              {'fn': 'icon_card', 'a': ['puzzle', '맞나?', ['이 일이 나한테 맞나'], 200, 300], 'k': {'w': 480, 'color': 'yellow'}, 'cue': '이 일이', 'until': 0, 'end': None}, {'fn': 'icon_card', 'a': ['star', '잘하나?', ['내가 잘하나'], 720, 300], 'k': {'w': 480, 'color': 'teal'}, 'cue': '내가', 'until': 0, 'end': None}, {'fn': 'icon_card', 'a': ['heart', '좋아하나?', ['계속 하고 싶나'], 1240, 300], 'k': {'w': 480, 'color': 'red'}, 'cue': '좋아하나', 'until': 0, 'end': None}]},
],
'06': [
    {'clips': [G('mhw-hammer', 2.6)], 'over': [num('14가지', '고를 수 있는 무기 종류', '14가지', y=170, x='right')]},
    {'clips': [G('mhw-hammer', 29.6, to='태도는', chip='몬스터 헌터: 월드 · 해머'), G('mhw-longsword', 19.4, to='헤비보우건은', chip='몬스터 헌터: 월드 · 태도'), G('mhw-bowgun', 1.0, to='같은', chip='몬스터 헌터: 월드 · 헤비보우건'), G('mhw-longsword', 3.0, to='한 판씩', chip='몬스터 헌터: 월드 · 태도'), G('mhw-bowgun', 11.0, chip='몬스터 헌터: 월드 · 헤비보우건')],
     'over': [card(label('해머', '바짝 붙어 머리 노리기', size=42), '해머는', x='right', y=170, end='태도는'), card(label('태도', '간격을 재며 길게 베기', size=42), '태도는', x='right', y=170, end='헤비보우건은'), card(label('헤비보우건', '거리를 두고 쏘기', size=42), '헤비보우건은', x='right', y=170, end='같은'), card(label('알아내는 방법', '한 판씩 직접 들고 나가기', 'teal', 44), '직접', y=680, accent='teal')]},
    {'chip': '이음오피스 선생님의 GitHub', 'clips': [Rt('github', 0.4, to='그렇게'), Rt('ieum', 0.4, chip='이음오피스')],
     'over': [num('70개 이상', '공개 저장소', '70개', x='right', y=560, note='다른 사람의 원본을 가져와 고친 것 포함', end='그렇게'), num('16만+', '내려받은 횟수', '16만', x='right', y=560, color='green')]},
    {'clips': [G('polybridge', hit=(314.7, '무너집니다'), to='그런데'), G('polybridge', 353.4, to='약한'), G('polybridge', 412.0, to='그렇게'), G('polybridge', hit=(431.5, '건너가요'))],
     'over': [stamp('x', '첫 시도', 300, 780, '무너집니다'), stamp('x', '다음 시도', 640, 780, '잃는'), card(label('고치기', '약한 곳에 뼈대 더하기', size=42), '뼈대를', x='right', y=170, end='그렇게'), stamp('o', '성공', 980, 780, '건너가요', color='green')]},
    {'chip': '주말에 해 보는 작은 게임들', 'clips': [U('WeekendGames:three', start='하나,', art='둘,', chip='주말 크기의 작은 게임 셋 · 직접 만든 데모')],
     'over': [card([('한 번 해 보는 값', 28, 'muted', N), ('예전 몇 달  →  이제 주말', 48, 'teal', B)], '몇 달을', x='right', y=40, accent='teal', end='하나,'),
              card(label('하나', '주말에 끝낼 작은 것 고르기', size=36), '하나,', x=60, y=148, max_width=620), card(label('둘', 'AI와 돌아가는 데까지', size=36), '둘,', x=690, y=148, max_width=620), card(label('셋', '맞나 · 잘하나 · 좋아하나', size=36), '셋,', x=1290, y=148, max_width=620),
              stamp('x', '아니다', 339, 760, '아니라면'), stamp('x', '아니다', 960, 760, '미련'), stamp('o', '이거다', 1581, 760, '다음', color='green')]},
    {'clips': [G('factorio-mega', 19.2, to='딱'), G('totk', 712.0, crop=ZT)],
     'over': [card(label('하나를 찾았다면', '조금 더 크게 만들기', size=44), '조금', y=700, end='딱'), card(label('딱 맞는 하나를 찾으면', '누가 시키지 않아도 한계까지', 'teal', 44), '누가', y=700, accent='teal')]},
],
'07': [
    {'clips': [G('splatoon3', 146.0, chip=None)], 'over': [dim(0.0, strength=0.5), question(QUESTION, 0.3)]},
    {'clips': [G('aoe2', 378.4, crop='1280:720:400:80')], 'over': [dim(0.0, until=2, strength=0.42), head('오늘 확인한 것 세 가지', 0.2, y=170, until=2), items([('이기는 조건이 바뀌었다', '첫째', '지시대로만 하는 자리는 AI가 가져가는 중')], y=290, until=2)]},
    {'clips': [G('slotbound', 48.05, chip=None, share=1), G('factorio-mega', 281.2, chip=None, share=3)], 'over': [items([('압도적인 결과는 끝까지 몰아붙이는 오타쿠에게서', '둘째', '만들고 싶은 게 있으니까 AI를 한계까지 쓴다')], y=450, until=1, start=2)]},
    {'clips': [G('polybridge', 420.0, chip=None)], 'over': [items([('그 하나는 작고 빠르게 많이 해 보며 찾는다', '셋째', 'MMF: 맞나 · 잘하나 · 좋아하나')], y=610, start=3)]},
    {'clips': [U('SquareToGame:close', chip='직접 만든 데모', appear=0.2, t2=3.4, t3=4.6, t4=5.6, t5=7.0, t6=8.2)],
     'over': [card(label('이번 주말', '만들어 보고 싶은 것 하나 정하기', 'teal', 46), '이번', y=640, accent='teal', max_width=1200, end='여러분이'), question(['누가 시키지 않아도', '자꾸 하게 되는 일은 무엇인가요?'], '여러분이', y=300)]},
],
}
