"""Inspect the framing correction, and search for an unobstructed final reflection."""
from window030 import *
def probe():
    b=Q/'030'
    crop=P/'trials/030-crops.json'
    assert sha(crop)=='536f6e7efad69a1289e76591e29600547e95aa24ca5c6bc2a0304a0c41c3c020'
    report=read(crop)
    first=b/report['window']
    assert sha(first)==report['windowSha']
    notes=read(P/'trials/030-game-survey.json')
    assert sha(P/'trials/030-game-survey.json')==report['survey']
    previous=read(first)
    survey=b/'survey-_F-etBpu0d4-23f6bb4eb9f2.json'
    assert sha(survey)=='341860c6c4cb2c0ca7268355db4ced09f470afdc12d519fa42f43f88d473915a'
    assert sha(survey.with_suffix('.jpg'))==read(survey)['sheet']
    meta=notes['source']
    source=D/'game'/meta['id']/meta['name']
    assert sha(source)==previous['header']['video']==meta['sha256']==read(survey)['file']
    header=dict(source=sha(crop),windows=sha(first),survey=sha(survey),video=meta['sha256'],
                driver=sha(Path(__file__)),helper=sha(P/'window030.py'))
    assert header['helper']==previous['header']['driver']
    key=hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    out=b/f'framing-{key}.json'
    photo=out.with_suffix('.jpg')
    if out.exists():
        assert read(out)['header']==header and read(out)['sheet']==sha(photo)
        print(out,sha(out))
        return
    cuts=[
        ('turn2',102150,105290,447,0,1080,'ba5b91f9dba0'),
        ('hand2',106610,108250,761,0,1080,'ba5b91f9dba0'),
        ('raise',159060,161270,483,0,1080,'23f6bb4eb9f2'),
        ('return',161550,163770,410,0,1080,'23f6bb4eb9f2')]
    with reserve('mirror-detail-030'):
        sheet=Image.new('RGB',(1284,len(cuts)*238),'#101725')
        with av.open(str(source))as f:
            v=f.streams.video[0]
            assert (v.width,v.height,len(f.streams.audio))==(1920,1080,0)
            assert str(v.time_base)=='1/1000' and str(v.average_rate)=='2000/67'
            v.thread_count=2
            items=[inspect_cut(f,v,c,sheet,i)for i,c in enumerate(cuts)]
        for row in items:
            ts=row['pts']
            assert all(b-a in (33,34)for a,b in zip(ts,ts[1:]))
            if row['shot'].endswith('2'):
                old=next(c for c in previous['items'] if c['shot']==row['shot'][:-1])
                start,end=row['rangeMs']
                assert ts==[p for p in old['pts'] if start<=p<end]
        assert not out.exists() and not photo.exists()
        sheet.save(photo,quality=96)
        store(out,dict(header=header,sheet=sha(photo),items=items,scale='1/1000',locked=False,publicApproval=False))
        print(out,sha(out),[(c['shot'],len(c['pts']),c['adjacentEqual']) for c in items])
if __name__=='__main__':probe()
