"""One isolated public AVC candidate per explicit action. No pilot or plan changes.

The old child errors were not captured. A missing file is not proof of an
HTTP error. Record the failed phase and a small safe code, never a signed URL.
"""
from fractions import Fraction
import json
import os
import re
import subprocess
import sys
import time

import assembly100
import next_studies as studies
import run_remaining as queue
from series import D, O, P, Q, R, W, guard, read, reserve, sha

GAME = D/'game'
SCRIPT = P/'media_recovery113.py'
WORKER = W/'media-recovery113-worker.json'
CC = 'Creative Commons Attribution license (reuse allowed)'
SCOUT = 'fd14b5a189706ec2256aa7785d9d1d9032b660e849ce1424d25418d2aba431be'
DRIVER = '9fb33760144011b3e313348f7cf61987ca92f56db23176467b520fdee33d69d1'
STARTS = {
    113: '451d0005df580e3f9096911d35877b56d98af074f14b3bd1b4716d228c8a8cef',
    115: '10881f85db2f3c073a6c8a467cb44545ff9e40799fb26963d47623badbcfa0e1',
}
# Explicit silent H.264 format and exact archived Content-Length. The first
# study used an unrestricted codec selector. There is no codec fallback here.
ROUTES = {
    '113': (113, 'GqMVf_Q5nNE', '299', 60, 367254760),
    '113-alt': (113, 'RXNSOx_heI4', '299', 60, 1293079836),
    '115': (115, 'qFxByrCNwNs', '137', 30, 3351006),
}
UPSTREAM = dict(id='8y8t5206PDE', author='Илья Воробьёв',
                url='https://www.youtube.com/watch?v=8y8t5206PDE',
                license='https://creativecommons.org/licenses/by/4.0/',
                reportedBy='qFxByrCNwNs', independentlyVerified=False)
ALTERNATE_REASONS = {'format-unavailable', 'source-changed', 'not-public', 'no-matching-avc'}


class Hold(ValueError):
    pass


def require(ok, code):
    if not ok:
        raise Hold(code)


def origin(description):
    return all(term in (description or '') for term in (
        'Original gameplay by: '+UPSTREAM['author'], UPSTREAM['id'],
        'License: Creative Commons Attribution (CC-BY)', UPSTREAM['license']))


def records(route):
    n, key, *_ = ROUTES[route]
    root = Q/str(n)
    return tuple(root/f'media-avc-{key}-{suffix}.json' for suffix in ('start', 'result'))


def local(route):
    if not __debug__:
        raise RuntimeError('Assertions required')
    n, key, fmt, fps, length = ROUTES[route]
    require(sha(P/'next_studies.py') == DRIVER and sha(studies.SCOUT) == SCOUT, 'study-drift')
    study = read(studies.SCOUT)
    require(study['queue'] == sha(P/'queue.json') and study['localReviewOnly'] is True
            and not any(study[k] for k in ('selected', 'publicUseConfirmed', 'humanApproved')), 'scope')
    require(all(sha(P/k) == pin for k, pin in study['methods'].items()), 'method-drift')
    entry = study['newSources'][str(n)]
    receipt = studies.receipt(str(n))
    require(sha(receipt) == STARTS[n] and read(receipt)['key'] == entry['id'], 'prior-start')
    primary = studies.candidate(n)  # reads pinned drafts, queries and existing metadata only
    pin = entry['source']
    if route == '113-alt':
        other, = [row for row in entry['otherLeads'] if row['clip'] == key and row['hasFullHD']]
        pin = other['sha']
    path = Q/'leads'/str(n)/(key+'.json')
    require(sha(path) == pin, 'lead-drift')
    lead = read(path)
    require(any(item['id'] == key for f in entry['queries'] for item in read(GAME/f)['items']),
            'absent-in-search')
    require(lead['id'] == key and lead['url'] == 'https://www.youtube.com/watch?v='+key
            and lead['license'] == CC and lead['approved'] is False and 64 < lead['duration'] <= 2400
            and lead['channel'] == primary['channel'] and lead['author'] == primary['author']
            and lead['title'] and entry['alternateGame'] == (n == 115), 'source-mismatch')
    require(n != 115 or origin(lead['description']), 'missing-original-credit')
    require(any(f['format_id'] == fmt and f['ext'] == 'mp4' and f['fps'] == fps
                and f['vcodec'].startswith('avc1.') and f['filesize'] == length
                for f in lead['formats']), 'no-matching-avc')
    require(not any(key in p.read_text('utf8') for p in (P/'plans').glob('*.json')), 'prior-use')
    return lead


def inventory(folder):
    if not folder.exists():
        return 'absent'
    if not folder.is_dir() or folder.resolve() != folder.absolute():
        return 'unexpected-path'
    if not any(folder.iterdir()):
        return 'empty'
    ev = folder/'evidence.json'
    if not ev.is_file():
        return 'partial'
    record = read(ev)
    media = folder/record['name']
    if (media.resolve().parent != folder.resolve() or not media.is_file()
            or record.get('id') != folder.name or record.get('publicUseConfirmed') is not False
            or record.get('license') != CC or sha(media) != record.get('sha256')):
        return 'inspect-evidence'
    return 'recorded'


def alternate_allowed(key, start, result):
    return (start.get('route') == '113' and start.get('driver') == key
            and result.get('status') == 'hold' and result.get('phase') == 'refresh'
            and result.get('reason') in ALTERNATE_REASONS)


def available(route, key):
    require(key == sha(SCRIPT), 'driver-drift')
    n, clip, *_ = ROUTES[route]
    require(n in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(n)
            and not any(p.exists() for p in (P/f'plans/{n}.json', P/f'delivery/{n}.json', O/str(n))),
            'outside-current-scope')
    require(not any(p.exists() for p in records(route)), 'inspect-existing-attempt')
    require(not any((Q/str(n)).glob('survey-'+clip+'-*')), 'existing-survey')
    require(inventory(GAME/clip) == ('empty' if n == 115 else 'absent'), 'unexpected-inventory')
    if route == '113-alt':
        start, result = records('113')
        require(start.is_file() and result.is_file() and inventory(GAME/ROUTES['113'][1]) == 'absent'
                and alternate_allowed(key, read(start), read(result))
                and read(result)['start'] == sha(start), 'primary-first')
    elif route == '113':
        require(not any(p.exists() for p in records('113-alt')), 'inspect-alternate')
    return local(route)


def fresh(route, lead, info):
    n, key, fmt, fps, length = ROUTES[route]
    require(info.get('availability') == 'public' and not info.get('is_live')
            and not info.get('has_drm') and not info.get('age_limit'), 'not-public')
    require(all(info.get(k) == lead[k] for k in ('id', 'title', 'duration', 'license')) and info.get('channel_url') == lead['channel']
            and info.get('webpage_url') == lead['url'] and info.get('uploader') == lead['author']
            and info.get('license') == CC and info['id'] == key, 'source-changed')
    require(n != 115 or origin(info.get('description')), 'missing-original-credit')
    require(info.get('format_id') == fmt and info.get('ext') == 'mp4'
            and info.get('vcodec', '').startswith('avc1.') and info.get('acodec') == 'none'
            and info.get('protocol') == 'https' and info.get('filesize') == length
            and (info.get('width'), info.get('height'), info.get('fps')) == (1920,1080,fps)
            and not info.get('requested_formats'), 'no-matching-avc')


def measured(route, lead, probe, size):
    _, _, _, fps, length = ROUTES[route]
    require(size == length and len(probe['streams']) == 1, 'size-or-stream-count')
    stream, = probe['streams']
    require((stream['codec_type'],stream['codec_name'],stream['width'],stream['height'])
            == ('video','h264',1920,1080) and abs(float(Fraction(stream['avg_frame_rate']))-fps) < .1
            and abs(float(probe['format']['duration'])-lead['duration']) < 1, 'probe-mismatch')


class Quiet:
    def debug(self, *args, **kwargs):
        pass
    info = warning = error = debug


def reason(error):
    if isinstance(error, Hold) and re.fullmatch('[a-z-]{2,40}', str(error)):
        return str(error)
    # Discard raw downloader text, including any direct addresses or headers.
    message = str(error).lower()
    match = re.search(r'http error ([45]\d\d)\b', message)
    if match:
        return 'http-'+match[1]
    if 'requested format is not available' in message:
        return 'format-unavailable'
    if isinstance(error, TimeoutError) or 'timed out' in message:
        return 'timeout'
    return 'inspection-required'


def create(path, data):
    with path.open('x', encoding='utf8', newline='\n') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def acquisition(route, key, lead, g):
    for ticket in (WORKER, W/'worker.json', g.LEASE):
        record = read(ticket)
        require(g.ours(record) and record['pid'] == os.getpid(), 'unowned-worker')
    require(record['phase'] == f'media-avc-{route}', 'wrong-phase')
    from cc_sources import setup
    n, clip, fmt, _, _ = ROUTES[route]
    folder = GAME/clip
    target = folder/f'game-avc-{fmt}.mp4'
    proof = folder/'evidence.json'
    start, result = records(route)
    create(start, dict(n=n, route=route, id=clip, format=fmt, driver=key,
                       scout=SCOUT, prior=STARTS[n], at=time.time()))
    phase = 'refresh'
    try:
        with setup(format=fmt, outtmpl=str(target), overwrites=False, continuedl=False,
                   logger=Quiet()) as y:
            y.params.update(retries=0, extractor_retries=0)
            info = y.extract_info(lead['url'], download=False)
            fresh(route, lead, info)
            phase = 'transfer'
            require(assembly100.permitted(g) and sha(SCRIPT) == key and local(route) == lead,
                    'changed-before-transfer')
            if n == 113:
                folder.mkdir()
            require(inventory(folder) == 'empty', 'occupied')
            y.process_info(info)
        phase = 'probe'
        require(target.is_file() and target.resolve().parent == folder.resolve(), 'missing-file')
        probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
            'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate',
            '-of','json',str(target)], stderr=subprocess.DEVNULL, timeout=60))
        measured(route, lead, probe, target.stat().st_size)
        phase = 'evidence'
        doc = {k:lead[k] for k in ('url','id','title','author','channel','license')}
        doc.update(name=target.name, format=fmt, probe=probe, sha256=sha(target), muted=True,
                   study=SCOUT, source=sha(Q/'leads'/str(n)/(clip+'.json')), localReviewOnly=True,
                   publicUseConfirmed=False, humanApproved=False, selected=False,
                   observationOnly=True, alternateGame=n == 115)
        if n == 115:
            doc.update(game='The Powder Toy', upstream=UPSTREAM)
        require(sha(SCRIPT) == key and local(route) == lead, 'changed-before-evidence')
        create(proof, doc)
        create(result, dict(start=sha(start), status='acquired-only', evidence=sha(proof)))
    except Exception as exc:
        code = reason(exc)
        if not result.exists():
            create(result, dict(start=sha(start), status='hold', phase=phase, reason=code))
        raise RuntimeError(f'Inspect {route} {phase} {code}') from None
    print('Local silent candidate', route, sha(proof))


def once(route, key):
    lead = available(route, key)
    n = ROUTES[route][0]
    studies.inputs(n)
    g = guard()
    require(assembly100.permitted(g) and assembly100.studies.idle(g)
            and not any((W/(k+'-wait.json')).exists() for k in
                        ('recut100-load','paired100','assembly103','voice106')), 'await-idle-session')
    ticket = g.SingleWorker(path=WORKER)
    ticket.acquire()
    try:
        require(not any(p != WORKER for p in W.glob('*worker.json'))
                and not any(p != queue.session for p in W.glob('*-session.json'))
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                and read(queue.session)['child'] is None and not g.LEASE.exists()
                and not g.busy_reason(), 'not-idle')
        with reserve(f'media-avc-{route}'):
            require(assembly100.permitted(g) and available(route, key) == lead, 'input-changed')
            acquisition(route, key, lead, g)
    finally:
        ticket.close()


if __name__ == '__main__':
    if not sys.argv[1:]:
        print('Driver', sha(SCRIPT))
        for route in ROUTES:
            lead = local(route)
            print(route, lead['id'], inventory(GAME/lead['id']), 'attempted', records(route)[0].exists())
    elif len(sys.argv) == 4 and sys.argv[1] == '--once' and sys.argv[2] in ROUTES:
        once(sys.argv[2], sys.argv[3].lower())
    else:
        raise SystemExit('Omit arguments for inventory or supply --once 113|113-alt|115 and driver SHA-256')
