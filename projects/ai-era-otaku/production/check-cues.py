"""Before any timing exists: does every cue word of the scene plan stand inside one caption of its paragraph, and in speaking order?"""
import sys, json, re
from pathlib import Path
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; sys.path[:0] = [str(R / 'qwen3-tts'), str(P / 'production')]
from align_project_subtitles import partition_fixed
import align_project_subtitles as al
from scene_plan import PLAN
split = al.split_caption
ko = json.loads((P / 'script/narration.ko.json').read_text(encoding='utf8'))['scenes']; en = json.loads((P / 'script/narration.en.json').read_text(encoding='utf8'))['scenes']; aliases = json.loads((P / 'script/pronunciation.json').read_text(encoding='utf8'))['aliases']
def display(s):
    for c, sp in sorted(aliases.items(), key=lambda p: len(p[1]), reverse=True): s = re.sub(r'(?<![가-힣A-Za-z0-9])' + re.escape(sp), lambda _: c, s)
    return s
bad = 0
for s, e in zip(ko, en):
    for j, (line, eng) in enumerate(zip(s['lines'], e['lines'])):
        n = max(len(split(line, 32)), len(split(eng, 46))); caps = [display(' '.join(x.split())) for x in partition_fixed(line, 32, n)]; full = ' '.join(caps); spec = PLAN[s['id']][j]; w = f"{s['id']}-{j + 1}"
        def at(c): return next((sum(len(q) + 1 for q in caps[:i]) + t.index(c) for i, t in enumerate(caps) if c in t), None)
        def need(c, why):
            global bad
            if isinstance(c, str) and at(c) is None: bad += 1; print(w, why, repr(c), '| captions:', ' / '.join(caps))
        last = -1
        for c in spec['clips']:
            need(c.get('to'), 'to'); need(c['hit'][1] if c.get('hit') else None, 'hit'); [need(v, 'demo') for v in c.get('p', {}).values()]
            p = at(c['to']) if isinstance(c.get('to'), str) else None
            if p is not None:
                if p <= last: bad += 1; print(w, 'clips out of order at', c['to'])
                last = p
        def walk(o):
            global bad
            for k, v in o.items():
                if k == 'cue' or k == 'end' and not o.get('until'): need(v, k)
                elif k == 'end' and isinstance(v, str) and v not in display(' '.join(s['lines'][j + o['until']].split())): bad += 1; print(w, 'end word not found', v)
                elif k == 'cues': [need(c, 'step') for c in v]
                elif k == 'rows' and o['fn'] == 'LIST': [need(r[1], 'list') for r in v]
                elif k == 'cells': [walk(x) for x in v]
                elif k in ('left', 'right') and o['fn'] == 'COLUMNS': need(v[2], 'column')
            a, b = o.get('cue'), o.get('end')
            if not o.get('until') and isinstance(a, str) and isinstance(b, str) and at(a) is not None and at(b) is not None and at(b) <= at(a): bad += 1; print(w, 'ends before it starts', a, b)
        for o in spec.get('over', []): walk(o)
print('problems', bad)
if '--captions' in sys.argv:
    for s, e in zip(ko, en):
        for j, (line, eng) in enumerate(zip(s['lines'], e['lines'])):
            n = max(len(split(line, 32)), len(split(eng, 46))); print(f"{s['id']}-{j + 1}", ' / '.join(display(' '.join(x.split())) for x in partition_fixed(line, 32, n)))
