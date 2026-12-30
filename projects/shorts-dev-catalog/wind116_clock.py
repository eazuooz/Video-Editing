"""Correct only the two wind sweeps. Keep all words, PCM, takes and original preview."""
from copy import deepcopy
import shutil
from revision_assembly import Assembly, require, read, sha, encode, digest, P, A, Q, W, Path

FIRST='1d8111118f851dee0e5e4663d6fb805568edc18b0775960f23b123ef9695a71c'
LEVELS='13113c4ee7d84949b3e065ddcfc9afc06a6460996c382632f50d8a68dec7c589'


class Wind(Assembly):
    def __init__(self):
        super().__init__(116)

    def inputs(self):
        pin,meta,job,rows,pcm,q,media,dest=super().inputs()
        require(pin==FIRST and sha(q/'levels.json')==LEVELS,'Check first preview')
        a,b,c=job['cues'][47:50]
        require([e['shot'] for e in (a,b,c)]==['D13']*3 and set(b['clockFrames'])=={60}
                and b['start']-60>=a['anchorFrame'] and c['anchorFrame']+59<c['captionEnd'],'Wrong turn')
        # Keep the first position on either side during its spoken introduction.
        # Each traversal then advances exactly one native simulation tick per picture.
        a['clockFrames']=[max(0,60-a['count']+i) for i in range(a['count'])]
        c['clockFrames']=[max(61,min(120,61+c['start']+i-c['anchorFrame'])) for i in range(c['count'])]
        require(a['clockFrames'][-60:]+b['clockFrames'][:1]==list(range(61)) and
                c['clockFrames'][c['anchorFrame']-c['start']:][:60]==list(range(61,121)),
                'Changing the order of the two peaks')
        self.composer._validate(job)
        meta['programs'][Path(__file__).name]=sha(Path(__file__))
        meta.update(clock=digest(encode(job)),previous=FIRST,unchangedLevels=LEVELS)
        pin=digest(encode(meta))
        key=pin[:20]
        return pin,meta,job,rows,pcm,Q/'116'/('edition-'+key),A/'116'/key,W/('edition116-'+key)

    def samples(self,job):
        return sorted(set(super().samples(job))|{6168,6198,6227,6228,6347,6348,6368,6397,6427})

    def reuse(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest=bundle
        old=Assembly(116)
        first=old.inputs()
        old.verify(first)
        require(first[0]==FIRST and first[4]==pcm and not any(p.exists() for p in (q,media,dest)),
                'Check previously produced media')
        old_job=deepcopy(first[2])
        for x in (47,49):
            old_job['cues'][x]['clockFrames']=job['cues'][x]['clockFrames']
        require(old_job==job and sha(first[5]/'levels.json')==LEVELS and self.inputs()[0]==pin,
                'Only the timing of the sweeps can change')
        q.mkdir()
        media.mkdir()
        for path,data in self.evidence(bundle):
            with path.open('xb') as f:f.write(data)
        for name in ('voice.wav','mix.wav','master.m4a'):
            with (first[6]/name).open('rb') as src, (media/name).open('xb') as dst:
                shutil.copyfileobj(src,dst)
            require(sha(first[6]/name)==sha(media/name),'Check master')
        levels=read(first[5]/'levels.json')
        require(levels['gate']==FIRST,'Unexpected source')
        with (q/'levels.json').open('xb') as f:
            f.write(encode(dict(levels,gate=pin,priorGate=FIRST,priorLevels=LEVELS)))
        self.verify(bundle)
