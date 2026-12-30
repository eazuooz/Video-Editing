"""Independent #116 geometry and image review. Never starts Unity.

check(folder) returns a JSON-safe report without writing. --review KEY runs
the same checks under the catalog guard, then saves report.json and bilingual
contact sheets. A passing automatic report still requires visual inspection.
"""
from collections import Counter
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
from struct import pack
import sys

from PIL import Image, ImageDraw
import capture116 as cap
import check_field116_v2 as verify
import field116_v2 as model
import guide116_v2 as guide
import prep116
import score116
from checks116 import require

DRIVER = '421ee33e26f1b248daa9a37ad8033eacb0b39f88ee9df83cf0398ca8e0bef3f1'
ROUTING = 'a2617fa680daf175574e6b290079adea34598deac16a4e26b719aa66f882604a'
COUNT, VERTICES = 1141, 1012268
# Extra boundaries in addition to every native cue focus and each shot's ends.
EDGES = {'D2': [59,61,90,119], 'D3': [60,122,181,241,243,302],
         'D4': [1,30,59], 'D5': [1,29,31], 'D8': [29,31], 'D9': [31],
         'D10': [13,14,26,51,53], 'D11': [30,45,60,68,83],
         'D12': [31,89,90,91], 'D13': [30,59,90,119]}


def expected_path(path):
    root = Path('E:/YamyamProduction/shorts-dev-catalog/v1')
    relative = path.relative_to(cap.D)
    return ('..' not in relative.parts and cap.D.resolve(strict=True) == root
            and path.resolve(strict=True) == root/relative)


def file(path):
    require(expected_path(path), f'Unexpected path {path.name}')
    return path.read_bytes()


def receipts(folder, cfg, alive):
    raw = {s:file(cap.PROOF/(folder.name+'-'+s+'.json')) for s in ('attempt','child','exit')}
    sha = {k:verify.sha(data) for k,data in raw.items()}
    child, done = (json.loads(raw[k]) for k in ('child','exit'))
    require(cap.encoded(json.loads(raw['attempt'])) == cap.encoded(cfg)
            and child['launch'] == sha['attempt'] and type(child['pid']) is int and child['pid'] > 0
            and type(child['created']) in (int,float) and child['created'] > 0
            and not alive(dict(pid=child['pid'], createTime=child['created']))
            and done['child'] == sha['child']
            and type(done['exitCode']) is int and done['exitCode'] == 0
            and done['count'] == cfg['count'] and done['nativeAuditPending'] is True,
            'Wrong launch identity or unsuccessful exit')
    return sha, done


def measure(trace, corners, rows, *, version='v2', selected=None):
    """Validate trace order, both projected cameras and every retained corner."""
    lines = trace.decode('utf-8-sig').splitlines()
    require(len(lines) == len(rows)*2, 'Wrong trace length')
    stream = BytesIO(corners)
    result = {}
    compare = verify.measure if version == 'v2' else verify.base.measure
    for i, row in enumerate(rows):
        if selected is not None and i not in selected:
            # The entire old buffer and trace are SHA-pinned. Skip old shots not reused.
            n = sum(verify.base.header(i,row,j)['vertices'] for j in (0,1))
            stream.seek(16*n, 1)
            continue
        try:
            pair = [json.loads(x) for x in lines[2*i:2*i+2]]
            result[i] = compare(i,row,pair,stream)
        except (ValueError, KeyError, IndexError, OverflowError, TypeError) as err:
            raise ValueError(f'Invalid measurement at native frame {i}: {err}') from err
    require(stream.tell() == len(corners), 'Wrong corner stream length')
    return result


def inspect(folder, i, row, panels, flags, expected=None):
    name = f'{i:05d}.png'
    raw = file(folder/name)
    pin = verify.sha(raw)
    require(expected is None or pin == expected, 'Wrong pilot pixels')
    guide.match(row, panels)
    rgb = verify.decode(raw)
    pixels = None
    try:
        pixels = verify.base.inspect_pixels(rgb, row, panels)
        verify.guides(rgb, row)
    except ValueError as err:
        flags.append(dict(trial=folder.name, frame=i, shot=row['shot'], tick=row['tick'], error=str(err)))
    return dict(trial=folder.name, frame=i, shot=row['shot'], tick=row['tick'],
                panels=panels, pngSha=pin, pixels=pixels)


def pilots(reuse, flags):
    _, reports = prep116.evidence()
    require(Counter(z['source'] for z in reuse) == {'v1':9,'v2':33}, 'Wrong reuse count')
    result = [None]*len(reuse)
    for version, proof in reports.items():
        trial = Path(proof['capture'])
        require(trial == cap.W/trial.name and not proof['flags'], 'Bad pilot path or unresolved flags')
        inputs = [(j, r) for j,r in enumerate(reuse) if r['source'] == version]
        selected = {r['frame'] for _,r in inputs}
        trace, data = (file(trial/name) for name in ('trace.jsonl','corners.f32'))
        require(len(selected) == len(inputs) and verify.sha(trace) == proof['trace']
                and verify.sha(data) == proof['readback'] and len(data) == proof['vertices']*16,
                'Changed pilot trace or repeated source')
        rows = verify.packets() if version == 'v2' else score116.pilot_rows()
        observed = measure(trace, data, rows, version=version, selected=selected)
        for j,r in inputs:
            i = r['frame']
            row = model.packet(r['shot'], r['tick'])
            require(trial.name == r['trial'] and (version == 'v2' or row['field'])
                    and proof['frames'][f'{i:05d}.png'] == r['pngSha']
                    and observed[i] == proof['checks'][i]['panels'], 'Pilot identity or geometry changed')
            if version == 'v2':
                require(rows[i] == row, 'Revised pilot at wrong clock')
            else:
                equivalent(row, dict(rows[i], shot=row['shot']))
            item = inspect(trial, i, row, observed[i], flags, r['pngSha'])
            result[j] = dict(item, source=version)
    return result


def equivalent(row, source):
    """Independent equality check of renderer inputs including the pair turnaround."""
    a, b = row['shot'], source['shot']
    pair, field = {'D4','D5','D13'}, {'D8','D9','D10'}
    same = a == b and row['view'] == source['view']
    require(same or {a,b} <= pair or {a,b} <= field, 'Wrong demonstration')
    keys = ('top bottom active submit segments modes modeStage amount fixed grid lampX '
            'probeX phaseIndex windXZ rootOffsetXZ rootLight flagXYZ poleXYZ flagIndices '
            'primarySurface updatedXYZ templateXYZ indices').split()
    require(all(row.get(k) == source.get(k) for k in keys)
            and (not row['field'] or (row['id'] >= 50) == (source['id'] >= 50))
            and pack('<f',row['shift']) == pack('<f',source['shift']), 'Non-equivalent pose')
    if 'roots' in source:
        for k in ('roots','referenceXYZ','areaBoxes','halfWidth'):
            require(row.get(k) == source.get(k), 'Changed root or mesh layout')


@lru_cache(maxsize=512)
def width(text, size):
    left, _, right, _ = guide.font(size).getbbox(text)
    return right-left


def routes(bindings, fresh, reused):
    groups = {'new':fresh, 'pilot':reused}
    used = set()
    raster_ties = []
    require(set(bindings) == set(model.LAST_TICK), 'Wrong native shots')
    for s, last in model.LAST_TICK.items():
        slots = bindings[s]
        require(len(slots) == last+1, 'Missing local tick')
        previous = None
        for t, ptr in enumerate(slots):
            src, idx = ptr['source'], ptr['frame']
            require(src in groups and type(idx) is int and 0 <= idx < len(groups[src]), 'Invalid route')
            item = groups[src][idx]
            row = model.packet(s,t)
            equivalent(row, model.packet(item['shot'],item['tick']))
            guide.match(row, item['panels'])
            for lang in ('ko', 'en'):
                a, b = guide.captions(row, lang)
                require(width(a, 35) <= 650 and width(b, 36) <= 864,
                        f'Check {lang} label at {s} tick {t}')
            if previous and previous[0] != ptr and previous[1] == item['pngSha']:
                raster_ties.append([s,t-1,t])
            previous = ptr, item['pngSha']
            used.add((src,idx))
    require(len(used) == len(fresh)+len(reused), 'Orphan native sample')
    turn = bindings['D13']
    require(turn == bindings['D4']+bindings['D4'][-2::-1] and turn.count(turn[60]) == 1
            and bindings['D4'][::2] == bindings['D5'][:31]
            and bindings['D8'][-1] == bindings['D9'][0]
            and bindings['D9'][-1] == bindings['D10'][0], 'Duplicate turn or bad join')
    return raster_ties


def check(folder, *, active=lambda: None, alive=None):
    if alive is None:
        alive = cap.guard().alive
    key, cfg, _, settings = cap.prepare()
    folder = Path(folder)
    batch = cap.layout()
    require(folder == cap.native.job_dir(116,key) and expected_path(folder)
            and cap.sha(cap.P/'capture116.py') == DRIVER and cfg['count'] == COUNT
            and cfg['vertices'] == VERTICES and cfg['routing'] == verify.sha(cap.encoded(batch)) == ROUTING
            and cfg['reuse'] == batch['reuse'], 'Unexpected driver, capture or routing')
    identity, done = receipts(folder, cfg, alive)
    for ext, value in settings.items():
        require(file(folder.with_suffix(ext)) == value, 'Wrong native settings '+ext)
    prop, marker, trace, data = (file(folder/k) for k in ('prop.json','done.txt','trace.jsonl','corners.f32'))
    require(marker.decode('utf-8-sig').strip() == f'6000.6.0f1 {COUNT}'
            and verify.sha(prop) == verify.PROP and json.loads(prop)['file'] == settings['.txt'].decode().strip()
            and verify.sha(trace) == done['trace'] and verify.sha(data) == done['corners']
            and len(data) == VERTICES*16, 'Changed native receipt or buffer')
    require(sorted(p.name for p in folder.glob('*.png')) == [f'{i:05d}.png' for i in range(COUNT)],
            'Native frame inventory changed')
    rows = [model.packet(s,t) for s,t in batch['requested']]
    require(len(rows) == COUNT and all(cap.encoded(r) == line for r,line in
            zip(rows, settings['.jsonl'].splitlines(), strict=True)), 'Unexpected shot order')
    measured = measure(trace, data, rows)
    flags = []
    fresh = []
    for i,row in enumerate(rows):
        if i % 64 == 0:
            active()
        fresh.append(inspect(folder,i,row,measured[i],flags))
    active()
    reused = pilots(batch['reuse'],flags)
    ties = routes(batch['bindings'], fresh, reused)
    return dict(n=116, lesson=cap.PIN, capture=folder.as_posix(), verifier=cap.sha(Path(__file__)),
                inputHashes=cfg['settings'], receipts=identity, prop=verify.sha(prop), done=verify.sha(marker),
                trace=done['trace'], readback=done['corners'], traceCount=2*COUNT, vertices=VERTICES,
                count=COUNT, checks=fresh, reuse=reused, routing=ROUTING, bindings=batch['bindings'],
                ticks=sum(map(len,batch['bindings'].values())), equalNeighborPNGs=ties,
                flags=flags, ok=not flags, traceCompared=True, automaticOnly=True,
                verifiedChildExited=True, allNewPngChecked=True, pilotHashesChecked=True,
                inputs=cfg, guideSamplesOnly=True, allTickLabelWidthsChecked=True,
                visualReview=False, continuousPlayback=False, voiceTimed=False, humanApproved=False,
                finalCapture=False, gameplayReviewed=False, videoComplete=False, uploaded=False)


def sheet_keys(cues):
    focus = {s:{0,last,*EDGES.get(s,())} for s,last in model.LAST_TICK.items()}
    for cue in cues:
        if 'focusTick' in cue:
            focus[cue['shot']].add(cue['focusTick'])
    return [(s,t) for s,ticks in focus.items() for t in sorted(ticks)]


def tile(report, s, t, lang):
    ptr = report['bindings'][s][t]
    rec = report['checks' if ptr['source'] == 'new' else 'reuse'][ptr['frame']]
    raw = file(cap.W/rec['trial']/f"{rec['frame']:05d}.png")
    require(verify.sha(raw) == rec['pngSha'], 'Image changed before sheet creation')
    image = Image.fromarray(verify.decode(raw))
    panel = guide.panel(image,model.packet(s,t),rec['panels'],lang)
    cell = Image.new('RGB',(375,378),guide.INK)
    cell.paste(panel.resize((342,342),Image.Resampling.LANCZOS),(16,36))
    label = f"{s}   t{t}   /   {ptr['source']}   {rec['frame']}"
    ImageDraw.Draw(cell).text((16,4),label,font=guide.font(18),fill=guide.PAPER)
    return cell


def sheets(report, cues, active=lambda: None):
    """375-wide diagnostic crops at 984/1080 panel scale, not final phone previews."""
    keys = sheet_keys(cues)
    for item in report['flags']:
        pos = (item['shot'], item['tick'])
        if pos not in keys:
            keys.append(pos)
    for lang in ('ko','en'):
        for start in range(0,len(keys),12):
            active()
            group = keys[start:start+12]
            page = Image.new('RGB',(375*4,378*((len(group)+3)//4)),guide.INK)
            for i,(s,t) in enumerate(group):
                page.paste(tile(report,s,t,lang), (375*(i%4),378*(i//4)))
            buf = BytesIO()
            page.save(buf,format='PNG')
            yield f'{lang}-{start//12+1:02}.png',group,buf.getvalue()


def review(key):
    require(len(key) == 16 and all(ch in '0123456789abcdef' for ch in key), 'Need reviewed key')
    folder = cap.native.job_dir(116,key)
    out = cap.PROOF/(folder.name+'-audit-'+cap.sha(Path(__file__))[:12])
    require(out.resolve() == cap.D.resolve()/'review/116'/out.name and not out.exists(),
            'Existing or displaced audit')
    g = cap.guard()
    require(not g.LEASE.exists() and not any(cap.W.glob('*worker.json'))
            and not any(cap.W.glob('*-wait.json')) and not g.busy_reason(),
            'No free resource window')
    with cap.reserve('audit-'+folder.name):
        worker = cap.read(cap.W/'worker.json')
        def active():
            cap.ready(g,worker)
        active()
        font = cap.sha(guide.old.FONT)
        require(font == prep116.evidence()[1]['v1']['inputs']['font'], 'Guide font changed')
        result = check(folder, active=active, alive=g.alive)
        pages = list(sheets(result,prep116.anchors(cap.lesson()),active))
        active()
        cfg = result['inputs']
        require(cap.prepare()[1] == cfg and cap.sha(Path(__file__)) == result['verifier']
                and cap.sha(guide.old.FONT) == font and cap.sha(folder/'trace.jsonl') == result['trace']
                and cap.sha(folder/'corners.f32') == result['readback']
                and receipts(folder,cfg,g.alive)[0] == result['receipts'], 'Audit inputs changed')
        cap.receipt(folder,cfg)
        result['font'] = font
        result['sheets'] = {name:dict(sha=verify.sha(data),samples=keys) for name,keys,data in pages}
        result['cellWidth'] = 375
        result['panelWidth'] = 342
        payload = cap.encoded(result)+b'\n'
        out.mkdir()
        for name, _, data in [*pages, ('report.json',None,payload)]:
            with (out/name).open('xb') as f:
                f.write(data)
            require(cap.sha(out/name) == verify.sha(data), 'Recheck '+name)
        print(out,verify.sha(payload),len(pages),'sheets,',len(result['flags']),'pixel flags,',
              len(result['equalNeighborPNGs']),'equal adjacent raster pairs',flush=True)
        require(result['ok'], 'See pixel flags before using the capture')
        return out


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--review':
        review(sys.argv[2])
    else:
        raise SystemExit('Use --review KEY after native exit, or check(folder) in memory')
