"""Verify the two playback versions, subtitle downloads and links of the local review."""
from core import *
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import re

def verify():
    result=load(Q/'result.json')
    parts=load(H/'sources.json')['parts']
    t=load(H/'timeline.json')
    delivered=R/load(H/'delivery-output.json')['directory']
    base='http://127.0.0.1:9364/'
    html=urlopen(base,timeout=5).read()
    assert html==(H/'review.html').read_bytes()==(O/'index.html').read_bytes()
    marks=list(map(int,re.findall(rb'data-f="(\d+)"',html)))
    assert len(marks)==8 and set(marks)<={c['first'] for c in t['cues']}
    assert {p['input'] for p in parts}==set(range(1,8))
    for src,meta in zip(files,load(H/'sources.json')['inputs'],strict=True):
        assert sha(src)==meta['sha256']
    hashes={}
    for tag in ('captioned.mp4','clean.mp4','en.srt','ko.srt','cover.jpg'):
        name='cover.jpg' if tag=='cover.jpg' else P.name+'.'+tag
        data=urlopen(base+name,timeout=10).read()
        hashes[tag]=digest=hashlib.sha256(data).hexdigest()
        assert digest==sha(O/name)
        if tag!='cover.jpg':
            assert digest==sha(delivered/name)
        if tag.endswith('mp4'):
            assert result[tag.split('.')[0]]['sha256']==digest
            for a,b in ((0,1023),(len(data)-128,len(data)-1),(54860,56074)):
                with urlopen(Request(base+name,headers={'Range':f'bytes={a}-{b}'}),timeout=5) as r:
                    assert r.status==206 and r.read()==data[a:b+1]
        if tag.endswith('.srt'):
            assert data.count(b' --> ')==17
    for test,code in [('../project.json',404),('script.json',404),('cover.jpg',416)]:
        try:
            urlopen(Request(base+test,headers={'Range':'bytes=999999999-'}),timeout=5)
            raise AssertionError(test)
        except HTTPError as err:
            assert err.code==code
    print('All files match. Both video streams seek correctly.',marks)
    save(Q/'http.json',dict(sha256=hashes,chapters=marks,rangeTests=6))
if __name__=='__main__':
    verify()
