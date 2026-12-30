"""Resume TABS preview in order. Never replace an image or discard a completed check."""
from pathlib import Path
import re, sys
from PIL import Image

import assembly119
from series import sha, read
from catalog_edit import once
from clock130 import digest, require

EDITION = '045e71d52ddf997c534d79e3efeb1849995809f070f0b9f2c53c99343ff98f65'


def inspect():
    a = assembly119.Assembly()
    b = a.inputs()
    pin,meta,job,rows,pcm,q,folder,dest = b
    require(pin==EDITION and not dest.exists() and not (q/'encode-start.json').exists(),
            'Check previous release')
    a.verify(b)
    out = q/'preview'
    require(out.resolve().parent==q.resolve() and out.is_dir() and not (out/'proof.json').exists(),
            'Review existing preview')
    frames = a.samples(job)
    require(frames==sorted(set(frames)) and len(frames)==304 and
            all(re.fullmatch(r'[0-9]{3}\.png',p.name) for p in out.iterdir()),
            'Changed previews')
    return a,b,frames


def resume():
    a,b,frames = inspect()
    pin,meta,job,rows,pcm,q,folder,dest = b
    out = q/'preview'
    pieces = q/'preview-pieces'
    driver = sha(Path(__file__))
    phase = 'preview-119'
    ledger,sheets = [],{}
    with a.resource(phase),a.editor(job,rows) as (reel,reader):
        pieces.mkdir(exist_ok=True)
        require(pieces.resolve().parent==q.resolve() and not (out/'proof.json').exists(),'Check preview checkpoint')
        for start in range(0,len(frames),12):
            a.owned(phase)
            chunk = frames[start:start+12]
            sheet = out/f'{start:03}.png'
            part = pieces/f'{start:03}.json'
            if not part.exists():
                panel = Image.new('RGB',(1500,667*((len(chunk)+3)//4)))
                group = []
                for slot,n in enumerate(chunk):
                    im = reel.frame(n)
                    require(im.size==(1080,1920),'Format changed')
                    c = next(c for c in job['cues'] if c['start']<=n<c['start']+c['count'])
                    small = im.resize((375,667),Image.Resampling.LANCZOS)
                    panel.paste(small,(375*(slot%4),667*(slot//4)))
                    group.append(dict(n=n,id=c['id'],shot=c['shot'],rgb=digest(im.tobytes()),
                                      small=digest(small.tobytes()),slot=slot,sheet=start))
                if sheet.exists():
                    with Image.open(sheet) as old:
                        require(old.mode==panel.mode and old.size==panel.size and old.tobytes()==panel.tobytes(),
                                'Saved sheet differs')
                else:
                    with sheet.open('xb') as f:
                        panel.save(f,format='PNG',compress_level=2)
                once(part,dict(edition=pin,driver=driver,sha=sha(sheet),frames=group))
                print('Checked',sheet.name,chunk[0],chunk[-1],flush=True)
            data=read(part)
            require(data['edition']==pin and data['driver']==driver and data['sha']==sha(sheet)
                    and [r['n'] for r in data['frames']]==chunk,'Changed saved progress')
            ledger.extend(data['frames'])
            sheets[sheet.name]=data['sha']
        a.owned(phase)
        a.verify(b)
        require(set(sheets)=={p.name for p in out.iterdir()} and all(sha(out/k)==v for k,v in sheets.items())
                and {r['id'] for r in ledger}==set(range(1,68)) and sha(Path(__file__))==driver,
                'Check previous sheets')
        a.owned(phase)
        once(out/'proof.json',dict(pin=pin,frames=ledger,levels=sha(q/'levels.json'),
                                    sheets=sheets,inspectionPending=True,resume=driver))
        print('Preview',sha(out/'proof.json'),len(ledger))


if __name__=='__main__':
    if sys.argv[1:]==['--resume',EDITION]:
        resume()
    elif len(sys.argv)==1:
        print(inspect()[1][0])
    else:
        raise SystemExit('Check the prior edition first')
