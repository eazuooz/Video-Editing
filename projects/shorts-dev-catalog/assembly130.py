"""Lock 130's native recording, BGM, translated sidecars and first screen proof."""
from contextlib import contextmanager
import sys, os
from PIL import Image
import cut130, compose130, rush130, sound130
import catalog_edit as edit
import voice130
from clock130 import require,digest,PLAN
from heard130 import encode
from series import A, Q, W, P, R, guard, disk, read, sha, reserve, approved

SCRIPTS=('assembly130.py','cut130.py','voice130.py','pickup130.py','readback130.py','heard130.py',
         'clock130.py','score130.py','guide130.py','rush130.py','frames130.py','compose130.py','sound130.py',
         'trials/130-raw-listen-v1.json','trials/130-visual-review.json','plans/130.json')
SHORT={
 2:'why feel a hit after taking cover?',5:'Below, the server shows it live.',
 7:'The server sends it every 3 ticks.',8:'I get it 3 ticks later.',
 9:'Draw each update at once?',10:'In twelve frames,',11:'the light holds still 8 times.',
 13:'Two points let us fill in the gap.',16:'Split it into 3 equal steps.',17:'The first step is tick 25.',
 18:'What if I tap the center now?',20:'The server is at 31.',22:'Three ticks later,',
 23:'it arrives at 34.',26:'At its live position, I miss.',27:'A perfect tap can miss. Fair?',
 28:'So we log past positions.',30:'Test that same spot.',32:'The live light didn’t move back.',
 33:'What if you take cover?',34:'Can you get hit once hidden?',38:'My tap gets there at tick 34.',
 41:'What if the next update is late?',42:'Below, we can’t fill',43:'the gap past tick 24.',
 44:'If I tap that image,',45:'we need the record',46:'for tick 24.',
 47:'Do logs last forever?',53:'Even a log can disagree.',
 54:'The light turned between ticks.',55:'I see a straight line instead.',
 56:'Watch the left edge and white dot.'}


def captions(job):
    sub=[dict(id=c['id'],ko=c['ko'],en=SHORT.get(c['id'],c['en']),
              start=c['captionStart'],end=c['captionEnd']) for c in job['cues']]
    english=edit.english_report(sub,read(P/'plans/130.json')['lines'])
    require(not english['holds'], f"Review English {english['holds']}")
    return sub,english


def inputs():
    disk()
    voice130.scope()
    scripts=edit.check_sources(130,SCRIPTS)
    job,rows,pcm=cut130.build()
    sound130.check_voice(job,pcm)
    segments,english=captions(job)
    require(job['pcmSha']=='e87f5b7c790201efcf07713a91ddee33e878af37c091b4c96ec7d7e9b13eda77' and
            job['frames']==7063 and job['gameFrames']==682 and sha(edit.M)==sound130.MUSIC,
            'Different recordings or source')
    meta=dict(n=130,plan=PLAN,voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
              programs=scripts,clock=digest(encode(job)),music=sound130.MUSIC,
              pcm=job['pcmSha'],game=rush130.SOURCE,subtitles=digest(encode(segments)),
              localReviewOnly=True,humanApproved=False)
    pin=digest(encode(meta))
    key=pin[:20]
    return pin,meta,job,rows,pcm,Q/'130'/('edition-'+key),A/'130'/key,W/('edition130-'+key)


def owned(phase):
    g=guard()
    lock=read(g.LEASE)
    require(lock['phase']==phase and all(g.ours(r) and g.alive(r) and r['pid']==os.getpid() for r in
            (lock,read(W/'worker.json'))) and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
            and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists() and
            not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Competing job or lost lease')
    return g,lock


@contextmanager
def resource(phase):
    voice130.scope()
    g=guard()
    voice130.field.idle(g)
    require(approved.headroom()[0]>=8192,'Review GPU headroom')
    with reserve(phase):
        g,lock=owned(phase)
        require(not g.busy_reason(own_token=lock['token']) and approved.headroom()[0]>=8192,
                'Resources changed during acquisition')
        yield
        owned(phase)


@contextmanager
def editor(job,rows):
    video=rush130.Reader(rush130.prepare(job))
    try:
        yield compose130.Composer(job,rows,unity=rush130.unity,game=video),video
    finally:
        video.close()


def mix(bundle):
    pin,meta,job,rows,pcm,qa,folder,dest=bundle
    require(not any(p.exists() for p in (folder,qa,dest)) and not any(qa.parent.glob('edition-*')),
            'Review existing work before assembling again')
    with resource('mix-130'):
        require(inputs()[0]==pin,'Inputs changed')
        qa.mkdir()
        sub,en=captions(job)
        voice,audit,edits,_=cut130.selected()
        for name,value in [('inputs',meta),('subtitles',sub),('english',en),('timeline',job),
                           ('selected',voice),('audit',audit),('listening',job['gate'])]:
            edit.once(qa/(name+'.json'),value)
        for k,data in edits.items():
            with (qa/(k+'-words.json')).open('xb') as f:
                f.write(data)
        levels=sound130.mix(folder,qa,job,pcm)
        print('Mix',levels['final'],sha(qa/'levels.json'),flush=True)


def samples(job):
    wanted=set()
    for c in job['cues']:
        a,b=c['captionStart'],c['captionEnd']
        wanted.add((a+b)//2)
        if c['shot'].startswith('G'):
            wanted.update([c['start'],c['start']+c['count']-1])
        elif c.get('changes'):
            n=c['changes']['frame']
            wanted.update([n-1,n])
    return sorted(wanted)


def verify(bundle):
    pin,meta,job,rows,pcm,qa,folder,dest=bundle
    sub,en=captions(job)
    for name,value in [('inputs',meta),('subtitles',sub),('english',en),('timeline',job),('listening',job['gate'])]:
        require(read(qa/(name+'.json'))==value,'Changed '+name)
    sound130.verify(folder,qa,job,pcm)


def preview(bundle):
    pin,meta,job,rows,pcm,qa,folder,dest=bundle
    verify(bundle)
    out=qa/'preview'
    require(not out.exists(),'Check previous preview')
    with resource('preview-130'),editor(job,rows) as (reel,reader):
        out.mkdir()
        frames=samples(job)
        ledger=[]
        for start in range(0,len(frames),12):
            owned('preview-130')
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
        require(set(x['id'] for x in ledger)==set(range(1,61)),'Missing preview')
        verify(bundle)
        edit.once(out/'proof.json',dict(pin=pin,frames=ledger,levels=sha(qa/'levels.json'),
                 sheets={f.name:sha(f) for f in sorted(out.glob('*.png'))},inspectionPending=True))
        print('Preview',sha(out/'proof.json'),len(ledger))


if __name__=='__main__':
    bundle=inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(sys.argv)>1:
        require(len(sys.argv)==3 and sys.argv[2]==bundle[0],'Inspect current edition')
        if sys.argv[1]=='--prepare':
            mix(bundle)
            preview(bundle)
        else:
            {'--preview':preview,'--check':verify}[sys.argv[1]](bundle)
