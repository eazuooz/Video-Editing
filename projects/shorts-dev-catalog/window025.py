"""Inspect only full-outfit, full-body views of changing shoes in the character editor."""
from candidate_windows import *

clip = 'Y3sQkyUiG-Q'
limits = [
    ('G1', 342000, 348600, 214, 0, 1080, 'e84c860581c9'),
    ('G2', 356500, 362500, 420, 0, 1080, '6b4235a7b8bd'),
]


def inspect():
    root = Q/'025'
    folder = D/'game'/clip
    meta = read(folder/'evidence.json')
    source = folder/meta['name']
    assert sha(source) == meta['sha256'] == '395a840d223e39dccb35e1e2251c5e7a2085bc429ca3449ff35193ab8ae3c997'
    assert meta['license'] == 'Creative Commons Attribution license (reuse allowed)'
    files = {}
    for cut in limits:
        info = root/f'survey-{clip}-{cut[-1]}.json'
        doc = read(info)
        assert doc['file'] == meta['sha256'] and doc['sheet'] == sha(info.with_suffix('.jpg'))
        files[cut[0]] = sha(info)
    method = dict(surveys=files, video=sha(source), meta=sha(folder/'evidence.json'),
                  driver=sha(Path(__file__)), helper=sha(P/'candidate_windows.py'))
    key = hashlib.sha256(json.dumps(method,sort_keys=True).encode()).hexdigest()[:16]
    report = root/f'windows-{key}.json'
    photo = report.with_suffix('.jpg')
    if report.exists():
        assert read(report)['header'] == method and read(report)['photo'] == sha(photo)
        return report
    with reserve('footwear-025'):
        assert not report.exists() and not photo.exists()
        sheet = Image.new('RGB',(1284,238*len(limits)),'#101725')
        with av.open(str(source)) as f:
            v = f.streams.video[0]
            v.thread_count = 2
            assert (v.width,v.height) == (1920,1080) and not f.streams.audio
            assert str(v.time_base) == '1/15360'
            items = [inspect_cut(f,v,cut,sheet,i) for i,cut in enumerate(limits)]
            pts = [t for item in items for t in item['pts']]
            assert pts == sorted(set(pts))
            for item in items:
                t = item['pts']
                assert all(b-a == 256 for a,b in zip(t,t[1:]))
                start,end = item['rangeMs']
                assert len(t)*1000 == (end-start)*60
        sheet.save(photo,quality=96)
        store(report,dict(header=method,items=items,photo=sha(photo),scale='1/15360',
                          locked=False,fullPlayback=False,publicApproval=False))
    return report


if __name__ == '__main__':
    file = inspect()
    print(file.name,sha(file),[(item['shot'],len(item['pts']),item['adjacentEqual']) for item in read(file)['items']])
