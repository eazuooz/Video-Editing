"""Self-test with a short, matching existing lecture extract, isolated from deliveries."""
from course_scope import *
import course_render as r, course_check, course_sound, visual61 as v
from PIL import Image
import numpy as np,soundfile as sf, tempfile
class Smoke:
    def steps(self,*args):return 4
    def render(self,key,n,scene,u,src,base):
        if n==1:
            return r.edit61.live(n,src.resize((1280,720)),scene['_frame'],proof['region'])
        return v.screen(n,scene['_cue'],u*scene['_duration'],scene['_cues'])
if __name__=='__main__':
    rootcheck()
    key='6.1'
    r.TAKES[key]=['6.1-24']
    folder=dest(key)
    proof=read(folder/'verification.json')
    with tempfile.TemporaryDirectory(dir=WORK,prefix='self-test-') as td:
        job=Path(td)
        rows=read(folder/'timeline.json')[:2];frames=sum(row['frames'] for row in rows)
        report=read(folder/'audio-qa.json')
        save(job/'audio-qa.json',dict(sceneLevels=report['sceneLevels'][:2]));save(job/'timeline.json',rows)
        for i,lang in enumerate(('ko','en'),1):save(job/(key+'.'+lang+'.srt'),r.timing._srt(rows,i))
        mono=sf.read(BASE/'work/lesson61/narration24.wav',frames=frames*400,dtype='float32')[0]
        sf.write(job/'mono.wav',mono,24000,subtype='FLOAT')
        r.timing._master(job/'mono.wav',job/'mix.wav',frames*800)
        parts=[r.piece(key,row,s,Smoke(),'smoke',job) for row,s in zip(rows,lesson(key)['scenes'])]
        out=job/'test';r.mux(key,rows,parts,job,out);course_check.check(key,out,True)
        checked=read(out/'decoded-qa.json')
        save(WORK/'smoke-ok.json',dict(checked=now(),frames=frames,trackPairs=2,meters=checked['audio']['meter'],cueCount=checked['cueCount']))
    for k in NEW:
        assert len(course_sound.cues(k))==len(plan(k))
        if not r.supported(k):
            print('awaiting sources for',k);continue
        for s in lesson(k)['scenes']:r.source(k,s)
        print('Checked sources, speech and captions:',k)
