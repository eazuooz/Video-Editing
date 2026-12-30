"""Source-linked local editions 115 and 116 with the existing v3 layout and channel voice."""
from contextlib import contextmanager
from importlib import import_module
from pathlib import Path
import json, os, sys
from PIL import Image
import revised_game, revised_sound as sound, revised_voice as voice, revision_clock as clock
import catalog_edit as edit
from revision_voice_cut import encode, PROOF
from clock130 import require,digest
from series import A, D, Q, W, P, R, guard, disk, read, sha, reserve, approved

PCM={115:'d8199433c1f23dc97b01856d4b593984bb99d16e6626eea05fca1a5d41bac280',
     116:'d4c2b4a9867193e93e0255d9201431bf13c8c7c6c5d6c5b8eee840b94067a9cb'}
SHORT={115:{
 2:'Does Noita check every grain?',4:'Gate removed.',5:'Why still afloat?',
 6:'Look around one grain.',7:'It drops into a gap.',9:'Block all three below?',
 11:'Water can slip sideways.',15:'All four line up on the floor.',17:'In one pass,',
 19:'Each row sees that grain again.',20:'Start from the bottom?',21:'We checked that row.',
 22:'It drops one cell.',23:'Top down works too.',24:'Mark it when it moves.',
 26:'An explosion. Sparks fall.',28:'Back to the model.',31:'I opened the gate',
 33:'So we missed that grain.',34:'Leave the grain be.',37:'When the gate opens,',
 44:'That area moves down with it.',45:'At rest, the list is empty.',47:'No need to scan it all.'},
 116:{3:'More light under a ring',4:'means a deeper bend.',13:'They bob. No wave travels.',
 14:'Random motion?',15:'Which moves first?',
 25:'And the grass far away?',32:'The vertex shader does it.',
 45:'See our blade tips flutter?',49:'Reverse the band here?'}}


def captions(job):
    n=job['n']
    sub=[dict(id=c['id'],ko=c['ko'],en=SHORT[n].get(c['id'],c['en']),
              start=c['captionStart'],end=c['captionEnd']) for c in job['cues']]
    english=edit.english_report(sub,read(P/f'plans/{n}.json')['lines'])
    require(not english['holds'], f"Review English {english['holds']}")
    return sub,english


def owned(phase):
    g=guard()
    lock=read(g.LEASE)
    require(lock['phase']==phase and all(g.ours(r) and g.alive(r) and r['pid']==os.getpid() for r in
            (lock,read(W/'worker.json'))) and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
            and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists() and
            not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Competing job or lost lease')
    return g,lock



class Assembly:
    captions=staticmethod(captions)
    owned=staticmethod(owned)

    def __init__(self,n):
        self.n=n
        self.composer=import_module(f'compose{n}')

    def inputs(self):
        n=self.n
        disk()
        voice.scope(n)
        require(all(sha(P/k)==v for k,v in edit.SHARED.items()) and sha(sound.M)==sound.MUSIC,
                'Different v3 or sound files')
        scripts=(*edit.SHARED,'catalog_edit.py','revision_assembly.py','revision_voice_cut.py',
                 'revised_voice.py','revised_readback.py','revision_clock.py','readback130.py','heard130.py',
                 'clock130.py','revised_game.py','revised_sound.py','pickup115.py','pickup116.py',
                 f'bind{n}.py',f'compose{n}.py',f'labels{n}.py',f'plans/{n}.json',f'trials/{PROOF[n][1]}.json',
                 f'trials/{n}-native-sheet-review-v1.json')
        job,rows,pcm=clock.build(n)
        sound.check_voice(job,pcm)
        segments,english=captions(job)
        require(job['pcmSha']==PCM[n] and job['frames']=={115:5183,116:6644}[n]
                and job['gameFrames']=={115:699,116:365}[n],'Different inputs')
        meta=dict(n=n,plan=job['plan'],voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
                  programs={k:sha(P/k) for k in scripts},clock=digest(encode(job)),music=sound.MUSIC,
                  pcm=job['pcmSha'],subtitles=digest(encode(segments)),localReviewOnly=True,humanApproved=False)
        pin=digest(encode(meta))
        key=pin[:20]
        return pin,meta,job,rows,pcm,Q/str(n)/('edition-'+key),A/str(n)/key,W/(f'edition{n}-'+key)

    @contextmanager
    def resource(self,phase):
        voice.scope(self.n)
        g=guard()
        voice.base.field.idle(g)
        memory=9216 if phase=='asr' else 8192
        require(approved.headroom()[0]>=memory,'Review GPU headroom')
        with reserve(phase):
            g,lock=owned(phase)
            require(not g.busy_reason(own_token=lock['token']) and approved.headroom()[0]>=memory,
                    'Resources changed during acquisition')
            yield
            owned(phase)

    @contextmanager
    def editor(self,job,rows):
        reader=revised_game.Reader(revised_game.prepare(job))
        try:
            yield self.composer.Composer(job,game=reader),reader
        finally:
            reader.close()

    def evidence(self,bundle):
        pin,meta,job,(v,report,edits),pcm,q,media,dest=bundle
        sub,en=self.captions(job)
        for name,value in [('inputs',meta),('subtitles',sub),('english',en),('timeline',job),
                           ('selected',v),('audit',report),('listening',job['gate'])]:
            yield q/(name+'.json'),encode(value)
        for k,data in edits.items():
            yield q/(k+'-words.json'),data

    def mix(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest=bundle
        require(not any(p.exists() for p in (q,media,dest)) and not any(q.parent.glob('edition-*')),
                'Review existing work before assembling again')
        with self.resource(f'mix-{self.n}'):
            require(self.inputs()[0]==pin,'Inputs changed')
            q.mkdir()
            for path,data in self.evidence(bundle):
                with path.open('xb') as f:f.write(data)
            levels=sound.mix(media,q,job,pcm)
            print('Mix',levels['final'],sha(q/'levels.json'),flush=True)

    def verify(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest=bundle
        for path,data in self.evidence(bundle):
            require(path.read_bytes()==data,'Changed '+path.name)
        sound.verify(media,q,job,pcm)

    def samples(self,job):
        wanted=set()
        for c in job['cues']:
            a,b=c['captionStart'],c['captionEnd']
            wanted.update([(a+b)//2,c['anchorFrame']])
            if c['shot'].startswith('G'):
                wanted.update([c['start'],c['start']+c['count']-1])
            elif c['anchorFrame']>c['start']:
                wanted.add(c['anchorFrame']-1)
            if 'valueFrame' in c:
                wanted.update([c['valueFrame']-1,c['valueFrame']])
        wanted.add(job['frames']-1)
        return sorted(wanted)

    def preview(self,bundle):    
        pin,meta,job,rows,pcm,qa,folder,dest=bundle
        self.verify(bundle)
        out=qa/'preview'
        require(not out.exists(),'Check previous preview')
        with self.resource(f'preview-{self.n}'),self.editor(job,rows) as (reel,reader):
            out.mkdir()
            frames=self.samples(job)
            ledger=[]
            for start in range(0,len(frames),12):
                self.owned(f'preview-{self.n}')
                chunk=frames[start:start+12]
                sheet=Image.new('RGB',(375*4,667*((len(chunk)+3)//4)))
                for slot,n in enumerate(chunk):
                    im=reel.frame(n)
                    require(im.size==(1080,1920),'Wrong output format')
                    c=next(c for c in job['cues'] if c['start']<=n<c['start']+c['count'])
                    small=im.resize((375,667),Image.Resampling.LANCZOS)
                    sheet.paste(small,(375*(slot%4),667*(slot//4)))
                    ledger.append(dict(n=n,id=c['id'],shot=c['shot'],rgb=digest(im.tobytes()),
                                       small=digest(small.tobytes()),slot=slot,sheet=start))
                sheet.save(out/f'{start:03}.png',compress_level=2)
                print('Sheet',start,[i['id'] for i in ledger[-len(chunk):]],flush=True)
            require(set(x['id'] for x in ledger)==set(range(1,len(job['cues'])+1)),'Missing preview')
            self.verify(bundle)
            edit.once(out/'proof.json',dict(pin=pin,frames=ledger,levels=sha(qa/'levels.json'),
                     sheets={f.name:sha(f) for f in sorted(out.glob('*.png'))},inspectionPending=True))
            print('Preview',sha(out/'proof.json'),len(ledger))


if __name__=='__main__':
    a=Assembly(int(sys.argv[1]))
    bundle=a.inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(sys.argv)>2:
        require(len(sys.argv)==4 and sys.argv[3]==bundle[0],'Inspect current edition')
        if sys.argv[2]=='--prepare':
            a.mix(bundle)
            a.preview(bundle)
        else:
            {'--preview':a.preview,'--check':a.verify}[sys.argv[2]](bundle)
