"""Inspect the same two labelled views at 375 px before locking the voice."""
import sys
import json
import csv
from PIL import Image, ImageDraw
from series import Q, W, P, sha, read, store, reserve
import pilot100 as native
import guide100
from select100 import emit


def inspect(stem):
    rows=native.frames('pilot')
    cfg=native.inputs('pilot',rows,native.file+'.txt')[0]
    key=native.digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    assert stem=='van100-'+key and len(rows)==239
    root=Q/'100'
    folder=W/stem
    f=root/(stem+'-review.json')
    report=read(f)
    assert report['config']==cfg==read(root/(stem+'-attempt.json'))
    assert not report['flags'] and report['minEdge']>=12
    assert sha(folder/'trace.csv')==report['trace']
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    assert len(report['images'])==len(report['keyframes'])==len(rows)
    with (folder/'trace.csv').open(encoding='utf-8-sig') as fp:
        tracks=list(csv.DictReader(fp))
    assert len(tracks)==2*len(rows)
    driver=sha(P/'guide100.py')
    method=sha(P/'gallery100.py')
    base=root/('guide-'+sha(f)[:8]+driver[:8]+method[:8])
    dest=base/'frames.json'
    if dest.exists():
        saved=read(dest)
        assert saved['inputs']==sha(f) and saved['driver']==driver and saved['reviewer']==method
        assert all(sha(base/k)==v for k,v in saved['sheetHashes'].items())
        print(dest,sha(dest))
        return
    base.mkdir(exist_ok=True)
    sheets={}
    cards=[]
    with reserve('capture-review'):
        for i,row in enumerate(rows):
            if i%12==0:
                sheet=Image.new('RGB',(344*3,368*4),'#0a1222')
                draw=ImageDraw.Draw(sheet)
            label=[row['id'],row['view'],row['tick']]
            assert label==report['keyframes'][i]
            for k in (0,1):
                sample=tracks[2*i+k]
                assert [int(sample[j]) for j in ('frame','id','view','tick','panel')]==[i,*label,k]
            path=folder/f'{i:05}.png'
            assert sha(path)==report['images'][i]
            with Image.open(path) as src:
                tile=guide100.panel(src,row['id'],row['tick'])
            assert tile.size==(984,984)
            x,y=i%3*344,i%12//3*368
            sheet.paste(tile.resize((342,342),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+6,y+344),f"{i:03} / D{label[1]} / {label[0]} +{label[2]}",font=guide100.font(15),fill='#a8cfe5')
            cards.append(dict(frame=i,view=row['view'],id=row['id'],tick=row['tick'],labels=list(guide100.labels(row))))
            if i%12==11 or i+1==len(rows):
                name=f'{i//12:02}.jpg'
                sheets[name]=emit(sheet,base/name)
        assert len(sheets)==20 and len(cards)==239
        store(dest,dict(inputs=sha(f),driver=driver,reviewer=method,selected=len(rows),
             contactPx=342,previewWidth=375,frames=cards,sheetHashes=sheets,humanApproved=False))
    print(dest,sha(dest))


if __name__=='__main__':
    inspect(sys.argv[1])
