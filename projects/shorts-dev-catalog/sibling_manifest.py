"""Read-only reconciliation of local Claude packages. No render, board or delivery writes.

scan([117]) checks one package. scan() streams the entire in-scope set serially.
verified means file/metadata consistency only, never the catalog's three reviews.
"""
import hashlib
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
SIBLING = PROJECT.parent / 'shorts-dev-claude'
ROOT = Path('D:/YamyamProduction/shorts-dev-claude/v1')
STATUS = ROOT.parents[1] / 'shorts-dev-catalog/v1/output/status.json'
QUEUE = 'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
EXCLUSIONS = '06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef'
SCOPE = range(13, 205)
FILES = ('captioned.mp4', 'clean.mp4', 'cover.jpg', 'player.html', 'ko.srt', 'en.srt',
         'title.ko.txt', 'title.en.txt', 'description.ko.txt', 'description.en.txt')
CHECKS = ('decode-pts-audio-integrity', 'loudness-and-level-continuity',
          'final-mix-asr', 'caption-cut-overlay-sheets')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate key')
    return obj


def document(path):
    raw = path.read_bytes()
    return json.loads(raw, object_pairs_hook=unique), hashlib.sha256(raw).hexdigest()


def numbers_in_scope(values):
    result = list(values)
    require(all(type(n) is int and n in SCOPE for n in result), 'episode outside 013–204')
    require(len(set(result)) == len(result), 'duplicate episode')
    return sorted(result)


def index(rows):
    numbers_in_scope(row['n'] for row in rows)
    return {row['n']: row for row in rows}


def scope():
    queue, digest = document(PROJECT / 'queue.json')
    exclusions, proof = document(PROJECT / 'external-completions.json')
    require(digest == QUEUE == exclusions['queue'] and proof == EXCLUSIONS, 'catalog pins changed')
    entries = index(queue['entries'])
    old = index(exclusions['episodes'])
    claims = index(document(SIBLING / 'claims.json')[0]['claims'])
    status = document(STATUS)[0]
    ready = numbers_in_scope(status['newReady'])
    pending = numbers_in_scope(status['remaining'])
    require(list(entries) == list(SCOPE) == queue['new'], 'queue order')
    require(list(old) == status['excludedClaude'] and sorted(ready + pending + list(old)) == list(SCOPE),
            'catalog coverage')
    require(old.keys().isdisjoint(claims), 'claim overlaps historical exclusion')
    for n, row in {**old, **claims}.items():
        require(row['code'] == entries[n]['code'], f'{n} claim code')
    records = {int(p.stem) for p in (SIBLING / 'records').glob('*.json')
               if re.fullmatch('[0-9]{3}', p.stem) and int(p.stem) in SCOPE}
    return entries, old, claims, records, pending


def checked_file(root, relative):
    path = root / relative
    require(path.resolve(strict=True).is_relative_to(root.resolve(strict=True)), 'outside package')
    require(path.is_file() and path.stat().st_size > 0, f'empty {path.name}')
    return path


def stamp(frame):
    seconds, millis = divmod(round(frame * 1000 / 60), 1000)
    return f'{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02},{millis:03}'


def check_timeline(plan, record, edit, text):
    lines, cues, frames = plan['lines'], edit['cues'], record['frames']
    require(len(cues) == len(lines) == record['cues'] and 0 < record['takes'] <= len(cues), 'cue count')
    require(type(frames) is int and frames == edit['frames'] and record['seconds'] == round(frames / 60, 3),
            'duration')
    runs = []
    subtitles = {'ko': [], 'en': []}
    cursor = 0
    for i, (cue, line) in enumerate(zip(cues, lines), 1):
        start, end, key = cue['a'], cue['b'], cue['shot']
        require(cue['id'] == line['id'] == i and key == line['shot'], f'cue identity {i}')
        require(type(start) is int and type(end) is int and start == cursor < end, f'cue timing {i}')
        cursor = end
        if not runs or key != runs[-1][0]:
            runs.append([key, plan['shots'][key]['type'], start, end])
        else:
            runs[-1][-1] = end
        for lang, blocks in subtitles.items():
            words = re.sub(r'\{[a-z]\|([^}]*)\}', r'\1', line[lang])
            require(words.strip(), f'empty {lang} cue {i}')
            blocks.append(f'{i}\n{stamp(start)} --> {stamp(end)}\n{words}')
    require(cursor == frames and len(set(r[0] for r in runs)) == len(runs), 'shot continuity')
    require(edit['shots'] == record['shots'] and
            runs == [[s['shot'], s['type'], s['a'], s['b']] for s in record['shots']], 'shot map')
    require({r[1] for r in runs} == {'game', 'demo'}, 'game and demonstration required')
    game_frames = sum(b - a for _, kind, a, b in runs if kind == 'game')
    require(round(game_frames / frames, 4) == record['gameShare'], 'game share')
    for lang, blocks in subtitles.items():
        require(text[lang + '.srt'].strip() == '\n\n'.join(blocks), lang + ' cue text or clock')


def check_review(row, record, report, review):
    checks = report['checks']
    require([item['checkId'] for item in checks] == list(CHECKS), 'check order or missing check')
    row['checks'] = {v['checkId']: v['status'] for v in checks}
    row['humanListening'] = report['humanListening']
    require(all(v['status'] == 'pass' for v in checks[:3]), 'technical checks')
    require(checks[3]['status'] in ('pending-review', 'pass'), 'visual check issue')
    for kind in ('captioned', 'clean'):
        name = kind + '.mp4'
        item = checks[0]['evidence'][name]
        require(report[kind + 'Sha'] == row['files'][name], 'review hash ' + name)
        require(item['frames'] == record['frames'] and abs(item['duration'] - record['frames'] / 60) < .001
                and (item['video'], item['audio'], item['pix']) == ('h264', 'aac', 'yuv420p')
                and item['decodeErrors'] == '', 'decode evidence ' + name)
    levels = checks[1]['evidence']
    require(-17 <= levels['lufs'] <= -15 and levels['truePeakDbfs'] <= -1, 'loudness')
    asr = checks[2]['evidence']
    path = checked_file(review, 'final-mix-asr.json')
    require(Path(asr['file']) == path and not asr['low'], 'final mix scope')
    speech, row['asrSha'] = document(path)
    require(len(speech['takes']) == record['takes'] and speech['mean'] == asr['mean'], 'ASR evidence')
    images = checks[3]['evidence']
    expected = [f'sheet-{i+1:02}.jpg' for i in range((record['cues'] + 11) // 12)]
    require(images['sheets'] == expected and images['mobile'] == 'mobile-375.jpg', 'visual sample list')
    row['samples'] = [checked_file(review, name).as_uri() for name in expected + [images['mobile']]]


def compare_plan(row):
    if row['planSha'] != row['recordedPlanSha']:
        row['holds'].append('planSha differs from record')
    if row['editPlanSha'] != row['recordedPlanSha']:
        row['holds'].append('edit planSha differs from record')


def audit_package(row, old):
    n = row['n']
    key = f'{n:03}'
    output, review = ROOT / 'output' / key, ROOT / 'review' / key
    record, row['recordSha'] = document(checked_file(SIBLING, f'records/{key}.json'))
    plan, row['planSha'] = document(checked_file(SIBLING, f'plans/{key}.json'))
    edit, row['editSha'] = document(checked_file(ROOT, f'work/{key}/edit.json'))
    report, row['checksSha'] = document(checked_file(ROOT, f'review/{key}/checks.json'))
    require(n == plan['n'] == record['n'] == edit['ep'] == report['ep'] and
            row['code'] == record['code'] == plan['code'] and row['refs'] == plan['reference']['codes'],
            'episode or reference mismatch')
    require(Path(record['output']) == output and output.resolve().parent == (ROOT/'output').resolve(),
            'output location')
    require(record['producedBy'] in ('Claude', 'Claude (Fable 5.2)'), 'producer')
    require(all(record[k] == plan[k] and record[k] for k in ('game', 'title', 'question', 'payoff')), 'copy')
    row.update(game=plan['game'], gameKo=plan['gameKo'], title=record['title']['ko'],
               frames=record['frames'], seconds=record['seconds'], cues=record['cues'],
               recordedPlanSha=record['planSha'], editPlanSha=edit['planSha'])
    compare_plan(row)
    require(set(record['files']) == set(FILES), 'expected ten delivery files')
    text = {}
    for name in FILES:
        path = checked_file(output, name)
        expected = record['files'][name]
        before = path.stat()
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        row['files'][name] = digest
        after = path.stat()
        if (before.st_size != expected['bytes'] or after.st_size != before.st_size
                or before.st_mtime_ns != after.st_mtime_ns or digest != expected['sha256']):
            row['holds'].append('file differs ' + name)
        if path.suffix in ('.srt', '.txt', '.html'):
            text[name] = path.read_text('utf-8-sig')
    require(row['files']['clean.mp4'] != row['files']['captioned.mp4'], 'identical video pair')
    require(record['cover']['sha256'] == row['files']['cover.jpg']
            and record['cover']['shot'] in {s['id'] for s in record['sources']}, 'game cover')
    for lang in ('ko', 'en'):
        require(text[f'title.{lang}.txt'].strip() == plan['title'][lang], 'title ' + lang)
        desc = text[f'description.{lang}.txt'].strip()
        require(desc.startswith(plan['description'][lang].strip()) and
                desc.endswith('Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'),
                'description or credit ' + lang)
    require(all('"' + f + '"' in text['player.html'] for f in ('captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt', 'cover.jpg')),
            'player links')
    if old:
        require((row['recordSha'], row['planSha'], row['files']['captioned.mp4'], row['files']['clean.mp4']) ==
                (old['record'], old['plan'], old['captioned'], old['clean']), 'historical pins')
    check_review(row, record, report, review)
    check_timeline(plan, record, edit, text)


def finalize(rows):
    seen = {}
    for row in rows.values():
        for kind in ('captioned.mp4', 'clean.mp4'):
            digest = row['files'].get(kind)
            if digest and digest in seen:
                other = seen[digest]
                row['holds'].append(f"same video as {other['n']}")
                other['holds'].append(f"same video as {row['n']}")
            elif digest:
                seen[digest] = row
    for key, row in rows.items():
        row['verified'] = not row['holds']
        row['links'] = {name: (ROOT/'output'/key/name).as_uri() for name in FILES} if row['verified'] else {}


def scan(numbers=None):
    """Return per-episode evidence and scope counts. No side effects or hidden cache."""
    entries, old, claims, records, pending = scope()
    known = records.union(old, claims)
    selected = sorted(known) if numbers is None else numbers_in_scope(numbers)
    require(known.issuperset(selected), 'not a sibling package')
    rows = {}
    for n in selected:
        item = entries[n]
        row = dict(n=n, code=item['code'], refs=item['refs'], historical=n in old, files={},
                   holds=[], checks={}, reviewComplete=False)
        rows[f'{n:03}'] = row
        if n not in old and (n not in claims or n not in pending):
            row['holds'].append('unclaimed or overlapping production')
        try:
            audit_package(row, old.get(n))
        except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as error:
            row['holds'].append(str(error))
    finalize(rows)
    summary = dict(queue=QUEUE, exclusions=EXCLUSIONS, scanned=len(rows), fullScope=numbers is None,
                   historical=sorted(old), pendingWithoutRecord=sorted(set(pending)-records),
                   verified=[r['n'] for r in rows.values() if r['verified']],
                   holds={k:r['holds'] for k,r in rows.items() if r['holds']},
                   reviewComplete=False)
    return dict(rows=rows, summary=summary)
