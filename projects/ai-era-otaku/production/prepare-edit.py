"""Frame-exact edit plan from measured narration.

Per narration paragraph: which footage is shown (independent recordings of the games, the
game's own store trailer, our recordings of the quoted pages, or our Unity demonstrations)
and which explanation layers are drawn over it (see overlay_render.py). Captions follow
boxed-white-forest-v1 at (960, 970) with one emphasized span per cue.
Cue times come from the aligned captions: a layer appears when its keyword is spoken.
"""
from pathlib import Path
import json, math, re, hashlib, sys
from PIL import ImageFont
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; O = P / 'production/local/edit'; O.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlay_render as ov
from spoken_numbers import spell
def read(p): return json.loads(p.read_text(encoding='utf8'))
def save(p, v): p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
project = read(P / 'project.json'); tts = project['tts']; N = R / tts['outputDir']; STEM = tts['filenameStem']
timing = read(N / f'{STEM}.timing.json'); assert timing.get('alignment'), 'Run review-voice.py (ASR + alignment) first'
script = read(P / 'script/narration.ko.json'); aliases = read(P / 'script/pronunciation.json')['aliases']
recordings = read(P / 'sources/recordings.json')['recordings']; media = read(P / 'sources/media.json')['media']
font = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 48)
LEAD = 2.0; FPS = 60
# --- captions ------------------------------------------------------------
def display(s):
    for canonical, spoken in sorted(aliases.items(), key=lambda p: len(p[1]), reverse=True):
        s = re.sub(r'(?<![가-힣A-Za-z0-9])' + re.escape(spoken), lambda _: canonical, s)
    return s
def wrap(text):
    # Two lines at most; break after a comma or full stop when that keeps both lines readable, otherwise at the most even point.
    if font.getlength(text) <= 1570: return text
    words = text.split(); width = lambda i: (font.getlength(' '.join(words[:i])), font.getlength(' '.join(words[i:])))
    fits = [i for i in range(1, len(words)) if max(width(i)) <= 1570 and ' '.join(words[i - 1:i + 1]) != '건설 순서를']; assert fits, text
    clause = [i for i in fits if words[i - 1][-1] in ',.?' and min(width(i)) >= 0.3 * max(width(i))]
    topic = [i for i in fits if re.search(r'(는|은|도|면|며|해)$', words[i - 1]) and min(width(i)) >= 0.48 * max(width(i))]
    split = min(clause or topic or fits, key=lambda i: abs(width(i)[0] - width(i)[1]))
    return ' '.join(words[:split]) + '\n' + ' '.join(words[split:])
def stamp(s, ass=False):
    scale = 100 if ass else 1000; t = round(s * scale); h, t = divmod(t, 3600 * scale); m, t = divmod(t, 60 * scale); sec, ms = divmod(t, scale)
    return f'{h}:{m:02d}:{sec:02d}.{ms:02d}' if ass else f'{h:02d}:{m:02d}:{sec:02d},{ms:03d}'
def seconds(s): h, m, z = s.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(z)
ROLE = {'term': '&H00666B0B', 'result': '&H00377F1A', 'problem': '&H001823B4'}
KEYWORDS = [('오타쿠', 'term'), ('엠엠에프', 'term'), ('MMF', 'term'), ('PMF', 'term'), ('슬롯바운드예요', 'term'), ('암흑 시대', 'term'), ('봉건 시대', 'term'), ('팩토리오', 'term'), ('피크민', 'term'), ('티어스 오브 더 킹덤', 'term'), ('스플래툰', 'term'), ('폴리 브리지', 'term'), ('몬스터 헌터', 'term'), ('이음오피스', 'term'), ('채굴기', 'term'), ('시제품', 'term'), ('포탑', 'term'), ('원시 시대', 'term'), ('산업화 시대', 'term'), ('정보화 시대', 'term'),
            ('20만 장', 'result'), ('18억 원', 'result'), ('1,000명', 'result'), ('13개월', 'result'), ('16만 번', 'result'), ('5%포인트', 'result'), ('70개', 'result'), ('14가지', 'result'), ('축복', 'result'), ('이기는 조건이 바뀐', 'result'), ('이기는 조건이 바뀌', 'result'), ('건너가요', 'result'), ('게임이 됩니다', 'result'), ('주말에', 'result'), ('이거다', 'result'), ('내 무기다', 'result'), ('좋아하나', 'result'),
            ('20%', 'problem'), ('76%', 'problem'), ('한 명도 뽑지', 'problem'), ('할 줄 모른다', 'problem'), ('줄고 있습니다', 'problem'), ('힘을 잃은', 'problem'), ('먼저 비었습니다', 'problem'), ('무너집니다', 'problem'), ('위험했습니다', 'problem'), ('네모로 남지만', 'problem')]
def emphasize(text):
    for key, role in KEYWORDS:
        i = text.find(key)
        if i >= 0: return text[:i] + '{\\c' + ROLE[role] + '\\b1}' + key + '{\\c&H00090B08\\b0}' + text[i + len(key):], key, role
    return text, None, None
header = (R / 'projects/game-reward-planning/production/local/reference-preserving-v2/edit/captions.ko.ass').read_text(encoding='utf8').split('[Events]')[0] + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
captions = []
def cues(lang):
    out = []
    for block in (R / project['paths']['bodyCaptionsKo' if lang == 'ko' else 'bodyCaptionsEn']).read_text(encoding='utf8').strip().split('\n\n'):
        lines = block.splitlines(); a, b = [seconds(x) + LEAD for x in lines[1].split(' --> ')]; out.append([a, b, lines[2:]])
    return out
ko = cues('ko')
# One clause or sentence per cue. move: these words at the end of a cue belong to the next one; split: a cue ends after these
# words; join: the cue that starts with these words is added to the one before. Every new boundary is the moment the words are
# spoken, counted over the recognised words inside the cue (pauses do not shift it).
OPS = [('split', '인덱스를 보면,'), ('move', '모든 직군을 합쳐 이천십구'), ('split', '칠십육 퍼센트 줄었습니다.'), ('split', '공장을 짓는 게임이에요.'), ('move', '나르는 일도,'), ('split', '차례로 기계가 가져가요.'), ('move', '세일즈포스는 이천이십육 년 사월,'), ('move', '졸리면 자고,'),
       ('move', '수레에 선풍기를 붙이듯,'), ('split', '탈것을 만드는 게임입니다.'), ('move', '피엠에프, 프로덕트 마켓 핏.'), ('split', '맞아떨어진 상태를 말합니다.'), ('split', '방향을 바꾸는 거예요.'), ('join', '방향을 바꾸는 거예요.'), ('move', '두부는 나중에 오징어가 됐지만,'), ('move', '코드를 올려 두는 사이트 깃허브에,'),
       ('move', '둘,'), ('move', '셋, 맞나, 잘하나, 좋아하나,'), ('split', '세 가지에 답한다.'), ('move', '딱 맞는 하나를 찾으면,'), ('move', '에이아이를')]
scene_start = {}
for e in timing['entries']: scene_start.setdefault(e['scene_id'], e['start'] + LEAD)
bare = lambda t: re.sub(r'[^0-9A-Za-z가-힣]', '', t); letters = lambda t: len(bare(t.replace('에이아이', 'AI')))
spoken = [(scene_start[p.stem] + w['timestamp'][0], max(1, letters(spell(w['text'])))) for p in sorted((N / 'asr').glob('*.json')) for w in read(p)['words'] if w['timestamp'][0] is not None]
def moment(row, keep):
    """When the words after `keep` begin inside this cue."""
    text = ' '.join(row[2]); goal = letters(keep) / letters(text); words = [(t, n) for t, n in spoken if row[0] - .12 <= t < row[1] - .05]; seen = 0; total_ = sum(n for _, n in words)
    for t, n in words:
        if seen + n / 2 >= goal * total_: break
        seen += n
    cut = round(t - 0.02, 3); assert row[0] + 0.5 < cut < row[1] - 0.3, (keep, row, cut); return cut
moved = []
for op, phrase in OPS:
    said = lambda i: ' '.join(' '.join(ko[i][2]).split())
    if op == 'join': i = next(i for i in range(1, len(ko)) if said(i).startswith(phrase)); ko[i - 1] = [ko[i - 1][0], ko[i][1], [said(i - 1) + ' ' + said(i)]]; del ko[i]
    elif op == 'move':
        i = next(i for i in range(len(ko) - 1) if said(i).endswith(' ' + phrase)); keep = said(i)[:-len(phrase)].rstrip(); cut = moment(ko[i], keep); ko[i + 1] = [cut, ko[i + 1][1], [phrase + ' ' + said(i + 1)]]; ko[i] = [ko[i][0], cut, [keep]]
    else:
        i = next(i for i in range(len(ko)) if phrase + ' ' in said(i)); keep = said(i)[:said(i).index(phrase) + len(phrase)]; cut = moment(ko[i], keep); ko[i:i + 1] = [[ko[i][0], cut, [keep]], [cut, ko[i][1], [said(i)[len(keep):].strip()]]]
    moved.append({'cue': i + 1, 'change': op, 'words': phrase, 'boundary': ko[i][1]})
# English: one written line per Korean cue, so both languages say the same thing at the same time.
EN_LINES = [l.strip() for l in (P / 'script/captions.en.txt').read_text(encoding='utf8').splitlines() if l.strip()]
def wrap_en(text):
    if len(text) <= 48: return [text]
    w = text.split(); k = min(range(1, len(w)), key=lambda k: abs(len(' '.join(w[:k])) - len(' '.join(w[k:])))); return [' '.join(w[:k]), ' '.join(w[k:])]
if len(EN_LINES) != len(ko): (O / 'cues.ko.txt').write_text('\n'.join(display(' '.join(r[2])) for r in ko) + '\n', encoding='utf8'); raise SystemExit(f'script/captions.en.txt has {len(EN_LINES)} lines, the Korean captions {len(ko)}; see cues.ko.txt')
assert max(len(l) for l in EN_LINES) <= 100, max(EN_LINES, key=len)
en = [[a, b, wrap_en(l)] for (a, b, _), l in zip(ko, EN_LINES)]
for lang, rows in (('ko', ko), ('en', en)):
    blocks = []; prev = 0
    for i, (a, b, lines) in enumerate(rows, 1):
        text = wrap(display(' '.join(lines))) if lang == 'ko' else '\n'.join(lines); assert a >= prev - .002 and b > a; prev = b
        blocks.append(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}')
        if lang == 'ko':
            styled, key, role = emphasize(text); captions.append({'id': i, 'start': a, 'end': b, 'text': text, 'emphasis': {'span': key, 'role': role} if key else None, 'ass': styled})
    (R / project['paths']['captionsKo' if lang == 'ko' else 'captionsEn']).write_text('\n\n'.join(blocks) + '\n', encoding='utf8')
events = []
for c in captions:
    lines = c['text'].split('\n'); w = math.ceil(max(font.getlength(l) for l in lines)) + 44; h = len(lines) * 62 + 22
    x0, y0 = 960 - w // 2, 970 - h // 2; t0, t1 = stamp(c['start'], True), stamp(c['end'], True)
    events.append(f"Dialogue: 0,{t0},{t1},Default,,0,0,0,,{{\\an7\\pos({x0 + 14},{y0 + 14})\\p1\\bord0\\shad0\\1c&H323C07&\\3c&H181B16&}}m 0 0 l {w} 0 {w} {h} 0 {h}")
    events.append(f"Dialogue: 1,{t0},{t1},Default,,0,0,0,,{{\\an7\\pos({x0},{y0})\\p1\\bord3\\shad0\\1c&HFFFFFF&\\3c&H181B16&}}m 0 0 l {w} 0 {w} {h} 0 {h}")
    events.append(f"Dialogue: 2,{t0},{t1},Default,,0,0,0,,{{\\an5\\pos(960,970)\\bord0\\shad0}}" + c['ass'].replace('\n', r'\N'))
    c['box'] = {'x': x0, 'y': y0, 'w': w, 'h': h}
(O / 'captions.ko.ass').write_text(header + '\n'.join(events) + '\n', encoding='utf8')
save(O / 'caption-layout.json', {'style': 'boxed-white-forest-v1', 'cueRule': 'caption-clause-keyword-v1', 'regrouped': moved, 'rows': captions, 'textWidthMaximum': 1570, 'allMeasured': True})

# --- scene plan ------------------------------------------------------------
PAGE = {'hai': '연구소 공식 글 · 직접 녹화', 'haichart': '연구소 공식 글 · 직접 녹화', 'signalfire': '조사 보고서 · 직접 녹화', 'anthropic': '연구 보고서 · 직접 녹화', 'ieum': '공식 누리집 · 직접 녹화', 'ieumstory': '공식 누리집 · 직접 녹화', 'github': 'GitHub 화면 · 직접 녹화', 'gitgames': 'GitHub 화면 · 직접 녹화', 'gittools': 'GitHub 화면 · 직접 녹화', 'iwata0': '닌텐도 공식 인터뷰 · 직접 녹화', 'iwata1': '닌텐도 공식 인터뷰 · 직접 녹화', 'iwatatofu': '닌텐도 공식 인터뷰 · 직접 녹화'}
GAME = {'slotbound': '슬롯바운드', 'aoe2': '에이지 오브 엠파이어 2', 'aoe2-compare': '암흑 시대 | 봉건 시대', 'aoe2-trailer': '에이지 오브 엠파이어 2', 'factorio-hand': '팩토리오', 'factorio-mega': '팩토리오 · 큰 공장', 'pikmin4': '피크민 4', 'totk': '젤다의 전설 티어스 오브 더 킹덤', 'splatoon3': '스플래툰 3', 'mhw-hammer': '몬스터 헌터: 월드', 'mhw-longsword': '몬스터 헌터: 월드', 'mhw-bowgun': '몬스터 헌터: 월드', 'mhw-feel': '몬스터 헌터: 월드', 'polybridge': '폴리 브리지'}
def kind_of(src):
    tag, name = src.split(':', 1)
    return media[name].get('kind') or '실제 플레이 화면' if tag == 'G' else 'Unity로 제작' if tag == 'U' else PAGE.get(name, '기사 화면 · 직접 녹화')
from scene_plan import PLAN
# --- timing helpers ---------------------------------------------------------
total = math.ceil((LEAD + timing['duration_seconds'] + 10) * FPS)
para = {}  # (scene, index) -> (start_frame, end_frame)
scenes = []
for idx, s in enumerate(script['scenes']):
    sid = s['id']; entries = [e for e in timing['entries'] if e['scene_id'] == sid]; a = round((entries[0]['start'] + LEAD) * FPS)
    nxt = [e for e in timing['entries'] if e['scene_id'] == script['scenes'][idx + 1]['id']] if idx + 1 < len(script['scenes']) else []
    b = round((nxt[0]['start'] + LEAD) * FPS) if nxt else total - 600
    scenes.append({'id': sid, 'title': s['title'], 'startFrame': a, 'endFrame': b, 'paragraphs': entries})
    assert len(PLAN[sid]) == len(entries), (sid, len(PLAN[sid]), len(entries))
    for j, e in enumerate(entries):
        start = a if j == 0 else round((e['voice_start'] + LEAD) * FPS); end = round((entries[j + 1]['voice_start'] + LEAD) * FPS) if j + 1 < len(entries) else b
        para[(sid, j)] = (start, end)
scenes[0]['startFrame'] = 120; para[('01', 0)] = (120, para[('01', 0)][1])
SPOKEN = []  # (video time, characters) of every recognised word, from the whole-narration ASR word timestamps
for sc in scenes:
    origin = sc['paragraphs'][0]['start'] + LEAD
    for w in json.loads((N / 'asr' / (sc['id'] + '.json')).read_text(encoding='utf8'))['words']:
        if w['timestamp'][0] is not None: SPOKEN.append((origin + w['timestamp'][0], max(1, len(re.sub(r'[^0-9A-Za-z가-힣]', '', w['text'])))))
def spoken_at(c, fraction):
    """When the given fraction of a caption's text has been spoken: counted over the recognised words inside the caption (pauses do not count)."""
    words = [(t, n) for t, n in SPOKEN if c['start'] - 0.12 <= t < c['end'] - 0.05]
    if not words: return c['start'] + (c['end'] - c['start']) * fraction
    goal = fraction * sum(n for _, n in words); seen = 0
    for t, n in words:
        if seen + n / 2 >= goal: return max(c['start'], t)
        seen += n
    return words[-1][0]
def cue_time(sid, j, cue):
    a, b = para[(sid, j)]
    if isinstance(cue, (int, float)): return a / FPS + cue
    for c in captions:
        text = c['text'].replace('\n', ' ')
        if c['start'] >= a / FPS - 0.3 and c['start'] < b / FPS and cue in text: return max(a / FPS, spoken_at(c, text.index(cue) / len(text)) - 0.25)
    raise KeyError(f'cue {cue!r} not found in paragraph {sid}-{j + 1}: ' + ' / '.join(c['text'].replace(chr(10), ' ') for c in captions if a / FPS - 0.3 <= c['start'] < b / FPS))
# --- cuts ---------------------------------------------------------------------
used = {}; runs = {}; UNITY = Path('E:/YamyamProduction/ai-era-otaku/v1/unity')  # recording -> list of (start, end) already shown, to forbid repeats
import subprocess
def clip_frames(p):
    if not Path(p).exists(): return 0
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', str(p)], text=True).split(',')[0])
cuts, layers, chip_runs = [], [], []; last_mark = None
define_span = {}  # chip title -> [(in, out)] of its definition cards (the chip takes the card's place when it leaves)
def fit_filter(m, crop):
    if crop: return f'crop={crop},scale=1920:1080:flags=lanczos,fps=60,setsar=1'
    if (m['width'], m['height']) == (1920, 1080): return 'fps=60,setsar=1'
    return 'fps=60,scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1'
def second(sid, j, v, x): return float(v) if isinstance(v, (int, float)) else cue_time(sid, j, v) + 0.25 - x / FPS   # a word becomes the second (inside this cut) at which it is spoken
for s in scenes:
    sid = s['id']
    for j, spec in enumerate(PLAN[sid]):
        a, b = para[(sid, j)]; clips = spec['clips']; x = a
        for k, c in enumerate(clips):
            rest = clips[k:]; y = b if k == len(clips) - 1 else round(cue_time(sid, j, c['to']) * FPS) if c.get('to') is not None else x + round((b - x) * c['share'] / sum(q['share'] for q in rest)); frames = y - x; need = frames / FPS; assert frames >= 45, ('shot too short', sid, j + 1, c, frames)
            tag, name = c['src'].split(':', 1); cut = {'scene': sid, 'paragraph': j + 1, 'startFrame': x, 'frames': frames, 'source': c['src'], 'kind': kind_of(c['src'])}
            if tag == 'G':
                m = media[name]; at = c['hit'][0] - (cue_time(sid, j, c['hit'][1]) + 0.25 - x / FPS) if c['hit'] else c['at'] if c['at'] is not None else used[name][-1][1]; assert 0 <= at and at + need <= m['duration'] - 0.03, (sid, j + 1, name, at, need, m['duration'])
                for (p, q) in used.get(name, []): assert at >= q - 0.01 or at + need <= p + 0.01, ('repeated footage', sid, j + 1, name, round(at, 2), round(at + need, 2), p, q)
                used.setdefault(name, []).append((at, at + need)); cut['chip'] = GAME[name] if c['chip'] == 'auto' else c['chip']
                cut.update(sourceFile=m['file'], sourceSha256=m['sha256'], sourceStart=round(at, 3), holdFrames=0, filter=fit_filter(m, c['crop']), crop=c['crop'], footage='official-game-trailer' if m.get('kind') else 'independent-gameplay', game=m['game'], gameSound=bool(m.get('sound') and c['chip']))
            elif tag == 'U':
                cls, shot = name.split(':'); params = {q: round(second(sid, j, v, x), 3) if q not in ('split', 'warm', 'carry') else v for q, v in c['p'].items()}; cut['chip'] = c['chip']; assert not [r0 for r0 in runs.get(cls, []) if r0['name'] == shot], shot
                runs.setdefault(cls, []).append({'name': shot, 'frames': frames, 'p': params}); cut.update(sourceFile=(UNITY / cls / 'full' / f'{shot}.mp4').as_posix(), sourceSha256=None, sourceStart=0, holdFrames=0, filter='fps=60,setsar=1', footage='own-unity-demo', unity={'class': cls, 'shot': shot, 'p': params})
                got = clip_frames(cut['sourceFile'])   # word times move by a few frames when a line is recorded again: up to 0.1 s of the last frame is held instead of capturing again
                if got and 0 < frames - got <= 6: cut['holdFrames'] = frames - got
            else:
                rec = recordings[name]; cut['chip'] = c.get('chip', 'topic')
                if 'mark' in c:
                    mk = next(q for q in rec['marks'] if q.get('found') and q['text'].startswith(c['mark'])); at = mk['start'] - 0.25; avail = mk['end'] - at - 0.1; cut.update(mark={'text': mk['text'], 'lines': mk['lines'], 'stable': mk.get('stable')})
                    layers.append({'fn': 'marks', 'a': [mk['lines']], 'k': {}, 'tIn': round(x / FPS + min(0.7, need * .25), 3), 'tOut': round(y / FPS - 0.05, 3), 'scene': sid, 'paragraph': j + 1})
                else: at = c['at']; avail = rec['duration'] - at - 0.1
                use = min(avail, need, c.get('use') or need); cut.update(sourceFile=rec['file'], sourceSha256=rec['sha256'], sourceStart=round(at, 3), holdFrames=frames - round(use * FPS), filter=(c['vf'] + ',' if c.get('vf') else '') + 'fps=60,setsar=1', footage='own-browser-recording', url=rec['url'])
            cuts.append(cut); x = y
        # explanation layers of this paragraph
        def until_time(n): return para[(sid, j + n)][1] / FPS - 0.12
        def span(e):   # `end` is a word of the paragraph in which the layer ends (until=n: n paragraphs later)
            u = e.get('until', 0); t0 = cue_time(sid, j, e['cue']); t1 = cue_time(sid, j + u, e['end']) - 0.12 if e.get('end') is not None else until_time(u); return round(t0, 3), round(t1, 3)
        def dim_span(e):   # darkening starts and ends exactly with a cut, without a fade there (otherwise the footage flashes up for a moment)
            u = e.get('until', 0); edge = lambda f: round(f / FPS - 0.004, 3); cut_words = lambda q: {c.get('to') for c in PLAN[sid][q]['clips']}; k = dict(e['k'])
            t0 = cue_time(sid, j, e['cue'])
            if e['cue'] == 0: t0 = edge(a); k['hard_in'] = True
            elif e['cue'] in cut_words(j): t0 = edge(round(t0 * FPS)); k['hard_in'] = True
            if e.get('end') is None: t1 = edge(para[(sid, j + u)][1]); k['hard_out'] = True
            elif e['end'] in cut_words(j + u): t1 = edge(round(cue_time(sid, j + u, e['end']) * FPS)); k['hard_out'] = True
            else: t1 = cue_time(sid, j + u, e['end']) - 0.12
            return k, round(t0, 3), round(t1, 3)
        def add(fn, args, kwargs, t0, t1): layers.append({'fn': fn, 'a': args, 'k': kwargs, 'tIn': t0, 'tOut': t1, 'scene': sid, 'paragraph': j + 1})
        if 'define' in spec:
            t0 = a / FPS + 0.3; t1 = cue_time(sid, j, spec['defineEnd']) - 0.15 if spec.get('defineEnd') else b / FPS - 0.5
            add('text_card', [spec['define'], 56, 40], {'max_width': 1100}, round(t0, 3), round(t1, 3)); define_span.setdefault(spec['chip'], []).append((t0, t1))
        for e in spec.get('over', []):
            if e['fn'] == 'LIST':
                yy = e['y']
                for n, (text, cue, sub) in enumerate(e['rows']):
                    k = {'width_px': e['width'], 'color': e['color'], 'sub': sub}; h = ov.bounds(ov.build({'fn': 'list_item', 'a': [e['start'] + n, text, e['x'], yy], 'k': k}, 0, 1)[0]); h = h[3] - h[1]
                    add('list_item', [e['start'] + n, text, e['x'], yy], k, round(cue_time(sid, j, cue), 3), round(until_time(e['until']), 3)); yy += h + 18
                assert yy - 18 <= 884, ('list too tall', sid, j + 1, yy)
            elif e['fn'] == 'COLUMNS':
                for side, xx in (('left', 150), ('right', 990)):
                    title, rows, cue, color = e[side]
                    add('column_card', [title, rows, xx, e['y'], 780], {'color': color}, round(cue_time(sid, j, cue), 3), round(until_time(e['until']), 3))
            elif e['fn'] == 'ROW':
                cells = [(c, ov.build({'fn': c['fn'], 'a': c['a'] + [0, 0], 'k': c['k']}, 0, 1)[0].image.width) for c in e['cells']]
                xx = (1920 - sum(w for _, w in cells) - e['gap'] * (len(cells) - 1)) // 2; assert xx >= 60, ('row too wide', sid, j + 1, xx)
                for c, w in cells:
                    t0 = round(cue_time(sid, j, c['cue']), 3); t1 = round(cue_time(sid, j, c['end']) - 0.12 if c.get('end') is not None else until_time(e['until']), 3)
                    add(c['fn'], c['a'] + [xx, e['y']], c['k'], t0, t1); xx += w + e['gap']
            elif e['fn'] == 'STEPS':
                at_ = [cue_time(sid, j, c) for c in e['cues']]; stop = cue_time(sid, j, e['end']) - 0.12 if e.get('end') else until_time(0)
                for n, t0 in enumerate(at_): add('stepbar', [e['names'], n, e['y']], {'first': n == 0, 'last': n == len(at_) - 1}, round(t0, 3), round(at_[n + 1] if n + 1 < len(at_) else stop, 3))
            elif e['fn'] == 'dim': add('dim', e['a'], *dim_span(e))
            else: add(e['fn'], e['a'], e['k'], *span(e))
cuts.sort(key=lambda c: c['startFrame']); at = 120
for i, c in enumerate(cuts): assert c['startFrame'] == at, (i, c, at); at += c['frames']; c['endFrame'] = at; c['id'] = f'cut-{i + 1:03d}'
assert at == total - 600, (at, total - 600)
# topic chip: title from the plan (inherited), sub-line = what kind of picture is on screen
title = None; run = None
for c in cuts:
    spec = PLAN[c['scene']][c['paragraph'] - 1]
    if 'chip' in spec: title = spec['chip']
    name = title if c['chip'] == 'topic' else c['chip']; key = (name, c['kind']) if name else None
    if run and run['key'] == key: run['end'] = c['endFrame']
    else:
        run = {'key': key, 'start': c['startFrame'], 'end': c['endFrame']}; chip_runs.append(run)
for r in chip_runs:
    if not r['key']: continue
    t0 = r['start'] / FPS + 0.25; d = [v for (u, v) in define_span.get(r['key'][0], []) if u < r['end'] / FPS and v > r['start'] / FPS]
    if d: t0 = max(t0, d[0] + 0.1)
    if r['end'] / FPS - 0.05 - t0 > 0.8: layers.append({'fn': 'chip', 'a': list(r['key']), 'k': {}, 'tIn': round(t0, 3), 'tOut': round(r['end'] / FPS - 0.05, 3)})
for l in layers:
    assert l['tOut'] - l['tIn'] > 0.6, l
    for built in ov.build(l):
        x0, y0, x1, y1 = ov.bounds(built); assert built.kind in ('dim', 'mark') or (x0 >= 40 and x1 <= 1880 and y0 >= 30 and y1 <= 890), ('layer outside the caption-safe area', l, (x0, y0, x1, y1))
# measured screen share (reported only; reality-check-no-ratio-v1)
share = {}
for c in cuts: share[c['footage']] = share.get(c['footage'], 0) + c['frames']
body = total - 720
plan = {'schemaVersion': 1, 'timing': 'measured-and-asr-aligned', 'totalFrames': total, 'bodyFrames': body, 'fps': FPS, 'leadSeconds': LEAD, 'scenes': scenes, 'cuts': cuts, 'layers': layers,
        'ratioPolicy': 'reality-check-no-ratio-v1 (reported only)', 'measuredShare': {k: round(v / body, 4) for k, v in share.items()}, 'heldFrames': sum(c['holdFrames'] for c in cuts), 'humanWholeListening': 'pending'}
save(O / 'edit-plan.json', plan); save(O / 'unity-runs.json', [{'class': k, 'mode': 'full', 'out': 'full', 'shots': v} for k, v in runs.items()])
print(json.dumps({'durationSeconds': round(total / FPS, 2), 'cuts': len(cuts), 'captions': len(captions), 'layers': len(layers), 'heldFrames': plan['heldFrames'], 'share': plan['measuredShare']}, ensure_ascii=False))
