"""KO/EN descriptions with the measured chapter times. Sources and credits come last (description-sources-last-v1); the shared footer is taken unchanged from the previous upload."""
from pathlib import Path
import json
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; OLD = R / 'projects/gpt-ada-game-dev-claims/publishing'
plan = json.loads((P / 'production/local/edit/edit-plan.json').read_text(encoding='utf8')); media = json.loads((P / 'sources/media.json').read_text(encoding='utf8'))['media']; script = json.loads((P / 'script/narration.ko.json').read_text(encoding='utf8'))
used = {c['source'].split(':', 1)[1] for c in plan['cuts'] if c['source'].startswith('G:')}
def tc(s): s = int(s); return f'{s // 60:02d}:{s % 60:02d}'
starts = [0] + [s['startFrame'] / 60 for s in plan['scenes'][1:]]
KO = ['코딩을 모르는 한 사람의 18억', '시대가 원하는 사람은 계속 바뀌었다', '왜 신입 자리부터 사라질까', 'AI가 축복인 사람들은 무엇이 다를까', '나만의 일을 찾는 방법, MMF', '많이 부딪혀 보는 게 유일한 답', '정리: 억지로 배우기 전에 만들고 싶은 것부터']
EN = ['A solo dev who can\'t code and $1.3M in a week', 'The kind of person each age wanted', 'Why entry-level jobs go first', 'What AI-blessed people do differently', 'Finding your own work: MMF', 'Trying many things is the only answer', 'Recap: start from something you want to make']
assert len(KO) == len(EN) == len(plan['scenes'])
def footer(lang):
    t = (OLD / f'upload-description.{lang}.txt').read_text(encoding='utf8'); a = t.index('🎮'); b = t.rindex('━━━━━━━━━━━━━━━━━━'); return t[a:b].rstrip() + '\n\n━━━━━━━━━━━━━━━━━━\n'
names = {}
for k in media:
    m = media[k]
    if k in used and not m.get('derivedFrom') and not m.get('kind'): names.setdefault(m['url'], m)
credits = lambda: '\n'.join(f"- {m['game']} — {m['by']}, \"{m['title']}\": {u}" for u, m in names.items())
WEB = [('Stanford HAI, AI Index 2026', 'https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report'), ('SignalFire, State of Talent Report 2026', 'https://www.signalfire.com/blog/signalfire-state-of-talent-report-2026'), ('The Technology Express, Salesforce', 'https://thetechnologyexpress.com/salesforce-hired-zero-engineers-in-fiscal-2026-benioff-says/'), ('Fortune, Salesforce 1,000 new grads', 'https://fortune.com/2026/04/27/salesforce-ceo-marc-benioff-hiring-1000-new-grads-ai-jobs/'),
       ('INVEN, Slotbound interview', 'https://m.inven.co.kr/webzine/wznews.php?idx=323777'), ('PlayForum, Slotbound interview', 'https://www.playforum.net/news/articleView.html?idxno=635913'), ('Slotbound (Optima Arch), Steam page and official trailer', 'https://store.steampowered.com/app/4459590/'), *([('Age of Empires II: Definitive Edition, Steam page and official trailer', 'https://store.steampowered.com/app/813780/')] if 'aoe2-trailer' in used else []), ('ieumOffice', 'https://ieumoffice.com/'), ('ieumOffice story', 'https://ieumoffice.com/story'), ('GitHub, pblsketch', 'https://github.com/pblsketch?tab=repositories'),
       ('Anthropic Economic Index, March 2026', 'https://www.anthropic.com/research/economic-index-march-2026-report'), ('Tubefilter, YouTube origin', 'https://www.tubefilter.com/2016/03/15/youtube-dating-site-steve-chen/'), ('Fox News, YouTube origin', 'https://www.foxnews.com/tech/youtube-started-out-as-a-dating-service-co-founder-tells-sxsw'), ('Nintendo, Iwata Asks: Splatoon', 'https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/0')]
web = '\n'.join(f'- {a}: {b}' for a, b in WEB)
KO_BODY = '''코딩을 전혀 모르는 한 사람이 만든 게임이 일주일 만에 20만 장, 약 18억 원을 벌었습니다. 같은 시기에 신입 개발자 자리는 빠르게 줄고 있습니다. 같은 AI인데 왜 누구에게는 위기고, 누구에게는 축복일까요? 실제 게임 여덟 편으로 하나씩 확인합니다.

- 시대가 바뀌면 이기는 조건이 바뀝니다. 지시받은 일을 그대로 해 오던 자리가 가장 먼저 AI로 넘어가고 있습니다.
- 압도적인 결과는 만들고 싶은 게 있어서 해 보고, 고치고, 다시 시키기를 멈추지 않는 사람에게서 나옵니다.
- 나만의 일은 책상 앞에서 고르는 게 아니라 작고 빠르게 많이 해 보며 찾습니다. 맞나, 잘하나, 좋아하나를 확인하는 방법이 MMF(Me Market Fit)입니다.

숫자의 범위
- 슬롯바운드의 20만 장과 약 18억 원은 개발자가 인터뷰에서 밝힌 숫자입니다(2026년 11월).
- 고용 약 20% 감소는 미국의 22~25살 소프트웨어 개발자를 2022년 말과 비교한 값입니다. 같은 기간 31살 이상은 늘었습니다.
- 초기 스타트업 신입 채용 76% 감소는 모든 직군의 신입을 합쳐 2019년과 비교한 값입니다.
- 세일즈포스의 개발자 채용 0명은 신입과 경력을 합친 이야기이며 2026년 1월에 끝난 회계 연도 기준입니다. 4월에는 신입과 인턴 1,000명 채용을 발표했습니다.
- 이음오피스는 오픈소스 GenOffice(Apache-2.0)와 rhwp(MIT)를 바탕으로 만든 프로그램입니다. 16만은 사용자 수가 아니라 내려받은 횟수입니다(2026년 12월 29일 화면 기준).'''
EN_BODY = '''One person who cannot code made a game that sold 200,000 copies and earned about $1.3 million in a week. Meanwhile, entry-level developer jobs keep shrinking. Why is the same AI a crisis for some and a blessing for others?

- When the age changes, the winning condition changes.
- The best results come from people who never stop trying, fixing and asking again.
- You find your own work by trying many small things fast. That is MMF (Me Market Fit).

What the numbers cover
- Slotbound: figures stated by the developer (November 2026).
- Nearly -20%: US software developers aged 22 to 25 vs. late 2022 (those over 30 grew). -76%: entry-level hiring at early-stage startups, all roles, vs. 2019.
- Salesforce: no new engineers, junior or senior, in the fiscal year that ended January 2026; 1,000 new grads and interns announced in April.
- ieumOffice builds on the open-source GenOffice (Apache-2.0) and rhwp (MIT); 160,000 downloads, not users (December 29, 2026).'''
OUT = {'ko': (KO_BODY, KO, '출처·자료 및 제작 도구', '게임 녹화 (CC BY 또는 녹화자가 허락한 영상, 일부 구간 사용)', '기사와 자료', '- 공식 트레일러와 각 게임 화면의 저작권은 권리자에게 있으며, 해설을 위해 일부 구간만 인용했습니다. 해설 음성이 있는 녹화와 트레일러는 소리 없이 사용했습니다.\n- 두부 시제품, 네모 게임, 작은 게임 세 편은 설명을 위해 Unity로 직접 만들었습니다.\n- 음악: Nimbus — Eveningland (YouTube Audio Library) · 제작 도구: Unity, FFmpeg, Pillow, Puppeteer, VoxCPM2'),
       'en': (EN_BODY, EN, 'Sources, materials and tools', 'Game recordings (CC BY or released by the recorder)', 'Articles and references', '- Trailers and game images belong to their owners; short excerpts for commentary, muted where a commentator speaks.\n- The tofu prototype, square game and three small games are our own Unity demos.\n- Music: Nimbus — Eveningland (YouTube Audio Library) · Tools: Unity, FFmpeg, Pillow, Puppeteer, VoxCPM2')}
for lang, (body, names_, h1, h2, h3, tail) in OUT.items():
    chapters = '\n'.join(f'{tc(t)} {n}' for t, n in zip(starts, names_)); src = f'{h1}\n{h2}\n{credits()}\n\n{h3}\n{web}\n{tail}\n'
    if lang == 'en': src = '\n'.join(x for x in src.replace('https://www.youtube.com/watch?v=', 'https://youtu.be/').replace('Steam page and official trailer', 'Steam page, trailer').split('\n') if not x.startswith('- Fox News'))   # 5000 characters at most; the Korean list keeps every page
    text = f'{body}\n\n{chapters}\n\n{footer(lang)}\n{src}'; assert len(text) <= 5000, (lang, len(text)); (P / f'publishing/upload-description.{lang}.txt').write_text(text, encoding='utf8'); (P / f'publishing/source-credits.{lang}.txt').write_text(src, encoding='utf8'); print(lang, len(text), 'characters')
