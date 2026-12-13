"""Capture only listener states affected by pre-impact illumination, with unchanged controls."""
from series import *
import pilot034 as native
import numpy as np
from PIL import Image

base=Q/'034'
def integrate():
    original=base/'capture-sound034-81116344bd832ba0-7f974c48fec1.json'
    assert sha(original)=='9bb2646880ccfcc717913eb1d945af88d6c0979a8abf5c5fc3f90795ab88306e'
    before=read(original)
    timeline=base/read(P/'trials/034-voice-gate.json')['timingPath']
    assert sha(timeline)==before['inputs']['timing']
    job=read(timeline)
    assert sha(W/job['score'])==before['config']['score']==job['scoreSha']
    src=P/'CatalogSound034.cs.txt'
    old=P/'drafts/CatalogSound034-before-contact.cs.txt'
    assert sha(old)==before['config']['source']==job['nativeSource']
    expected=old.read_text('utf8').replace('Listener(open||i==22?1-t:energy);','Listener(t<0?0:i==22?(t>=.96f?1:0):open?1-t:energy);').replace('Listener(blocked? .25f:.84f);','Listener(s.t<0?0:blocked? .25f:.84f);')
    assert src.read_text('utf8')==expected
    poses=[json.loads(x) for x in (W/job['score']).read_text('utf8').splitlines()]
    selected=[j for j,r in enumerate(poses) if r['view'] in (3,4) and (r['t']<0 or r['id']==22)]
    controls=[j for j,r in enumerate(poses) if r['tone'] and r['view'] in (3,4) and r['t'] in (0,1)]
    rows=[poses[j] for j in selected+controls]
    assert len(controls)==14 and selected
    folder,cfg=native.capture('full',rows)
    for k in ('shader','driver','assets','engine','plan','model','game','motion','settings'):
        assert before['config'][k]==cfg[k]
    hashes=native.inspect_capture(folder,cfg,rows)
    remap={};changed={}
    for n,j in enumerate(selected+controls):
        name=f'{n:05}.png';orig=f'{j:05}.png'
        p=Path(before['folder'])/orig
        assert sha(p)==before['hashes'][orig]
        if j in controls:
            assert sha(p)==hashes[name]
            continue
        remap[orig]=dict(name=name,sha256=hashes[name])
        if sha(p)!=hashes[name]:changed[orig]=hashes[name]
        if poses[j]['t']<0:
            with Image.open(folder/name) as im:
                r,g,b=np.asarray(im,dtype=np.int16).transpose(2,0,1)
                assert not np.any((g>160)&(b>150)&(r<140)&(np.arange(im.height)[:,None]<145))
    assert len(changed)>=50
    doc=dict(before=sha(original),beforeReview=sha(base/'review034-bd67e4ad7c2ff131.json'),config=cfg,
        folder=folder.as_posix(),controls=controls,patch=remap,changed=len(changed),driver=sha(Path(__file__)),
        reason='발이 닿기 전 화면 밖까지 커지던 수신 고리를 끄고 직선이 닿은 뒤 헤드폰을 켰다.')
    proof=base/'listener-fix.json'
    if not proof.exists():store(proof,doc)
    assert read(proof)==doc
    print(folder,len(remap),len(changed),sha(proof))

if __name__=='__main__':integrate()