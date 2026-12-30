"""Verify one completed 115 capture under the catalog lease. No Unity launch.

--verify sand115 KEY or --verify drop115 KEY. All new poses are checked.
Contact sheets show selected 375px guide samples. They do not attest to
continuous playback, narration sync or visual acceptance.
"""
from io import BytesIO
import json
import sys

from PIL import Image, ImageDraw

import capture115 as cap
import check_drop115 as water
import checks115 as sand
import guide_drop115 as guide
import guide115_v2 as marks
from prep115 import document, require
from series import D, P, W, disk, guard, read, reserve, sha

Q = cap.Q
LANG = ('ko', 'en')


def provenance(folder, cfg, alive):
    """Require the matching launch, completed child and immutable exit receipt."""
    def record(suffix):
        return document(cap.bind.local(Q/(folder.name+'-'+suffix+'.json'), D))
    attempt, a = record('attempt')
    proc, b = record('child')
    end, c = record('exit')
    require(cap.encoded(attempt) == cap.encoded(cfg) and proc['launch'] == a
            and type(proc['pid']) is int and proc['pid'] > 0 and type(proc['created']) in (int, float)
            and proc['created'] > 0 and not alive(dict(pid=proc['pid'], createTime=proc['created'])),
            'Different request or active Unity child')
    require(end['child'] == b and type(end['exitCode']) is int and end['exitCode'] == 0
            and end['count'] == cfg['count'] and end['nativeAuditPending'] is True,
            'No matching successful exit')
    return dict(attempt=a, childRecord=b, exitRecord=c, trace=end['trace'])


def sand_trace(line):
    sample = json.loads(line, object_pairs_hook=cap.prep.catalog.unique)
    require(all(type(sample[k]) is int for k in ('frame', 'panel', 'id', 'tick', 'view')), 'Sand clock')
    for board in sample['boards']:
        require(all(type(board[k]) is bool for k in ('open', 'gap', 'water', 'ready', 'done', 'dot'))
                and all(type(board[k]) is int for k in
                        ('turn', 'cell', 'visits', 'processing', 'processed', 'skipped', 'moves'))
                and all(type(i) is int for k in ('order', 'following') for i in board[k])
                and all(type(board[k]) in (int, float) for k in ('x', 'y', 'scale'))
                and all(type(v) in (int, float) for k in ('grain', 'gate', 'drawer', 'origin', 'last')
                        for v in board[k]), 'Malformed sand panel')
    return sample


def measure(row, frame, lines):
    if row['view'] == 12:
        require(len(lines) == 1, 'D12 needs three boards in one sample')
        sample = water._trace(lines[0])
        water.drop.match(row, frame, sample)
        return sample, dict(floor=[b['floorCount'] for b in sample['boards'][1:]])
    pair = [sand_trace(line) for line in lines]
    boards = sand.match(row, frame, pair)
    if row['view'] == 10:
        require(abs(boards[1]['grain'][1]-boards[2]['grain'][1]) <= .05, 'Side-by-side heights differ')
    return pair, dict(boards=boards)


def captions(row, lang):
    """Mirror the actual header/footer and side widths of the 984px panel."""
    if row['view'] == 12:
        labels = list(zip(water.drop.captions(row, lang), (39, 38, 38), (860, 395, 395), strict=True))
    else:
        top, bottom = marks.captions(row, lang)
        columns = marks.columns(row, lang)
        labels = [(top, 39, 860)]
        labels.extend([(k, 38, 395) for k in columns] if columns else [(bottom, 38, 860)])
        for j, (k, v) in enumerate(marks.sides(row, lang)):
            labels.extend([(k, 45, 214 if j == 0 and row['view'] in (4, 5, 6) else 285), (v, 60, 285)])
    for text, size, width in labels:
        x, _, right, _ = marks.font(size).getbbox(text)
        require(right-x <= width, f'{lang} guide exceeds {width}px: {text}')
    return [text for text, _, _ in labels]


def samples(rows):
    """Inspect both sides of changes as well as the beginning, middle and end."""
    groups = {}
    result = set()
    previous = None
    for i, row in enumerate(rows):
        groups.setdefault(row['id'], []).append(i)
        if row['view'] == 12:
            state = (row['id'], row['turn'], row['door'] == 1)
        else:
            b = marks.expected(row)
            state = (row['id'], b['op'], b['cell'], b['dot'], b['open'], b['done'], marks.moving(b))
        if previous is not None and previous != state:
            result.update((i-1, i))
        previous = state
    for ids in groups.values():
        result.update((ids[0], ids[len(ids)//2], ids[-1]))
    return result


def save_page(root, items, sheets):
    """One row of labels outside the phone view. Never overwrite a prior sheet."""
    for lang in LANG:
        sheet = Image.new('RGB', (3*375, ((len(items)+2)//3)*409), marks.DARK)
        pen = ImageDraw.Draw(sheet)
        for j, (info, views) in enumerate(items):
            x, y = (j%3)*375, (j//3)*409
            pose = info['pose']
            caption = f"{info['frame']:04}    D{pose['view']}    #{info['cue']}    t{pose['tick']}"
            pen.text((x+20, y+3), caption, font=marks.font(19), fill=marks.MINT)
            sheet.paste(views[lang], (x, y+34))
        name = f"{root.name}-{lang}-{items[0][0]['frame']:04}-{items[-1][0]['frame']:04}.png"
        path = cap.bind.local(Q/name, D)
        buf = BytesIO()
        sheet.save(buf, format='PNG', compress_level=3)
        raw = buf.getvalue()
        if not path.exists():
            with path.open('xb') as stream:
                stream.write(raw)
        require(sha(path) == cap.digest(raw), 'Different existing sheet '+name)
        sheets[name] = cap.digest(raw)


def cue_map(bank):
    """Return lesson IDs, never the overlapping D4 and D12 model IDs."""
    index = {}
    for cue, route in bank['route'].items():
        require(len(route) == 61, 'Expected a full cue clock')
        for tick, (kind, frame) in enumerate(route):
            if kind == 'pilot':
                continue
            require(kind == 'new' and bank['poses'][frame]['tick'] == tick and frame not in index,
                    'Unexpected new frame mapping')
            index[frame] = int(cue)
    require(set(index) == set(range(len(bank['poses']))), 'Unbound pose')
    return index


def audit(folder, cfg, bank, evidence, active):
    trace = (folder/'trace.jsonl').read_bytes()
    require(cap.digest(trace) == evidence['trace'], 'Trace changed after capture')
    lines = trace.decode('utf-8-sig').splitlines()
    rows, stride = bank['poses'], bank['stride']
    require(len(lines) == len(rows)*stride == cfg['count']*cfg['stride']
            and cap.digest(cap.encoded(bank['route'])) == cfg['routing'], 'Different clock')
    selected, cues = samples(rows), cue_map(bank)
    frames, checks, flags, sheets, pending, shown = {}, [], [], {}, [], []
    for i, row in enumerate(rows):
        if i % 64 == 0:
            active()
        name = f'{i:05}.png'
        try:
            native, info = measure(row, i, lines[i*stride:(i+1)*stride])
            info.update(frame=i, pose=row, cue=cues[i], captions={l: captions(row, l) for l in LANG})
            raw = cap.bind.local(folder/name, D).read_bytes()
            frames[name] = cap.digest(raw)
            rgb = water.decode(raw)
        except (ValueError, KeyError, TypeError, IndexError, OSError, SyntaxError) as exc:
            raise ValueError(f'{folder.name}/{name}: {exc}') from exc
        try:
            info['pixels'] = water.visible(rgb, row) if stride == 1 else sand.visible(rgb, row, native)
        except ValueError as exc:
            flags.append([i, str(exc)])
            info['pixels'] = None
            selected.add(i)
        checks.append(info)
        if i in selected:
            image = Image.fromarray(rgb)
            views = {l: guide.phone(guide.panel(image, row, native, l, frame=i)) for l in LANG}
            pending.append((info, views))
            shown.append(i)
            if len(pending) == 9:
                save_page(folder, pending, sheets)
                pending = []
    if pending:
        save_page(folder, pending, sheets)
    return dict(n=115, bank=cfg['bank'], inputs=cfg, capture=folder.as_posix(), **evidence,
                count=len(rows), checks=checks, flags=flags, ok=not flags, frames=frames, sheets=sheets,
                guideFrames=shown, phoneWidth=375, prop=cfg['prop'], done=sha(folder/'done.txt'),
                traceCompared=True, verifiedChildExited=True, allNewPngChecked=True, pilotHashesChecked=True,
                guideSamplesOnly=True, visualReview=False, continuousPlayback=False, voiceTimed=False,
                humanApproved=False, gameplayReviewed=False, finalCapture=False, videoComplete=False)


def source_pins():
    return {s: sha(P/s) for s in ('check_capture115.py', 'check_drop115.py', 'checks115.py', 'guide115.py',
                                  'guide115_v2.py', 'guide_drop115.py')}


def verify(name, expected):
    data = cap.layout()
    key, cfg, _, _ = cap.prepare(name, data=data)
    require(key == expected, 'Use the inspected capture key')
    folder = cap.bind.local(W/(name+'-'+key), D)
    destination = cap.bind.local(Q/(folder.name+'-check.json'), D)
    require(not destination.exists(), 'Inspect existing verification first')
    disk()
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not any(W.glob('*-wait.json'))
            and not g.busy_reason(), 'Busy resource or editor')
    with reserve('verify-'+folder.name):
        worker = read(W/'worker.json')
        def active():
            cap.ready(g, worker)
        active()
        pins = source_pins()
        evidence = provenance(folder, cfg, g.alive)
        cap.receipt(folder, cfg)
        font = sha(marks.FONT)
        require(font == read(cap.bind.RAW['sand'])['inputs']['font'], 'Changed guide font')
        cap.pilot_files(cfg, active)
        report = audit(folder, cfg, data[2][name], evidence, active)
        active()
        require(cap.prepare(name)[1] == cfg and source_pins() == pins and sha(marks.FONT) == font
                and provenance(folder, cfg, g.alive) == evidence and sha(folder/'trace.jsonl') == evidence['trace'],
                'Inputs changed during verification')
        cap.receipt(folder, cfg)
        active()
        report.update(verifier=pins, font=font)
        cap.windows.save_new(destination, report)
        print(destination, sha(destination), 'flags', len(report['flags']), report['flags'][:3], flush=True)
        require(report['ok'], 'Inspect flagged frames before proceeding')
        return report


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] != '--verify':
        raise SystemExit('Use --verify sand115|drop115 KEY after a matching completed capture')
    verify(*sys.argv[2:])
