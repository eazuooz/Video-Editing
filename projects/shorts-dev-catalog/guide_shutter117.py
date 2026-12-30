"""#117 guide follow-up on the reviewed Unity V3 samples. No game or audio input.

Use resolve() and panel() with the same cue/word states. For cue 51 hold the
common start until '두 배', then start at tick zero. Use 0..59 for a moving
second. Do not convert static pilot positions into a speech or playback clock.
Only --pilot DIGEST opens native PNGs or creates new 375 px inspection sheets.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageDraw

import bind117 as binding
import exposure_cues117 as base
from guide117 import FONT, INK, WHITE, font, text
import prep117_states as states
from scene_windows import digest, require
import score117 as score
from series import D, P, W, guard, read, reserve, sha


def resolve(model,cue,tick,spoken,*,first=None):
    """Same keys as prep117_states.resolve. 'first' is a separate earlier rate word."""
    base._state(cue,spoken,first)
    require(type(tick) is int and 0<=tick<=60,'Bad presentation tick')
    if cue==51 and not spoken:
        tick = 0
    return states.resolve(model,cue,tick,spoken)


def labels(cue,spoken,*,first=None,lang='ko'):
    top,bottom = base.labels(cue,spoken,first=first,lang=lang)
    view,last = base._state(cue,spoken,first)
    ko = lang=='ko'
    if view==1 and last==5:
        # Keep the answer for the shutter explanation. D1 and D3 use different rates.
        bottom = '둥근 점|길어진 점' if ko else 'Round dot|Longer dot'
    if view==12 and last>=51:
        # D11 varied fps. D12 holds it constant while only the right rotor speeds up.
        if last==51:
            bottom = '둘 다 초당 60장  ·  다음 점은 어디일까요?' if ko else 'Both at 60 fps  ·  Where is the next dot?'
        else:
            bottom = ('초당 60장  ·  간격 6°|초당 60장  ·  간격 12°' if ko
                      else '60 fps  ·  6° apart|60 fps  ·  12° apart')
    if view==13 and last<56:
        top = '흔적의 길이는 무엇이 정할까요?' if ko else 'What sets the streak length?'
    return top,bottom


def panel(rgb,row,spoken,*,cue=None,wrong=None,lang='ko',first=None):
    """Compose a native pair into the 984 square. Change only the title bands."""
    i = row['id'] if cue is None else cue
    require(i!=51 or spoken or row['tick']==0,'Hold the common start until the speed change')
    tile = base.panel(rgb,row,spoken,cue=i,wrong=wrong,lang=lang,first=first)
    old = base.labels(i,spoken,first=first,lang=lang)
    new = labels(i,spoken,first=first,lang=lang)
    for j,line in enumerate(new):
        if line==old[j]:
            continue
        d = ImageDraw.Draw(tile)
        y = j*492
        d.rectangle((0,y,983,y+59),fill=INK)
        columns = (276,708) if '|' in line else (492,)
        room = 410 if len(columns)==2 else 850
        for x,s in zip(columns,line.split('|'),strict=True):
            a,b,u,v = base._bbox(x,y+28,s,36)
            require(60<=a<u<=924 and u-a<=room and y+6<=b<v<=y+54,'Check instrument strip '+s)
            text(d,x,y+28,s,WHITE,36,room,False)
    return tile


def samples():
    """126 cue pairs, three intervening word gates and 15 timing witnesses per language."""
    for i in score.VIEWS:
        multi = i in base.FIRST
        yield i,0 if i==51 else 30,False,False if multi else None
        if multi:
            yield i,30,False,True
        yield i,30,True,True if multi else None
        if i in (23,47,51):
            for tick in (0,1,2):
                yield i,tick,True,None
        elif i in (34,37,56):
            for tick in (0,60):
                yield i,tick,True,None


def sequence(model,draft):
    """Resolve only captured states. Never substitute for a missing image."""
    phrases = base.phrases(draft)
    result = []
    for i,t,spoken,first in samples():
        routed = resolve(model,i,t,spoken,first=first)
        kind,j = routed['primary']
        prior = routed['prior']
        require(kind=='pilot' and prior in (None,('pilot',72)),'Guide sample needs unrecorded pixels')
        word,rate = phrases[i]
        arrived = ([rate] if first else [])+([word] if spoken else [])
        result.append(dict(cue=i,tick=t,spoken=spoken,first=first,arrived=arrived,
                           serial=j,prior=prior and prior[1],pose=routed['row']))
    require(len(result)==144,'Changed pilot layout')
    return result


def proposal():
    """Text and recorded hashes only. This also works after a matching catalog lock."""
    docs = binding.build()
    if any(p.exists() for p in docs):
        require(all(p.is_file() and sha(p)==binding.signature(obj) for p,obj in docs.items()),
                'Incomplete or changed binding')
    plan = docs[binding.PLAN]
    model = states.plan()
    pilot = read(binding.RAW)
    items = sequence(model,plan)
    sources = {name:sha(P/name) for name in ('guide_shutter117.py','bind117.py','prep117_states.py',
               'exposure_cues117.py','guide117.py','explain117.py','score117.py','shutter117.py',
               'revision_windows.py','scene_windows.py','series.py')}
    return dict(n=117,lesson=binding.DRAFT,plan=binding.signature(plan),pilot=model['inputs']['pilot'],
                guides=model['inputs']['cards'],trace=pilot['trace'],font=pilot['inputs']['font'],
                sources=sources,sequence=digest(items),samplesPerLanguage=len(items),
                pendingPoses=len(model['toFilm']),pendingScore=model['scoreSha256'],
                size=984,phoneWidth=375,simulatedWordGates=True,actualWordTiming=False,
                finalCapture=False,localReviewOnly=True,fullPlayback=False,
                humanApproved=False,visualApproval=False,publicUseConfirmed=False)


def _pilot(root,info,pulse):
    model = states.plan()
    items = sequence(model,read(states.DRAFT))
    raw = read(binding.RAW)
    require(digest(items)==info['sequence'] and sha(FONT)==info['font']
            and sha(binding.RAW)==info['pilot'],'Check font, model or trial')
    def image(j):
        name = f'{j:05}.png'
        file = binding.local(states.PILOT/name,D)
        binary = file.read_bytes()
        require(sha256(binary).hexdigest()==raw['frames'][name],'Pilot changed '+name)
        with Image.open(BytesIO(binary)) as src:
            require(src.format=='PNG' and src.size==(1080,1080),'Unexpected trial geometry')
            return src.convert('RGB')

    wrong = image(72)
    sheets,records = {},[]
    for lang in ('ko','en'):
        for k,item in enumerate(items):
            if k%9==0:
                pulse()
                sheet = Image.new('RGB',(1125,1215),INK)
            i,j = item['cue'],item['serial']
            state = dict(first=item['first'],lang=lang)
            square = panel(image(j),item['pose'],item['spoken'],cue=i,
                           wrong=wrong if item['prior'] is not None else None,**state)
            strip = Image.new('RGB',(1080,1080),INK)
            strip.paste(square,(48,48))
            phone = strip.resize((375,375),Image.Resampling.LANCZOS)
            x,y = k%3*375,k//3%3*405
            sheet.paste(phone,(x,y))
            gate = 'word' if item['spoken'] else 'rate' if item['first'] else 'before'
            tag = f"D{score.VIEWS[i]}   cue {i}  +{item['tick']}   {gate}   #{j:03}"
            ImageDraw.Draw(sheet).text((x+15,y+375),tag,font=font(17),fill=WHITE)
            name = f'{lang}-{k//9:02}.png'
            records.append(dict(item,lang=lang,headers=labels(i,item['spoken'],**state),
                                source=raw['frames'][f'{j:05}.png'],panelRGB=sha256(square.tobytes()).hexdigest(),
                                sheet=name,slot=k%9))
            if k%9==8:
                path = root/name
                with path.open('xb') as out:
                    sheet.save(out,format='PNG')
                sheets[name] = sha(path)
    pulse()
    require(len(records)==288 and len(sheets)==32 and proposal()==info
            and all(sha(root/name)==pin for name,pin in sheets.items()),'Guide inputs or samples changed')
    pulse()
    path = root/'proof.json'
    proof = dict(inputs=info,sheets=sheets,records=records,
                 remaining='Inspect the phone sheets. Record the outstanding poses. Verify real whole-word timing and motion.')
    with path.open('xb') as out:
        out.write(binding.data(proof))
    require(sha(path)==binding.signature(proof),'Guide proof incomplete')
    return path,sha(path)


def pilot(key):
    info = proposal()
    require(key==digest(info),'Preview the same guide proposal before --pilot')
    root = binding.local(binding.Q/('shutter-guides-'+key[:16]),D)
    require(not root.exists() and not root.is_symlink(),'Review existing evidence before continuing')
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason()
            and not any((binding.catalog.ROOT/'work').glob('*worker.json')),'Busy')
    with reserve('117-shutter-guide-pilot'):
        def pulse():
            binding.windows.rev.active(g)
            binding.scope()
            require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                            for p in g.psutil.process_iter(['name']))
                    and not any((binding.catalog.ROOT/'work').glob('*worker.json')),'External worker or editor')
        pulse()
        require(info==proposal(),'Changed guide proposal')
        pulse()
        root.mkdir()
        return _pilot(root,info,pulse)


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Guide proposal only',digest(proposal()))
    elif len(sys.argv)==3 and sys.argv[1]=='--pilot':
        print(*pilot(sys.argv[2]))
    else:
        raise SystemExit('Preview, then --pilot DIGEST')
