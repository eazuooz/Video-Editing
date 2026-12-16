"""Colour diagnostics on the issued full frames. Scope is the fishing float, not drop classification."""
import av, hashlib, numpy as np
from series import *
from select099 import emit
from PIL import Image,ImageDraw

contact=Q/'099/contact-20128eab651f009d/frames.json'
study=P/'trials/099-game-study.json'
source=D/'game/_S_tG_8bMTA/game.mp4'
prior=Q/'099/focus-f0ef6c712eac8f57/report.json'
def examine():
    meta=read(contact)
    assert sha(contact)=='5b6b530331723647b6fce8ce514b0b654a1a24a2920c012c71f9261b5d5c0ecb'
    assert sha(prior)=='5ce698eb18c62e83b4ab2f0770e0196c9f4f953d2c52fe8dfd413dc7e7b2776b'
    assert meta['survey']==sha(study) and meta['source']==sha(source)
    method=sha(P/'float099.py')
    root=Q/'099'/('check-'+method[:16])
    root.mkdir()
    casts={}
    with av.open(str(source))as video:
        stream,=video.streams
        stream.thread_count=2
        for shot,rec in meta['shots'].items():
            values=[]
            stamps=rec['pts']
            video.seek(stamps[0],stream=stream)
            for frame in video.decode(stream):
                if frame.pts<stamps[0]:continue
                n=len(values)
                assert frame.pts==stamps[n]
                im=frame.to_image()
                assert hashlib.sha256(im.tobytes()).hexdigest()==rec['fullFrameHashes'][n]
                c=np.asarray(im,dtype=np.uint8)[:969,250:1750]
                r,g,b=c[:,:,0],c[:,:,1],c[:,:,2]
                y,x=np.nonzero((r>89)&(g<99)&(b<124)&(r.astype('int16')>g.astype("int16")+28)&(r>b.astype('int16')+20))
                values.append([n,len(x),int(np.median(x))+250 if len(x) else 0,int(np.median(y)) if len(y) else 0])
                if n==107:break
            assert len(values)==108
            casts[shot]=values
    output=root/'observations.json'
    store(output,dict(method=method,hudExcludedAfter=969,source=meta['source'],contact=sha(contact),firstPass=sha(prior),candidates=casts))
    print(root,sha(output))

if __name__=='__main__':
    with reserve('float-analysis-099'):examine()
