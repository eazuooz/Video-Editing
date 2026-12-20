"""Evidence of production, distinct from a live visibility or scheduling check."""
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from hashlib import sha256
from inventory import BOARD, HERE, load, save

ROOT = HERE.parents[2]
RECORDS = {
    "C13": "projects/game-writing/publishing/youtube-upload-captioned.json",
    "C19": "projects/making-game-sequels/publishing/youtube-upload-depth-v1.json",
    "C23": "projects/presenting-game-scores/production/revision-balatro60-v2/publishing/youtube-upload-v3.json",
    "C24": "projects/character-parameters/publishing/youtube-upload-v1.json",
    "G18": "production/batches/animation-18-20261031/publishing-gameplay-v8/A18/youtube-upload.json"
}
CAPTURE = Path("D:/YamyamProduction/maintenance/published-20261220/public.json")
DESIGN = BOARD / "quality-20261220/delivery-audit.json"


def youtube_id(url):
    parts = urlsplit(url)
    if parts.hostname == 'studio.youtube.com':
        return parts.path.split('/')[2]
    if parts.hostname == 'youtu.be':
        return parts.path.strip('/')
    return parse_qs(parts.query)['v'][0]


def snapshot():
    channel = load(CAPTURE)
    assert channel['channel'] == 'UCOgtkPoyC0VXhCs7Xk3jvjQ'
    audit = {r['id']:r for r in load(DESIGN)}
    rows = []
    for r in load(BOARD/'progress.json')['rows']:
        if r['status'] in ('참고', '미착수'):
            continue
        code = r['id']
        entry = dict(id=code, source=r['source'], topic=r['ko'], project=r['ours'])
        rows.append(entry)
        if r['cat'] == 'D':
            ep = r['ours']
            data = audit[ep]
            assert data['identicalAudio'] and data['hashesVerified']==4 and data['frames']>0
            entry.update(proof='review', url='http://127.0.0.1:9357/#'+ep, frames=data['frames'],
                         audit=DESIGN.relative_to(ROOT).as_posix())
            continue
        ids = [youtube_id(url) for url in r['links']]
        if code in RECORDS:
            path = ROOT / RECORDS[code]
            log = load(path)
            vid = log.get('videoId') or log['actualVideoId']
            digest = log.get('sourceSha256') or log.get('captionedMasterSha256') or log['video']['sha256']
            assert ids == [vid] and len(bytes.fromhex(digest)) == 32
            assert log.get('uploaded') or log.get('status') in ('uploaded-private', 'scheduled-confirmed')
            entry.update(proof='upload-record', record=RECORDS[code], videoId=vid, masterSha256=digest,
                         receiptSha256=sha256(path.read_bytes()).hexdigest())
        else:
            assert ids and all(channel['public'][vid]['category']=='videos' and
                               channel['public'][vid]['duration']>0 for vid in ids)
            entry.update(proof='public', videoIds=ids,
                         durations=[channel['public'][vid]['duration'] for vid in ids])
            if code=='C10':
                assert len(set(ids))==2
                entry.update(note='튜토리얼을 다룬 기존 두 편으로 한 주제를 충족')
    return dict(asOf=channel['captured'], channel=channel['channel'], rows=rows)


def verify(evidence):
    rows = evidence['rows']
    queue = load(HERE/'queue.json')
    assert len(rows)==len({r['id'] for r in rows})==66
    assert len({r['source'] for r in rows+queue})==258 and len(queue)==192
    counts = {k:sum(r['proof']==k for r in rows) for k in ('public','upload-record','review')}
    assert counts=={'public':43, 'upload-record':5, 'review':18}
    for r in rows:
        if r['proof']=='upload-record':
            assert sha256((ROOT/r['record']).read_bytes()).hexdigest()==r['receiptSha256']
    print('existing', counts, 'original production queue',len(queue))


if __name__=='__main__':
    data = snapshot()
    verify(data)
    save(HERE/'existing.json',data)
