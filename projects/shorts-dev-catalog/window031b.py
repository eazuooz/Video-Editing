"""Check the actual fan, street and changing viewpoint before choosing game shots."""
from candidate_windows import inspect_cut,sha,read,store,reserve,D,Q,P,Image,av,json,hashlib,Path
def probe():
    code='F61QQwHRRrE'
    folder=D/'game'/code
    meta=folder/'evidence.json'
    assert sha(meta)=='d63160be19fb341c0d2892349bbcf6b7060eee6be46c960b7e58c4b4aabbec55'
    doc=read(meta)
    survey='01e0aac64a98'
    base=Q/'031'
    p=base/f'survey-{code}-{survey}.json'
    assert sha(p)=='6eac053bb58d5f4d0629a264f1c52fe145507f73b3579dfc0ba8c20c86d44488'
    assert sha(p.with_suffix('.jpg'))==read(p)['sheet']
    draft=P/'drafts/031-preflight.json'
    assert sha(draft)==read(P/'trials/031-input.json')['plan']
    video=folder/doc['name']
    assert sha(video)==doc['sha256']==read(p)['file']
    assert read(draft)['clip']==doc['id']==code
    prior=base/'windows-eec710c8e3aff4.json'
    assert sha(prior)=='e74e628e820a1278e9c1a5046957cb0eb6483cb3b1331f2c516893b7edc49fe5'
    assert read(prior)['photo']==sha(prior.with_suffix('.jpg'))
    header=dict(reframedFrom=sha(prior),tool=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'),metadata=sha(meta),
                plan=sha(draft),video=doc['sha256'],url=doc['url'],survey=sha(p))
    key=hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:14]
    dst=base/f'windows-{key}.json'
    photo=dst.with_suffix('.jpg')
    if dst.exists():
        assert read(dst)['header']==header and sha(photo)==read(dst)['photo']
        print(dst,sha(dst))
        return
    queries=[('entrance',185100,191000,486,22,812,survey),
             ('fan',191000,199500,478,24,816,survey),
             ('crossing',220700,229700,978,16,866,survey),
             ('turning',372900,382500,583,26,848,survey),
             ('out',389000,397700,904,42,820,survey)]
    with reserve('test-square-031'):
        assert not dst.exists() and not photo.exists()
        panel=Image.new('RGB',(1284,len(queries)*238),'#101725')
        with av.open(str(video)) as f:
            v=f.streams.video[0]
            v.thread_count=2
            assert (v.width,v.height)==(1920,1080) and not f.streams.audio
            items=[inspect_cut(f,v,qry,panel,i) for i,qry in enumerate(queries)]
            times=[t for item in items for t in item['pts']]
            assert times==sorted(set(times))
            scale=str(v.time_base)
        panel.save(photo,quality=94)
        store(dst,dict(header=header,scale=scale,items=items,photo=sha(photo),fullPlayback=False,locked=False,publicApproval=False))
        print(dst,sha(dst),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':
    probe()
