"""Validate five disjoint hair candidates before matching the narration to the footage."""
from candidate_windows import inspect_cut, Q, P, D, sha, read, store, reserve
import av
import hashlib
import json
from pathlib import Path
from PIL import Image


def probe():
    b = Q/'029'
    source = P/'trials/029-game-survey.json'
    assert sha(source) == '4bffd26760c819f476faae1fc959031a0722c510aef4dd13d3f1152bd58075f1'
    survey = read(source)
    meta = survey['source']
    game = D/'game'/meta['id']
    assert sha(game/'evidence.json') == survey['metadata']
    assert sha(game/meta['name']) == meta['sha256']
    clips = [
        ('G1a',18500,26600,425,0,1080,'dbed266bcf33'),
        ('G1b',43800,48900,322,0,1080,'dbed266bcf33'),
        ('G2a',967900,969700,120,0,1080,'4c87c3b8f688'),
        ('G2b',1280100,1288400,705,0,1080,'87ad3b50b970'),
        ('G3',1289400,1300800,424,0,1080,'87ad3b50b970'),
    ]
    pins = {r['name'][-17:-5]: r['sha256'] for r in survey['surveys']}
    for key, digest in pins.items():
        f = b/f"survey-{meta['id']}-{key}.json"
        assert sha(f)==digest and read(f)['file']==meta['sha256']
        assert sha(f.with_suffix('.jpg'))==read(f)['sheet']
    header = dict(input=sha(source), metadata=survey['metadata'], video=meta['sha256'], surveys=pins,
                  driver=sha(Path(__file__)), helper=sha(P/'candidate_windows.py'), draft=sha(P/'drafts/029-section.json'))
    key = hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path = b/f'windows-{key}.json'
    photo = path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and sha(photo)==read(path)['photo']
        print(path, sha(path))
        return
    with reserve('hair-029'):
        assert not path.exists() and not photo.exists()
        sheet = Image.new('RGB',(1284,len(clips)*238),'#101725')
        with av.open(str(game/meta['name'])) as f:
            stream = f.streams.video[0]
            stream.thread_count = 2
            assert not f.streams.audio and (stream.width,stream.height)==(1920,1080)
            assert str(stream.time_base)=='1/1000' and str(stream.average_rate)=='20021500/333631'
            items = [inspect_cut(f,stream,c,sheet,i) for i,c in enumerate(clips)]
        pts = [v for item in items for v in item['pts']]
        assert pts==sorted(set(pts))
        for item in items:
            assert item['pts']==[round(i*1000/60)for i in range(*(t*60//1000 for t in item['rangeMs']))]
            assert 1000*len(item['pts'])==60*(item['rangeMs'][1]-item['rangeMs'][0])
        sheet.save(photo,quality=96)
        store(path,dict(header=header,items=items,photo=sha(photo),scale='1/1000',
                        locked=False,fullPlayback=False,publicApproval=False))
        print(path,sha(path),[(i['shot'],len(i['pts']),i['adjacentEqual']) for i in items])


if __name__=='__main__':
    probe()
