"""Frame-exact edit plan from measured narration.

Per narration paragraph: which footage is shown (OpenAI's published demo videos, the
game's official trailer, or our own recordings of the quoted pages) and which
explanation layers are drawn over it (see overlay_render.py). Captions follow
boxed-white-forest-v1 at (960, 970) with one emphasized span per cue.
Cue times come from the aligned captions: a layer appears when its keyword is spoken.
"""
from pathlib import Path
import json, math, re, hashlib, sys
from PIL import ImageFont
R = Path(__file__).resolve().parents[3]; P = R / 'projects/gpt-ada-game-dev-claims'; O = P / 'production/local/edit'; O.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlay_render as ov
def read(p): return json.loads(p.read_text(encoding='utf8'))
def save(p, v): p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
project = read(P / 'project.json'); tts = project['tts']; N = R / tts['outputDir']; STEM = tts['filenameStem']
timing = read(N / f'{STEM}.timing.json'); assert timing.get('alignment'), 'Run review-voice.py (ASR + alignment) first'
script = read(P / 'script/narration.ko.json'); aliases = read(P / 'script/pronunciation.json')['aliases']
recordings = read(P / 'sources/recordings.json')['recordings']; official = read(P / 'sources/official-media.json')['media']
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
    fits = [i for i in range(1, len(words)) if max(width(i)) <= 1570]; assert fits, text
    clause = [i for i in fits if words[i - 1][-1] in ',.?' and min(width(i)) >= 0.3 * max(width(i))]
    split = min(clause or fits, key=lambda i: abs(width(i)[0] - width(i)[1]))
    return ' '.join(words[:split]) + '\n' + ' '.join(words[split:])
def stamp(s, ass=False):
    scale = 100 if ass else 1000; t = round(s * scale); h, t = divmod(t, 3600 * scale); m, t = divmod(t, 60 * scale); sec, ms = divmod(t, scale)
    return f'{h}:{m:02d}:{sec:02d}.{ms:02d}' if ass else f'{h:02d}:{m:02d}:{sec:02d},{ms:03d}'
def seconds(s): h, m, z = s.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(z)
ROLE = {'term': '&H00666B0B', 'result': '&H00377F1A', 'problem': '&H001823B4'}
KEYWORDS = [('OpenAI Voyager', 'term'), ('GPT-Ada', 'term'), ('프로토타입', 'term'), ('연구 프리뷰', 'term'), ('카오스 피직스', 'term'), ('앞서 해보기', 'term'), ('AI 보조', 'term'), ('주홍글씨', 'problem'),
            ('확인되지 않았', 'problem'), ('알 수 없습니다', 'problem'), ('찾지 못했습니다', 'problem'), ('정확하지 않습니다', 'problem'), ('도둑맞았다', 'problem'), ('베꼈다', 'problem'), ('복제', 'problem'), ('협박', 'problem'), ('조롱', 'problem'), ('낙인', 'problem'), ('어렵습니다', 'problem'),
            ('약 2주', 'result'), ('37만 5천 줄', 'result'), ('약 70개', 'result'), ('다섯 배', 'result'), ('2,800만 달러', 'result'), ('한 시간', 'result'), ('16개', 'result'), ('37개', 'result'), ('4시간', 'result'), ('약 600개', 'result'), ('수십 개', 'result'),
            ('11달러', 'result'), ('20분', 'result'), ('사흘 전', 'result'), ('12월 18일', 'result'), ('12월 17일', 'result'), ('매우 긍정적', 'result'), ('수사 기관', 'term'), ('개성', 'term'), ('사람이었어요', 'term'), ('사람이 했습니다', 'term'), ('회사의 방향', 'term'), ('초기 파트너', 'term'), ('아이디어의 개수', 'term')]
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
ko, en = cues('ko'), cues('en'); assert len(ko) == len(en)
# A cue must not end on a word that belongs to the next clause: that word moves to the next cue, and the boundary
# moves to the moment the word is spoken (Whisper word time of the same narration file).
REGROUP = ['만들어', '생성형', '생성형']
scene_start = {}
for e in timing['entries']: scene_start.setdefault(e['scene_id'], e['start'] + LEAD)
spoken = [(scene_start[p.stem] + w['timestamp'][0], w['text'].strip()) for p in sorted((N / 'asr').glob('*.json')) for w in read(p)['words']]
moved = []; todo = list(REGROUP)
for i in range(len(ko) - 1):
    text = ' '.join(ko[i][2])
    if todo and text.endswith(' ' + todo[0]) and i not in [m['cue'] - 1 for m in moved]:
        word = todo.pop(0); near = [t for t, w in spoken if w.strip('.,') == word and ko[i][1] - 1.5 <= t <= ko[i][1] + 0.2]; assert len(near) == 1, (word, ko[i], near)
        cut = round(near[0] - 0.02, 3); assert ko[i][0] + 1.0 < cut < ko[i][1]
        ko[i][2] = [text[:-len(word)].rstrip()]; ko[i + 1][2] = [word + ' ' + ' '.join(ko[i + 1][2])]
        for rows in (ko, en): rows[i][1] = cut; rows[i + 1][0] = cut
        moved.append({'cue': i + 1, 'word': word, 'boundary': cut})
assert not todo, todo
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
KIND = {'O': 'OpenAI 공개 영상', 'T': '게임 공식 트레일러', 'RO': 'OpenAI 발표 페이지 · 직접 녹화', 'RS': '스팀 상점 페이지 · 직접 녹화', 'RA': '기사 화면 · 직접 녹화', 'RG': 'GitHub 저장소 · 직접 녹화', 'RX': '개발자 X 게시물 · 직접 녹화'}
def kind_of(src):
    tag, name = src.split(':')
    if tag == 'O': return 'T' if name == 'spgp-trailer' else 'O'
    return 'RO' if name.startswith(('voyager', 'gamedev')) else 'RS' if name.startswith('steam') else 'RG' if name == 'jillclimb' else 'RX' if name == 'x-rozz' else 'RA'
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
used = {}  # official clip -> list of (start, end) already shown, to forbid repeats
cuts, layers, chip_runs = [], [], []; last_mark = None
define_span = {}  # chip title -> [(in, out)] of its definition cards (the chip takes the card's place when it leaves)
# A recording may be shown as its article column only (a plain crop, centred on the page's own background colour).
VIEW = {'insider-paradox': {'width': 1280, 'color': '0x161616', 'note': 'cropped to the article column; the side column of unrelated article links is left out'}}
def fit_filter(w, h):
    if (w, h) == (1920, 1080): return 'fps=60,setsar=1'
    return 'fps=60,scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1'
for s in scenes:
    sid = s['id']
    for j, spec in enumerate(PLAN[sid]):
        a, b = para[(sid, j)]; clips = spec['clips']; shares = sum(c['share'] for c in clips); x = a
        for k, c in enumerate(clips):
            y = b if k == len(clips) - 1 else a + round((b - a) * sum(q['share'] for q in clips[:k + 1]) / shares); frames = y - x; need = frames / FPS
            tag, name = c['src'].split(':'); cut = {'scene': sid, 'paragraph': j + 1, 'startFrame': x, 'frames': frames, 'source': c['src'], 'kind': KIND[kind_of(c['src'])]}
            if tag == 'O':
                m = official[name]; at = c['at'] if c['at'] is not None else used[name][-1][1]; assert at + need <= m['duration'] - 0.03, (sid, j + 1, name, at, need, m['duration'])
                for (p, q) in used.get(name, []): assert at >= q - 0.01 or at + need <= p + 0.01, ('repeated footage', sid, j + 1, name, at, at + need, p, q)
                used.setdefault(name, []).append((at, at + need))
                cut.update(sourceFile=m['file'], sourceSha256=m['sha256'], sourceStart=round(at, 3), holdFrames=0, filter=fit_filter(m['width'], m['height']), footage='official-announcement-media' if name != 'spgp-trailer' else 'official-game-trailer')
            else:
                rec = recordings[name]; view = VIEW.get(name); dx = (1920 - view['width']) // 2 if view else 0
                shift = lambda ls: [dict(l, x=l['x'] + dx) for l in ls]
                if 'mark' in c:
                    mk = next(q for q in rec['marks'] if q.get('found') and q['text'].startswith(c['mark'])); at = mk['start'] - 0.25; avail = mk['end'] - at - 0.1
                    assert not view or all(l['x'] + l['w'] <= view['width'] for l in mk['lines']), (name, mk['lines']); cut.update(mark={'text': mk['text'], 'lines': shift(mk['lines']), 'stable': mk.get('stable')})
                    if last_mark and last_mark[0] == (name, mk['text']) and cuts[-1]['source'] == c['src'] and cuts[-1].get('mark', {}).get('text') == mk['text'] and cuts[-1]['startFrame'] + cuts[-1]['frames'] == x:
                        at = mk['end'] - 0.2; avail = 0.1; last_mark[1]['tOut'] = round(y / FPS - 0.05, 3); cut['continuesPreviousShot'] = True
                    else:
                        t0 = x / FPS + 0.7; layers.append({'fn': 'marks', 'a': [shift(mk['lines'])], 'k': {}, 'tIn': round(t0, 3), 'tOut': round(y / FPS - 0.05, 3), 'scene': sid, 'paragraph': j + 1})
                        last_mark = ((name, mk['text']), layers[-1])
                    use = min(avail, need)
                else:
                    at = c['at']; avail = rec['duration'] - at - 0.1; use = min(avail, need)
                cut.update(sourceFile=rec['file'], sourceSha256=rec['sha256'], sourceStart=round(at, 3), holdFrames=frames - round(use * FPS), filter=(f"crop={view['width']}:1080:0:0,pad=1920:1080:{dx}:0:color={view['color']},fps=60,setsar=1" if view else 'fps=60,setsar=1'), footage='own-browser-recording', url=rec['url'])
                if view: cut['view'] = view['note']
            cuts.append(cut); x = y
        # explanation layers of this paragraph
        def until_time(n): return para[(sid, j + n)][1] / FPS - 0.12
        def span(e):
            t0 = cue_time(sid, j, e['cue']); t1 = cue_time(sid, j, e['end']) - 0.12 if e.get('end') is not None else until_time(e.get('until', 0)); return round(t0, 3), round(t1, 3)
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
            else: add(e['fn'], e['a'], e['k'], *span(e))
cuts.sort(key=lambda c: c['startFrame']); at = 120
for i, c in enumerate(cuts): assert c['startFrame'] == at, (i, c, at); at += c['frames']; c['endFrame'] = at; c['id'] = f'cut-{i + 1:03d}'
assert at == total - 600, (at, total - 600)
# topic chip: title from the plan (inherited), sub-line = what kind of picture is on screen
title = None; run = None
for c in cuts:
    spec = PLAN[c['scene']][c['paragraph'] - 1]
    if 'chip' in spec: title = spec['chip']
    key = (title, c['kind']) if title else None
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
save(O / 'edit-plan.json', plan)
print(json.dumps({'durationSeconds': round(total / FPS, 2), 'cuts': len(cuts), 'captions': len(captions), 'layers': len(layers), 'heldFrames': plan['heldFrames'], 'share': plan['measuredShare']}, ensure_ascii=False))
