"""Verify the two playback versions, subtitle downloads and links of the local review."""
from core import *
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import re

def verify():
    result=load(Q/'verified.json')['files']
    parts=load(H/'cuts.json')
    t=load(H/'timeline.json')
    delivered=R/load(H/'delivery-output.json')['directory']
    base='http://127.0.0.1:9365/'
    html=urlopen(base,timeout=5).read()
    assert html==(O/'index.html').read_bytes()
    marks=list(map(int,re.findall(rb'data-f="(\d+)"',html)))
    assert len(marks)==9 and set(marks)<={0}|{c['first'] for c in t['cues']}
    assert {p['clip'] for p in parts}==set(range(1,8))
    for src,meta in zip(files,load(H/'sources.json')['inputs'],strict=True):
        assert sha(src)==meta['sha256']
    assert marks==[c['frame'] for c in load(H/'chapter-list.json')]
    for name in ['description.txt','script.txt','Pixelcore-LICENSE.txt']:
        assert urlopen(base+name,timeout=10).read()==(O/name).read_bytes()
    hashes={}
    for tag in ('captioned.mp4','clean.mp4','en.srt','ko.srt','cover.jpg'):
        name='cover.jpg' if tag=='cover.jpg' else P.name+'.'+tag
        data=urlopen(base+name,timeout=50).read()
        hashes[tag]=digest=hashlib.sha256(data).hexdigest()
        assert digest==sha(O/name)
        if tag!='cover.jpg':
            assert digest==sha(delivered/name)
        if tag.endswith('mp4'):
            assert result[tag.split('.')[0]]['sha256']==digest
            for a,b in ((0,1023),(len(data)-128,len(data)-1),(len(data)//2,len(data)//2+1023)):
                with urlopen(Request(base+name,headers={'Range':f'bytes={a}-{b}'}),timeout=5) as r:
                    assert r.status==206 and r.read()==data[a:b+1]
        if tag.endswith('.srt'):
            assert data.count(b' --> ')==len(t['subtitles'])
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
