"""Validate four disjoint trail candidates before matching the narration to the footage."""
from candidate_windows import inspect_cut, Q, P, D, sha, read, store, reserve
import av
import hashlib
import json
from pathlib import Path
from PIL import Image


def probe():
    b = Q/'028'
    source = P/'trials/028-game-survey.json'
    assert sha(source) == '7a048406d4d4983cbd42d82ebdd456cb7d359f52dd2fa05e3d84626183d87fa1'
    survey = read(source)
    meta = survey['source']
    game = D/'game'/meta['id']
    assert sha(game/'evidence.json') == survey['metadata']
    assert sha(game/meta['name']) == meta['sha256']
    clips = [
        ('G3a', 23600, 34100, 262, 0, 1080, '2254d8d1d642'),
        ('G1', 34300, 44400, 378, 0, 1080, '2254d8d1d642'),
        ('G2', 52400, 64900, 392, 0, 1080, '2254d8d1d642'),
        ('G3b', 346300, 355500, 354, 0, 1080, '456b913c539e'),
    ]
    pins = {'2254d8d1d642':'2dcbdc28c537b1348430110a982e2b2b7278eae5aa6524483c5467759da0d7f2',
            '456b913c539e':'f2b66b3b68ce9773b4e8d94767c8e34981cba81167cf069e76325d5793850c83'}
    for key, digest in pins.items():
        f = b/f"survey-{meta['id']}-{key}.json"
        assert sha(f)==digest and read(f)['file']==meta['sha256']
        assert sha(f.with_suffix('.jpg'))==read(f)['sheet']
    header = dict(input=sha(source), metadata=survey['metadata'], video=meta['sha256'], surveys=pins,
                  driver=sha(Path(__file__)), helper=sha(P/'candidate_windows.py'), draft=sha(P/'drafts/028-preflight.json'))
    key = hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path = b/f'windows-{key}.json'
    photo = path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and sha(photo)==read(path)['photo']
        print(path, sha(path))
        return
    with reserve('trail-028'):
        assert not path.exists() and not photo.exists()
        sheet = Image.new('RGB',(1284,len(clips)*238),'#101725')
        with av.open(str(game/meta['name'])) as f:
            stream = f.streams.video[0]
            stream.thread_count = 2
            assert not f.streams.audio and (stream.width,stream.height)==(1920,1080)
            assert str(stream.time_base)=='1/15360' and stream.average_rate==60
            items = [inspect_cut(f,stream,c,sheet,i) for i,c in enumerate(clips)]
        pts = [v for item in items for v in item['pts']]
        assert pts==sorted(set(pts))
        for item in items:
            assert all(z-a==256 for a,z in zip(item['pts'],item['pts'][1:]))
            assert 1000*len(item['pts'])==60*(item['rangeMs'][1]-item['rangeMs'][0])
        sheet.save(photo,quality=96)
        store(path,dict(header=header,items=items,photo=sha(photo),scale='1/15360',
                        locked=False,fullPlayback=False,publicApproval=False))
        print(path,sha(path),[(i['shot'],len(i['pts']),i['adjacentEqual']) for i in items])


if __name__=='__main__':
    probe()
