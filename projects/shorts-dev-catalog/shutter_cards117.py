"""Small CPU-only label proofs over existing native pilot PNGs. No scene, sound or video render."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import sys
from PIL import Image,ImageDraw
import explain117 as guide
import score117 as score
from series import P,Q,W,read,sha
from clock130 import require
from guide117 import font,WHITE,INK

BASE='exposure117-v3-f01d932f99eff297'
ROOT=W/BASE
REPORT=Q/'117'/(BASE+'-check.json')
FORM=P/'drafts/117-lesson-v2.json'
INPUTS={REPORT:'83ce9e40ac95feefb1f23b60b676188901e5a88b43e719583e528f83f0d511a7',
        FORM:'86aea202339eb765861898e987d69479a4beb744cf4f74f0c727ff0c4391a659',
        P/'guide117.py':'a1cdbf4b6452ff0d4c622f908df88e2aafe71dc38a98425e911aaf2e8bb43a04',
        P/'score117.py':'eea299260cf941600855f0c726bf78ded2883a23e3ac992a4105ed25a21d3782',
        P/'shutter117.py':'bf5cfb017a5f22054ad93215f4218ad2f0aaf8ab3cf7370af7b9168ce16a9ad3'}


def data():
    require(all(sha(p)==h for p,h in INPUTS.items()),'Check 117 source and trial')
    r=read(REPORT)
    require(Path(r['capture']).resolve()==ROOT.resolve() and not r['flags'] and
            sha(ROOT/'trace.jsonl')==r['trace'] and sha(ROOT/'toy.txt')==r['geometry'] and
            sha(ROOT/'axis.jsonl')==r['axisHash'],'Different capture')
    poses=list(score.pilot())
    ids={(row['id'],row['tick']):k for k,row in enumerate(poses)}
    require(len(ids)==len(r['frames'])==len(r['checks'])==134 and
            all(sha(ROOT/f)==h for f,h in r['frames'].items()),'Pilot image changed')
    traces=defaultdict(list)
    for line in (ROOT/'trace.jsonl').read_bytes().splitlines():
        t=json.loads(line)
        traces[t['frame']].append(t)
    require(len(traces)==134 and sum(map(len,traces.values()))==244,'Trace coverage changed')
    for j,row in enumerate(poses):
        require(r['checks'][j]['frame']==j and all(row[k]==r['checks'][j][k] for k in ('view','id','tick')) and
                len(traces[j])==len(row['lanes']) and all(t['lane']==k and t['id']==row['id'] and
                t['tick']==row['tick'] for k,t in enumerate(traces[j])),'Wrong instrument clock')
    a,b=ids[40,30],ids[43,30]
    require((a,b)==(72,78) and all(traces[a][0][k]==traces[b][0][k] for k in
        ('wheel','star','post','postTravel','carTravel','seconds')) and
        [traces[j][0]['filterTravel'] for j in (a,b)]==[-16,0],'Comparison times or filter differ')
    plan=read(FORM)
    require([(t['shot'],t['cues']) for t in plan['experiments']]==
            [(f'D{i}',list(range(lo,hi+1))) for i,(lo,hi) in enumerate(score.CUES,1)],'Cue order differs')
    return ids,r,plan


def store(path,b):
    if not path.exists():
        with path.open('xb') as f:
            f.write(b)
    require(not path.is_symlink() and path.read_bytes()==b,'Existing evidence differs')
    return sha(path)


def create():
    ids,r,plan=data()
    source=dict(generator=sha(Path(__file__)),labels=sha(P/'explain117.py'),
                draft=INPUTS[FORM],trial=INPUTS[REPORT])
    key=sha256(json.dumps(source,sort_keys=True).encode()).hexdigest()[:16]
    dst=Q/'117'/('shutter-cards-'+key)
    require(dst.resolve().parent==Q.resolve()/'117' and not dst.is_symlink(),'Outside review')
    dst.mkdir(exist_ok=True)
    def raw(i):
        f=ROOT/f'{i:05}.png'
        require(sha(f)==r['frames'][f.name],'Changed pilot')
        with Image.open(f) as src:
            return src.convert('RGB')
    wrong=raw(72)
    rows=[]
    sheets={}
    for j,i in enumerate(score.VIEWS):
        if j%6==0:
            page=Image.new('RGB',(1368,1146),INK)
            draw=ImageDraw.Draw(page)
        for spoken in (False,True):
            source_id=guide.source_cue(i,spoken)
            n=ids[source_id,30]
            state=score.pose(source_id,30)
            rgb=raw(n)
            img=guide.panel(rgb,state,spoken,cue=i,wrong=wrong)
            phrase=plan['wordCandidates'][i-1]['phrase']
            require(phrase in plan['lines'][i-1]['ko'],'Wrong phrase')
            x=684*(j%2)+342*int(spoken)
            y=382*((j%6)//2)
            tag=f"{i:02}   {phrase}   "+('뒤' if spoken else '앞')
            draw.text((x+171,y+20),tag,fill=WHITE,font=font(20),anchor='mm')
            page.paste(img.resize((342,342),Image.Resampling.LANCZOS),(x,y+40))
            rows.append(dict(cue=i,spoken=spoken,phrase=phrase,frame=n,prior=72 if i==46 or i==45 and spoken else None,
                             rgb=sha256(img.tobytes()).hexdigest()))
        if j%6==5 or j==len(score.VIEWS)-1:
            buf=BytesIO()
            page.save(buf,format='PNG')
            name=f'panel-{j//6:02}.png'
            sheets[name]=store(dst/name,buf.getvalue())
    require(len(rows)==126 and data()[0]==ids,'Partial or changed evidence')
    doc=dict(source,rows=rows,sheets=sheets,n=117,priorFrames=134,traceRows=244,
             actualWordTiming=False,finalCapture=False,visualReview=False,registered=False,
             localReviewOnly=True,humanApproved=False)
    print(dst,store(dst/'proof.json',json.dumps(doc,ensure_ascii=False,indent=2).encode()))


if __name__=='__main__':
    if sys.argv[1:]==['--cards']:
        create()
    elif not sys.argv[1:]:
        print('Verified pilot records',len(data()[0]))
    else:
        raise SystemExit('Inspect without options or make local label proofs with --cards')
