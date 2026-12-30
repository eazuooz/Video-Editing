"""#117 D11/D12. Align the second label with the six-degree ruler mark.

Use resolve, labels and panel in place of guide_shutter117's interface. Only
--pilot KEY opens PNGs. Its two sheets compare ruler strips at phone scale,
with existing reviewed samples on the left and corrected samples on the right.
"""
from hashlib import sha256
from io import BytesIO
import sys

from PIL import Image, ImageDraw

import guide_shutter117 as old
from guide_shutter117 import binding, labels, resolve, INK, WHITE, font
from scene_windows import digest, require
from series import D, P, W, guard, read, reserve, sha

PROOF = binding.Q/'shutter-guides-80a6e1131cbc1825/proof.json'
PROOF_SHA = '43573527fb8008025c3f89eeea92117d170f0533b4a3f6a04e897692fc01d2f3'
REVIEW = P/'trials/117-shutter-guide-review-v1.json'
REVIEW_SHA = '8b1352c9d9699448887449285e6a47e225fbbdaa8f2c430fd7d99b6011132aad'


def boxes(row,spoken,*,cue=None,first=None):
    """Exclusive old and new label rectangles in the native 984 square."""
    i = row['id'] if cue is None else cue
    view,last = old.base._state(i,spoken,first)
    if not ((view==11 and last>=49) or (view==12 and last>=51)):
        return None
    steps = [lane['step'] for lane in old.score.validate(row)]
    require(row['id']==i and steps==([12,6] if view==11 else [6,12]),'Check rotor ruler')
    x = (276,708)[steps.index(6)]
    # explain117.gap uses a 20 px/degree scale starting at x-120.
    # Move the existing glyphs intact, clear of Now and the ring at y=646.
    return (x+50,592,x+146,633),(x-48,592,x+48,633)


def panel(rgb,row,spoken,*,cue=None,wrong=None,lang='ko',first=None):
    tile = old.panel(rgb,row,spoken,cue=cue,wrong=wrong,lang=lang,first=first)
    change = boxes(row,spoken,cue=cue,first=first)
    if change:
        src,dst = change
        glyph = tile.crop(src)
        tile.paste(INK,src)
        tile.paste(glyph,dst)
    return tile


def affected(doc,lang):
    for r in doc['records']:
        if r['lang']==lang and boxes(r['pose'],r['spoken'],cue=r['cue'],first=r['first']):
            yield r


def proposal():
    """Reuse the prior simulated gates and native frame addresses without opening images."""
    require(sha(PROOF)==PROOF_SHA and sha(REVIEW)==REVIEW_SHA,'Changed shutter review')
    doc = read(PROOF)
    require(doc['inputs']==old.proposal() and len(doc['records'])==288,'Check guide inputs')
    rows = [list(affected(doc,lang)) for lang in ('ko','en')]
    require(all(len(group)==13 and all(r['prior'] is None for r in group) for group in rows),
            'Expected 13 ruler samples per language')
    return dict(n=117,guideProof=PROOF_SHA,review=REVIEW_SHA,source=sha(P/'guide_gap117.py'),
                plan=doc['inputs']['plan'],samples=digest(rows),samplesPerLanguage=13,
                phoneWidth=375,crop=[0,187,375,270],simulatedWordGates=True,
                actualWordTiming=False,fullPlayback=False,visualApproval=False,
                humanApproved=False,publicUseConfirmed=False,localReviewOnly=True)


def _png(path,pin,size):
    data = binding.local(path,D).read_bytes()
    require(sha256(data).hexdigest()==pin,'Changed sample '+path.name)
    with Image.open(BytesIO(data)) as im:
        require(im.format=='PNG' and im.size==size,'Unexpected guide geometry')
        return im.convert('RGB')


def _compare(r,sheet):
    rgb = _png(old.states.PILOT/f"{r['serial']:05}.png",r['source'],(1080,1080))
    args = (rgb,r['pose'],r['spoken'])
    opts = dict(lang=r['lang'],cue=r['cue'],first=r['first'])
    before = old.panel(*args,**opts)
    require(sha256(before.tobytes()).hexdigest()==r['panelRGB'],'Prior panel changed')
    after = panel(*args,**opts)
    src,dst = boxes(*args[1:],cue=r['cue'],first=r['first'])
    blank = Image.new('RGB',(96,41),INK).tobytes()
    require(before.crop(dst).tobytes()==after.crop(src).tobytes()==blank and
            before.crop(src).tobytes()==after.crop(dst).tobytes()!=blank,'Check ruler labels')
    restored = after.copy()
    restored.paste(before.crop(src),src)
    restored.paste(INK,dst)
    require(restored.tobytes()==before.tobytes(),'Other pixels changed')
    def phone(tile):
        strip = Image.new('RGB',(1080,1080),INK)
        strip.paste(tile,(48,48))
        return strip.resize((375,375),Image.Resampling.LANCZOS)
    x,y = r['slot']%3*375,r['slot']//3*405
    prior = sheet.crop((x,y,x+375,y+375))
    require(phone(before).tobytes()==prior.tobytes(),'Prior phone sample changed')
    return prior,phone(after),sha256(after.tobytes()).hexdigest()


def _pilot(root,info,pulse):
    doc = read(PROOF)
    require(sha(old.FONT)==doc['inputs']['font'] and sha(binding.RAW)==doc['inputs']['pilot'],
            'Changed font or Unity trial')
    records,sheets = [],{}
    for lang in ('ko','en'):
        page = Image.new('RGB',(750,13*106),INK)
        draw = ImageDraw.Draw(page)
        current = None
        for k,r in enumerate(affected(doc,lang)):
            if current!=r['sheet']:
                pulse()
                current = r['sheet']
                sheet = _png(PROOF.parent/current,doc['sheets'][current],(1125,1215))
            left,right,pin = _compare(r,sheet)
            y = k*106
            tag = f"{lang}  D{r['pose']['view']}  cue {r['cue']} +{r['tick']}  "
            tag += 'word' if r['spoken'] else 'before'
            draw.text((10,y),tag+'   |   original',font=font(16),fill=WHITE)
            draw.text((385,y),'6 degrees   |   corrected',font=font(16),fill=WHITE)
            page.paste(left.crop(info['crop']),(0,y+22))
            page.paste(right.crop(info['crop']),(375,y+22))
            records.append(dict(sheet=current,slot=r['slot'],serial=r['serial'],lang=lang,row=k,
                                original=r['panelRGB'],corrected=pin))
        path = root/(lang+'.png')
        with path.open('xb') as out:
            page.save(out,format='PNG')
        sheets[path.name] = sha(path)
    pulse()
    require(len(records)==26 and proposal()==info and all(sha(root/k)==s for k,s in sheets.items()),
            'Changed evidence or incomplete comparison')
    pulse()
    proof = dict(inputs=info,records=records,sheets=sheets,
                 pending='Inspect both strips, then verify actual words and motion in the final layout.')
    path = root/'proof.json'
    with path.open('xb') as out:
        out.write(binding.data(proof))
    require(sha(path)==binding.signature(proof),'Incomplete guide proof')
    return path,sha(path)


def pilot(key):
    info = proposal()
    require(key==digest(info),'Preview the same gap proposal before --pilot')
    root = binding.local(binding.Q/('shutter-gap-'+key[:16]),D)
    require(not root.exists() and not root.is_symlink(),'Inspect existing evidence first')
    g = guard()
    siblings = binding.catalog.ROOT/'work'
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason()
            and not any(siblings.glob('*worker.json')),'Busy')
    with reserve('117-shutter-gap-pilot'):
        def pulse():
            binding.windows.rev.active(g)
            binding.scope()
            require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                            for p in g.psutil.process_iter(['name']))
                    and not any(siblings.glob('*worker.json')),'External worker or editor')
        pulse()
        require(info==proposal(),'Changed gap proposal')
        pulse()
        root.mkdir()
        return _pilot(root,info,pulse)


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Ruler proposal only',digest(proposal()))
    elif len(sys.argv)==3 and sys.argv[1]=='--pilot':
        print(*pilot(sys.argv[2]))
    else:
        raise SystemExit('Preview, then --pilot DIGEST')
