"""Prove that the released edit has the verified soundtrack and untouched pictures at every rejoin."""
import sys
import av
import numpy as np
from source import WORK, OUT, ROSTER, CODES, load, save, digest
from inspect_design import audio_hash

def frame(movie,stream,index):
    movie.seek(index*1000,stream=stream)
    found=next(f for f in movie.decode(stream) if f.pts>=index*1000)
    assert found.pts==index*1000
    return found.to_ndarray(format='yuv420p')

def verify(code):
    work=WORK/code
    final=OUT/code/(code+'.captioned.mp4')
    original=work/'source/captioned.mp4'
    mix=original if code=='M26' else work/'mix.m4a'
    track=audio_hash(mix)
    assert audio_hash(final)==track
    groups=load(work/'groups.json')
    pairs=[]
    with av.open(str(original)) as source,av.open(str(final)) as new:
        before=source.streams.video[0]
        after=new.streams.video[0]
        before.thread_count=after.thread_count=2
        assert before.frames==after.frames==ROSTER[code]['frames']
        assert before.time_base==after.time_base
        assert before.average_rate==after.average_rate==60
        for a,b,edited in groups:
            if edited:continue
            for n in sorted(set((a,b-1))):
                old=frame(source,before,n)
                fresh=frame(new,after,n)
                assert np.array_equal(old,fresh),(code,n,np.mean(np.abs(old.astype(float)-fresh)))
                pairs.append(n)
    print(code,pairs,track[:14],flush=True)
    metrics=dict(unalteredFramesVerified=pairs,sha256=digest(final),audio=track)
    if code!='M26':
        align=load(work/'alignment.json')
        assert all(x['passed']for x in align)
        metrics['minCorrelation']=min(x['correlation']for x in align)
        metrics['maxOffsetMs']=max(abs(x['offsetMs'])for x in align)
    save(work/'verified.json',metrics)
if __name__=='__main__':
    for code in sys.argv[1:] or CODES:verify(code)
