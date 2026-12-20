"""Two-language readback from the original 115 board measurements. No recapture."""
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image
import guide115_v2 as guide
import pilot115
import score115
from series import P,Q,W,guard,read,reserve,sha


ROOT=Q/'115'
BASE=ROOT/'sand115-fa3ffe0e0414cb7a-check.json'
REVIEW=P/'trials/115-pilot-review-v1.json'


def prepare():
    if not __debug__:
        raise RuntimeError('Enable input checks')
    assert sha(BASE)=='d7e91cd0552de3e7678895270488f039bccd97b26d96d1cb70618b9351a1eedf'
    assert sha(REVIEW)=='8ceea07e18e845e7bfe4bcc9f5223a84cb5f9823bdc1ffff2551e35ef57e27f8'
    assert sha(P/'guide115_v2.py')=='fc7d0900eb18abb600723c71fb886661902b82a2c8f254d4980888fd9045ac2e'
    record=read(BASE)
    path=Path(record['capture'])
    assert path==W/'sand115-fa3ffe0e0414cb7a'
    assert record['inputs']==pilot115.prepare()[1] and not record['flags']
    assert sha(path/'trace.jsonl')==record['trace']
    rows=list(score115.pilot())
    assert len(rows)==len(record['frames'])==169
    assert all(x==v['pose'] for x,v in zip(rows,record['checks'],strict=True))
    keys=[(r['id'],r['tick']) for r in rows]
    indices=[keys.index(k) for k in guide.REVIEW_KEYS]
    assert len(indices)==len(set(indices))==48
    return path,record,rows,indices


def build():
    with reserve('sand115-board-check'):
        path,record,rows,indices=prepare()
        trace=[json.loads(t) for t in (path/'trace.jsonl').read_text('utf-8-sig').splitlines()]
        assert len(trace)==2*len(rows)
        folder=ROOT/('guide-v2-'+sha(Path(__file__))[:16])
        folder.mkdir(exist_ok=True)
        outputs={}
        details=[]
        for lang in ('ko','en'):
            reduced=[]
            for i,row in enumerate(rows):
                frame=path/f'{i:05}.png'
                assert sha(frame)==record['frames'][frame.name]
                pair=trace[i*2:i*2+2]
                with Image.open(frame) as im:
                    panel=guide.panel(im.convert('RGB'),row,pair,lang)
                if i in indices:
                    reduced.append((i,row,panel))
                details.append(dict(i=i,lang=lang,sides=guide.sides(row,lang),caption=guide.captions(row,lang)))
            for j in range(0,len(reduced),12):
                out=folder/f'{lang}-{j//12}.png'
                data=BytesIO()
                guide.sheet(reduced[j:j+12]).save(data,format='PNG')
                pilot115.write_once(out,data.getvalue())
                outputs[out.name]=sha(out)
        doc=dict(n=115,source=sha(BASE),review=sha(REVIEW),guide=sha(P/'guide115_v2.py'),
                 driver=sha(Path(__file__)),sheets=outputs,frames=sorted(indices),annotations=details,
                 sampledOnly=True,visualReview=False,finalCapture=False,humanApproved=False)
        pilot115.record(folder/'evidence.json',doc)
        print(folder,sha(folder/'evidence.json'))


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Study only',len(prepare()[2]),len(guide.REVIEW_KEYS))
    elif sys.argv[1:]==['--once',sha(Path(__file__))]:
        build()
    else:
        raise SystemExit('Expected --once with the driver hash')
