"""Upload receipt without scripts: ids, languages, page states, file hashes. usage: receipt.py <states.txt>
states.txt holds one line per video from the language page: "<id> <rows> es:<state>|pt:<state>|..." """
import hashlib, json, re, sys
from pathlib import Path
O = Path('E:/YamyamProduction/dub-tracks/shorts50'); L = ['es', 'pt', 'fr', 'de', 'it', 'ru', 'zhs', 'ja', 'en']
S = {'게시됨': 'published', '초안': 'automatic draft', '처리 실패': 'failed', '처리': 'processing', '–': 'none'}
norm = lambda t: next((v for k, v in S.items() if t.strip().startswith(k)), t.strip())
states = {}
for line in open(sys.argv[1], encoding='utf8'):
    m = re.match(r'(\S{11}) \d+ (.*)', line.strip())
    if m: states[m[1]] = {k: norm(v) for k, v in (p.split(':', 1) for p in m[2].split('|'))}
mix = {l: json.loads((O / f'output/mix-{l}.json').read_text()) for l in L}; rows = []; count = {}
for e in sorted(mix['es']):
    i = mix['es'][e]['id']; st = states[i]; files = {}
    for l in L:
        r = mix[l].get(e)
        if not r: continue
        assert hashlib.sha256((O / f'output/{l}/{r["file"]}').read_bytes()).hexdigest() == r['sha256'], (e, l)
        files[l] = {'state': st[l], 'sha256': r['sha256'], 'seconds': r['seconds'], 'lufs': r['lufs']}; count[st[l]] = count.get(st[l], 0) + 1
    rows.append({'episode': e, 'id': i, 'automatic': {l: f'automatic {st[l]}'.replace('automatic automatic', 'automatic') for l in ('en', 'ja') if l not in files}, 'tracks': files})
out = {'rule': 'upload-dub-tracks-v1', 'checkedOn': '2027-01-02', 'method': 'language page of every video opened again after the upload', 'heardByAPerson': False,
       'source': 'the videos were downloaded from Studio with the approval of the user, the Korean voice was taken out (Demucs 4.1.0, model 955717e8)',
       'automaticDubs': 'the 46 English, 9 Japanese and 44 Indonesian drafts were published on 2027-01-02 with the approval of the user; the Indonesian dub of tocRD4fGhJ0 and KcnUqy8tcfI failed at YouTube and was left alone, oB_8gFIoCEM and ban2SRQGyws have none; none was deleted; nobody has checked how they sound',
       'replacedWithApproval': '12 of our tracks that stayed at 95% for 26 hours (same files uploaded again) and the 2 failed automatic Japanese dubs of s08 and s12 (own voice instead), 2026-12-30', 'trackStates': count, 'videos': rows}
Path(__file__).with_name('upload-receipt-20261229.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
print(count, len(rows)); print('not published:', [(r['episode'], l, t['state']) for r in rows for l, t in r['tracks'].items() if t['state'] != 'published'])
