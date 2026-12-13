"""Select a second credited FHD lead after a documented picture mismatch."""
from cc_sources import G, P, Q, inspect, read, sha, reserve, fetch
import sys

def select(key):
    spec = read(P / 'trials' / (key + '-alternate.json'))
    assert spec['n'] == int(key) and spec['reason']
    for item in spec['rejected']:
        sheet = Q / key / item['survey']
        assert sha(sheet) == item['sha'] and sha(sheet.with_suffix('.jpg')) == read(sheet)['sheet']
    clip = spec['alternate']
    lead = Q / 'leads' / key / (clip + '.json')
    assert sha(lead) == spec['leadSha'] and clip not in [a['id'] for a in spec['rejected']]
    info = inspect(key, clip)
    assert info['license'] == 'Creative Commons Attribution license (reuse allowed)'
    assert info['formats'] and 0 < info['duration'] <= 2400
    dest = G / clip
    evidence = dest / 'evidence.json'
    if not evidence.exists():
        with reserve('alternate-' + key):
            assert not list(dest.glob('*')) and sha(lead) == spec['leadSha']
            fetch(key, clip)
    doc = read(evidence)
    assert all(doc[k] == info[k] for k in ('id','url','author','title','license'))
    assert sha(dest / doc['name']) == doc['sha256'] and not doc['publicUseConfirmed']
    stream, = doc['probe']['streams']
    assert (stream['width'],stream['height'],stream['codec_type']) == (1920,1080,'video')
    print(key, sha(evidence), stream['avg_frame_rate'])

if __name__ == '__main__':
    select(sys.argv[1])
