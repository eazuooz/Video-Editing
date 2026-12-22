"""Per-paragraph picture plan: PLAN[scene id] = one entry per narration paragraph.

clips  what is on screen, in order, with relative shares of the paragraph's time
         Oc(name, at)   OpenAI's published demo video / the game's official trailer from `at` seconds
                        (at=None continues where that clip was last left)
         M(name, text)  our own page recording, parked on the quoted sentence (drawn-over highlight)
         Rt(name, at)   our own page recording from `at` seconds
over   explanation layers; `cue` is a word of the caption (the layer appears when it is spoken)
         or seconds after the paragraph starts; `end` likewise; `until=n` keeps it n paragraphs longer
chip   topic chip title from this paragraph on (None clears it); `define` = three-line definition
       card shown first in the chip's place.
Every number and quotation on a card is taken from the sources listed in sources/SOURCES.md.
"""
T, B, N = 'title', True, False
def Oc(name, at, share=1): return {'src': 'O:' + name, 'at': at, 'share': share}
def M(name, text, share=1): return {'src': 'R:' + name, 'mark': text, 'share': share}
def Rt(name, at, share=1): return {'src': 'R:' + name, 'at': at, 'share': share}
def num(big, caption, cue, y=170, x='right', note=None, until=0, color='yellow', end=None): return {'fn': 'number_card', 'a': [big, caption, x, y], 'k': {'note': note, 'color': color}, 'cue': cue, 'until': until, 'end': end}
def quote(ko, who, cue=0.6, y=560, until=0, x='center', end=None, max_width=1320): return {'fn': 'quote_card', 'a': [ko, who, y], 'k': {'x': x, 'max_width': max_width}, 'cue': cue, 'until': until, 'end': end}
def card(lines, cue, x='center', y=560, until=0, accent='yellow', max_width=980, end=None): return {'fn': 'text_card', 'a': [lines, x, y], 'k': {'accent': accent, 'max_width': max_width}, 'cue': cue, 'until': until, 'end': end}
def question(lines, cue=0.3, y=340): return {'fn': 'question_card', 'a': [lines, y], 'k': {}, 'cue': cue, 'until': 0, 'end': None}
def head(text, cue=0.3, y=160, x='center', until=0): return {'fn': 'heading', 'a': [text, x, y], 'k': {}, 'cue': cue, 'until': until, 'end': None}
def items(rows, x=370, y=250, width=1180, until=0, color='yellow', start=1): return {'fn': 'LIST', 'rows': rows, 'x': x, 'y': y, 'width': width, 'until': until, 'color': color, 'start': start}
def columns(left, right, y=250, until=0): return {'fn': 'COLUMNS', 'left': left, 'right': right, 'y': y, 'until': until}
def row(cells, y=520, until=0, gap=36): return {'fn': 'ROW', 'cells': cells, 'y': y, 'until': until, 'gap': gap}
def bars(rows, cue, y=500, title=None, until=0): return {'fn': 'bars', 'a': [rows, 'center', y], 'k': {'title': title}, 'cue': cue, 'until': until, 'end': None}
def dim(cue=0.0, until=0, strength=0.5): return {'fn': 'dim', 'a': [], 'k': {'strength': strength}, 'cue': cue, 'until': until, 'end': None}
def label(top, main, color='ink', size=40): return [(top, 26, 'muted', N), (main, size, color, B)]
QUESTION = ['AI가 게임을 통째로 만든다?', '5년 걸린 게임을 20분에 가져간다?']

PLAN = {
'01': [
    {'chip': 'CRITTERZ · GPT-Ada 데모', 'clips': [Oc('critterz-gameplay', 33.5)]},
    {'clips': [Oc('critterz-gameplay', None, 2), Oc('bite-size-town', 20, 1)],
     'over': [card(label('모델이 만든 것', '캐릭터 · 애니메이션 · 지형 · 퀘스트', 'teal', 36), 0.7, x=56, y=170, end='약 2주'),
              num('약 2주', '게임 프로토타입 두 편을 만든 기간', '약 2주', y=170, x=56, note='OpenAI 발표 · 12월 21일 공개')]},
    {'chip': 'SPGP · 복제당했다는 글', 'clips': [Oc('spgp-trailer', 0, 1), Rt('toms-rozz', 0.3, 1)],
     'over': [card(label('12월 18일 · 개발자 본인의 글', '“5년 치 작업을 20분 만에 복제당했다”'), '누군가', y=270)]},
    {'chip': None, 'clips': [Oc('critterz-gameplay', 54)], 'over': [dim(0.1), question(QUESTION, 0.4)]},
    {'clips': [Oc('voyager-intro', 28, 8.5), Oc('skye-character-studio', 44, 6), Rt('dexerto-rozz', 0.3, 5)],
     'over': [dim(0.1, strength=0.35), head('오늘 확인할 세 가지', 0.3, y=150, x=96),
              items([('OpenAI가 무엇을 발표했는지', '먼저', None), ('게임 두 편: 모델이 한 일과 사람이 한 일', '다음으로', None), ('복제 사건에서 확인된 것', '마지막으로', None)], x=96, y=260, width=1000)]},
],
'02': [
    {'chip': 'OpenAI Voyager · GPT-Ada', 'define': [('OpenAI Voyager', 46, T, B), ('미공개 최신 모델을 선정 기업·연구 기관에 먼저 제공', 32, 'ink', B), ('첫 모델 GPT-Ada · 일반 사용자에게는 아직 미공개', 28, 'muted', N)],
     'clips': [Oc('voyager-intro', 10, 1), M('voyager-page', '폭넓게', 1.3)]},
    {'clips': [M('voyager-page', '한 번에 약 70개', 6.5), M('voyager-page', '단 이틀', 3.2), M('voyager-page', '375,000줄', 4.3)],
     'over': [row([{'fn': 'number_card', 'a': ['약 70개', '동시에 돌린 에이전트'], 'k': {}, 'cue': '약 70개'},
                   {'fn': 'number_card', 'a': ['2일', 'JavaScript 엔진'], 'k': {}, 'cue': '이틀'},
                   {'fn': 'number_card', 'a': ['375,000줄+', '코드와 테스트'], 'k': {}, 'cue': '코드와'}], y=540)]},
    {'clips': [Oc('voyager-intro', 38, 4), M('voyager-page', '평균 5.0배', 7), M('voyager-page', '최저 2,800만', 11)],
     'over': [num('5.0배', '기준 코어 대비 추정 처리량 (평균)', '추정 처리량', y=520, x='center', note='문서 사양만으로 설계 · 검증을 통과한 설계 기준', end='GPU'),
              bars([('최적화 전', '1억 달러', 1.0, 'muted'), ('최적화 후 · 최저', '2,800만 달러', 0.28, 'green')], '1억', y=500, title='같은 트래픽에 드는 하드웨어 비용 (발표문)')]},
    {'clips': [Rt('voyager-scroll', 20, 1), M('voyager-page', 'Epic Games', 1.7)],
     'over': [items([('숫자를 낸 곳: OpenAI 자체 결과', '직접 낸', None), ('일부 벤치마크: 외부 기관 검증 (발표문 기재)', '외부 기관', None), ('쓸 수 있는 곳: 초기 파트너뿐 → 바깥에서 재확인 어려움', '파트너', None)], y=470)]},
    {'clips': [Oc('voyager-intro', 0, 4), M('voyager-page', '단 하나의 프롬프트로', 5.5), Oc('voyager-intro', 62, 5)],
     'over': [card(label('소개 영상 첫 화면 (번역)', '“지금부터 보실 모든 것은 GPT-Ada가 만들었습니다”', size=38), 0.5, y=640, end='그 프롬프트는', max_width=1300),
              card(label('발표문에 함께 적힌 조건', '프롬프트 1개 · 한 번에 실행 — 단, 프롬프트는 여러 차례 다듬음', size=36), '그 프롬프트는', y=520, end='이 가운데', max_width=1400)]},
],
'03': [
    {'chip': 'CRITTERZ · GPT-Ada 데모', 'define': [('CRITTERZ (크리터즈)', 46, T, B), ('개봉 예정 애니메이션 영화의 섬 → 탐험 게임 프로토타입', 32, 'ink', B), ('Unreal Engine · Native Foreign, Amersia와 제작', 28, 'muted', N)],
     'clips': [Oc('critterz-gameplay', 0)]},
    {'clips': [Oc('behind-the-scenes', 17, 1), Oc('skye-character-studio', 0, 1.3), Oc('skye-character-studio', 17, 1.5)],
     'over': [card([('입력', 26, 'muted', N), ('영화 클립 + 2D 콘셉트 아트', 36, 'ink', B), ('모델이 만든 것', 26, 'muted', N), ('3D 모델 · 머티리얼 · 애니메이션', 36, 'teal', B)], 0.6, x='right', y=170, end='연못'),
              card(label('영화에 없던 동작', '물에서 나와 몸을 털기', 'green', 38), '연못', x='right', y=170)]},
    {'clips': [Oc('critterz-gameplay', 11.55, 1), Oc('critterz-gameplay', 198, 1), Oc('critterz-gameplay', 168, 2.2)],
     'over': [card(label('모델이 맡은 것', '지형 · 풀 셰이더 · 글라이더 물리', 'teal', 36), 0.5, x='right', y=170, end='제작진'),
              num('1시간', '지도·대사·경로를 넘긴 뒤 퀘스트를 플레이하기까지', '한 시간', y=170, x='right')]},
    {'chip': 'Bite Size Town · GPT-Ada 데모', 'define': [('Bite Size Town', 46, T, B), ('작은 스테이플러가 물체를 삼키며 커지는 게임', 32, 'ink', B), ('Unreal Engine 5.9 · OpenAI 소규모 팀 제작', 28, 'muted', N)], 'defineEnd': '팀은',
     'clips': [Oc('bite-size-town', 0, 1.14), Oc('bite-size-town', 11.8, 0.96), Oc('behind-the-scenes', 172.72, 1.2)],
     'over': [num('수십 개', '첫 주에 시험한 프로토타입', '수십 개', y=170, x='right', note='첫 주를 게임 잼처럼 진행')]},
    {'clips': [Oc('behind-the-scenes', 184, 1), M('gamedev-page', '큰 조각 16개', 2)],
     'over': [items([('큰 조각 16개 + 작은 파편 37개로 나누기', '16개', None), ('조각 사이에서 나뭇결이 이어지게', '나뭇결', None), ('Chaos Physics가 쓰는 묶음(지오메트리 컬렉션)으로 구성', '카오스', None)], y=480)]},
    {'clips': [Oc('bite-size-town', 26)],
     'over': [num('1주 → 4시간', '부서지는 에셋 1개를 만드는 시간', '일주일', y=170, x='right', note='아티스트 1명 기준 · 발표문 기재'),
              num('약 600개', '같은 수준으로 만든 다른 물체', '약 600개', y=480, x='right')]},
    {'chip': 'GPT-Ada 데모 · 역할 나누기', 'clips': [Oc('behind-the-scenes', 64, 1), Oc('behind-the-scenes', 120.6, 1.3)],
     'over': [dim(0.3, strength=0.45), columns(('모델이 한 일', ['에셋 · 애니메이션 제작', '물리 설정', '양이 많은 제작 작업'], '양이 많은', 'teal'),
                                               ('사람이 한 일', ['어떤 게임을 만들지 결정', '수십 개 중 재미있는 것 선별', '표정 · 부서지는 모양 다듬기'], '어떤 게임', 'title'))]},
    {'clips': [Oc('critterz-gameplay', 226.2, 1), M('gamedev-page', '연구 프리뷰 버전', 1)],
     'over': [row([{'fn': 'text_card', 'a': [label('퍼진 말', '“2주 만에 게임 완성”', 'red')], 'k': {'accent': 'red'}, 'cue': 0.5},
                   {'fn': 'text_card', 'a': [label('발표문의 표현', '프로토타입 · 연구 프리뷰', 'green')], 'k': {'accent': 'green'}, 'cue': '프로토타입'}], y=540)]},
    {'clips': [M('wccftech-vogel', 'how many ideas', 1.2), Oc('bite-size-town', 6.2, 1)],
     'over': [quote('가장 기대되는 것은, 이제 바로 시도해 볼 수 있는 아이디어의 개수', '다니엘 보겔 · 에픽게임즈 최고운영책임자 (요약 번역)', 0.8, max_width=1560)]},
],
'04': [
    {'chip': 'SPGP · 복제당했다는 글', 'define': [('SPGP Super Polygon Grand Prix', 44, T, B), ('레트로 레이싱 게임 · 개발 Rozz Games', 32, 'ink', B), ('2024년 8월 스팀 앞서 해보기 출시 · 평가 ‘매우 긍정적’', 28, 'muted', N)],
     'clips': [Oc('spgp-trailer', 6, 1.1), M('steam-spgp', 'Early Access Game', 0.7), M('steam-spgp', 'Very Positive', 0.7)]},
    {'clips': [M('x-rozz', 'OK plan is to release', 1), M('toms-rozz', '5 years work stolen', 1.25)],
     'over': [row([{'fn': 'text_card', 'a': [label('12월 18일', '떠나겠다는 글', size=36)], 'k': {}, 'cue': '12월 18일', 'end': '누군가'},
                   {'fn': 'text_card', 'a': [label('2027년 1월 말', '정식 버전 출시', size=36)], 'k': {}, 'cue': '1월 말', 'end': '누군가'},
                   {'fn': 'text_card', 'a': [label('2027년 2월', '업계를 떠남', size=36)], 'k': {'accent': 'red'}, 'cue': '2월에', 'end': '누군가'}], y=560),
              num('11달러 · 20분', '개발자가 전한 숫자', '11달러', y=540, x='center', note='“5년 치 작업을 도둑맞았다”는 주장')]},
    {'clips': [M('dexerto-rozz', 'Why did you waste', 1), Rt('steam-spgp', 30, 1)],
     'over': [dim(0.3), columns(('개발자가 전한 것', ['ChatGPT로 복제당했다', '5년 치 작업 · 11달러 · 20분'], '11달러', 'title'),
                                ('확인되지 않은 것', ['복제본을 받아 검증한 매체: 찾지 못함', '원작과 얼마나 같은지: ?'], '찾지 못했습니다', 'red'))]},
    {'clips': [M('toms-rozz', 'messaging me night and day', 1.4), M('dexerto-rozz', "It's not fun anymore", 0.8)],
     'over': [quote('밤낮으로 바보라고 하는 메시지가 온다 … 30분과 약간의 돈이면 네가 한 일을 다 한다고', '개발자 본인의 글 (요약 번역)', 0.8, end='재미가'),
              card(label('그가 밝힌 이유', '“이제는 재미가 없다”'), '재미가')]},
    {'clips': [Oc('spgp-trailer', 21)],
     'over': [row([{'fn': 'number_card', 'a': ['?', '복제본의 완성도'], 'k': {'note': '검증된 자료 없음', 'color': 'red'}, 'cue': '알 수 없습니다'},
                   {'fn': 'number_card', 'a': ['사라짐', '만드는 사람의 의욕'], 'k': {'note': '본인이 직접 쓴 글'}, 'cue': '의욕'}], y=470)]},
    {'chip': 'AI 복제 협박 · 밸브의 답', 'clips': [Rt('gamesradar-valve', 0.3, 0.58), M('gamesradar-valve', "If you don't pay", 1)],
     'over': [quote('돈을 내지 않으면 AI로 게임을 복제해 먼저 출시하겠다', '10월 행사에서 개발자가 전한 협박 사례 (번역)', '돈을')]},
    {'clips': [M('gamesradar-valve', 'closer to an issue', 1), M('gamesradar-valve', 'Rather than relying', 1.6)],
     'over': [items([('협박은 플랫폼보다 수사 기관이 다룰 문제', '수사 기관', None), ('베끼기 쉬운 메커니즘 하나에 기대지 않기', '메커니즘', None), ('자기 관점에서 나온 기능과 개성 더하기', '개성', None)], y=480)]},
],
'05': [
    {'chip': 'AI 사용을 둘러싼 온도 차', 'clips': [Rt('inven-cliffb', 0.3, 0.8), M('inven-cliffb', 'the vast majority', 1.3)],
     'over': [quote('내가 아는 개발자 대다수가 어떤 식으로든 AI를 쓰지만, 아무도 인정하지 않는다', '클리프 블레진스키 · 팟캐스트 발언 (요약 번역)', '대다수')]},
    {'clips': [M('inven-cliffb', 'the vast majority', 0.5), M('inven-cliffb', 'it is a scarlet letter', 1)],
     'over': [card(label('이 말의 범위', '업계 통계가 아니라 한 사람의 주변 관찰', size=38), 0.4, end='주홍글씨'),
              card(label('그가 든 이유 · 주홍글씨', '포스터 몇 장에 생성형 AI → 게임 전체에 낙인', 'red', 38), '주홍글씨', accent='red')]},
    {'clips': [M('inven-cliffb', 'AI assisted')],
     'over': [card([('AI assisted', 46, T, B), ('AI 보조', 34, 'ink', B), ('도구로 일부만 쓴 작품에 쓰자고 제안한 표현', 28, 'muted', N)], 0.5, y=540)]},
    {'clips': [M('insider-paradox', 'a company direction', 1.1), M('insider-paradox', 'be ready to show', 1)],
     'over': [quote('생성형 AI는 개인의 선택이 아니라 회사의 방향', '패러독스 인터랙티브 사내 회의 · 보도 내용 (번역)', '개인의 선택', end='어디에'),
              quote('어디에 썼는지, 쓰지 않은 곳은 왜인지 설명할 준비를 하라', '패러독스 인터랙티브 사내 회의 · 보도 내용 (번역)', '어디에')]},
],
'06': [
    {'chip': None, 'clips': [Oc('critterz-gameplay', 126)], 'over': [dim(0.1), question(QUESTION, 0.4)]},
    {'clips': [Oc('critterz-gameplay', 96)],
     'over': [dim(0.0, until=2, strength=0.45), head('확인한 것 세 가지', 0.0, y=110, until=2),
              items([('만드는 속도는 크게 빨라졌다', '첫째', '부서지는 에셋 1주 → 4시간 · 오후 한나절에 아이디어 2개 (발표문)')], y=220, until=2, start=1)]},
    {'clips': [Oc('behind-the-scenes', 200)],
     'over': [items([('고르고 다듬는 일은 사람이 했다', '둘째', 'GPT-Ada는 아직 선정된 파트너만 사용')], y=388, until=1, start=2)]},
    {'clips': [M('toms-rozz', 'abuse, threats', 1), Rt('steam-spgp', 0.3, 0.8)],
     'over': [items([('20분 만에 통째로 넘어갔는지는 확인되지 않았다', '셋째', '확인된 것: 개발자가 의욕을 잃고 떠난다 · 막아 줄 장치는 아직 없음')], y=556, start=3)]},
    {'clips': [Oc('critterz-gameplay', 138, 1.6), Oc('critterz-gameplay', 66, 1)],
     'over': [dim(0.2, strength=0.4), head('만드는 사람이 지금 할 일 두 가지', 0.3, y=150),
              items([('빨라진 도구 → 아이디어를 더 많이 시험하기', '빨라진 도구', None), ('승부는 한 번에 베낄 수 없는 것: 자기 관점의 기능과 개성', '승부', None)], y=270),
              card(label('협박·도용을 당했다면', '혼자 버티지 말고 플랫폼과 수사 기관에 기록 남기기', size=38), '협박', y=560, max_width=1300)]},
],
}
