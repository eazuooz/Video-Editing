"""Draw above-water readings with glyphs available in the approved face."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from PIL import Image, ImageDraw

from series import P,sha,guard,reserve,disk
import readback114 as native
import tankview114 as view
import guide114 as guide
from guide114 import label, INK, MINT, GOLD, PINK


CHECK='23d9dc8d9b2e7a2255406558d8a4c705c22e72f44b55e3c631d0ddd497a7f2a1'
BEFORE=native.ROOT/'readback-4dc55f79fde6709c'/'report.json'
require=native.check


def number(value):
    # The approved face has a full-width minus, but no U+2212 glyph.
    return guide.number(value).replace('−','－')


def above(rgb,row,pair,lang='ko'):
    """Render the affected views from original upright panels, never over a previous guide."""
    require(row['view'] in (5,8) and lang in ('ko','en') and view.plate(rgb,pair[0])==(True,False),
            'Expected the upright range or surface panel')
    titles=[s.replace('−','－')for s in guide.titles(row,lang)]
    tile=Image.new('RGB',(984,984),INK)
    draw=ImageDraw.Draw(tile)
    for j,log in enumerate(pair):
        require((log['panel'],log['id'],log['tick'],log['camera'])==
                (j,row['id'],row['tick'],guide.camera(row,j)[-1]),'Wrong shot')
        y0=60+492*j
        tile.paste(rgb.crop((0,540*j,1080,540*(j+1))).resize((864,432),Image.Resampling.LANCZOS),(60,y0))
        label(draw,492,y0-32,titles[j],chip=False)
        def flag(name,text,color,off):
            a,b=log[name]
            x,y=round(60+a*.8),round(y0+b*.8)
            require(y0+26<=y<=y0+406,'Flag outside camera')
            d=1 if off>0 else -1
            line=(x+44*d,y,x+off-34*d,y)
            draw.line(line,fill=INK,width=10)
            draw.line(line,fill=color,width=5)
            label(draw,x+off,y,text,color,36,230)
        if row['view']==5:
            if j:
                flag('surfaceXY','수면 0' if lang=='ko' else 'Surface 0',MINT,-245)
                flag('pictureXY',number(log['state']['picture']),GOLD,214)
            else:
                for k in range(4):
                    x=104+k*71
                    fill=GOLD if k==0 else MINT
                    draw.rounded_rectangle((x,y0+31,x+62,y0+58),5,fill=INK,outline=fill,width=3)
                    amount=min(1,max(0,4*row['time']-k))
                    if amount:
                        draw.rectangle((x+5,y0+36,x+5+round(52*amount),y0+53),fill=fill)
        elif not j:
            flag('switchXY','스위치' if lang=='ko' else 'Switch',PINK,218)
        else:
            flag('rangeXY',number(log['state']['limit']),MINT,144)
            flag('switchXY','2',PINK,-236)
    return tile


def panel(rgb,row,pair,lang='ko'):
    if row['view'] in (5,8):
        return above(rgb,row,pair,lang)
    return view.panel(rgb,row,pair,lang)


def verify():
    require(sha(BEFORE)==CHECK,'Check native review')
    meta,job,rows,_,mapping=native.inputs()
    require(sha(P/'guide114.py')=='a2049390db0b3b653f4b1d75b4b6f2ce00c3e565c57bffd92e86567a754eba20',
            'Guide changed')
    marks=[]
    sample={'ko':[],'en':[]}
    counts={5:0,8:0}
    same=0
    chosen=[]
    for i,(row,(p,hashes,pair)) in enumerate(zip(rows,mapping,strict=True)):
        if row['view'] not in counts:
            continue
        rgb,result=native.screen.inspect(pair[0]['frame'],p.read_bytes(),row,pair,hashes)
        values={}
        neg=result['state']['picture']<0
        counts[row['view']]+=int(neg)
        for lang in sample:
            tile=panel(rgb,row,pair,lang)
            before=view.panel(rgb,row,pair,lang)
            changed=tile.tobytes()!=before.tobytes()
            require(neg==changed,('Unintended change',i,lang))
            if not neg:
                same+=1
            values[lang]=sha256(tile.tobytes()).hexdigest()
            if (row['id'],row['tick']) in ((23,30),(24,30),(24,59),(24,60),(25,12),(26,30),
                                          (33,0),(33,6),(33,7),(34,11),(34,12),(34,13)):
                sample[lang].append(tile)
                if lang=='ko':
                    chosen.append(i)
        marks.append(dict(index=i,negative=neg,panels=values))
    require(counts=={5:61,8:19} and len(chosen)==12,'Missed a signed reading')
    driver=sha(Path(__file__))
    folder=BEFORE.parent/('sign-'+driver[:16])
    folder.mkdir(exist_ok=True)
    sheets={}
    for lang,items in sample.items():
        buf=BytesIO()
        guide.contact_sheet(items).save(buf,format='PNG')
        dest=folder/(lang+'.png')
        native.film.tank.write_once(dest,buf.getvalue())
        sheets[lang]=sha(dest)
    report=folder/'check.json'
    native.film.tank.record(report,dict(source=driver,review=CHECK,negativeByView=counts,
        matchingUnsigned=same,marks=marks,chosen=chosen,sheets=sheets,visualReview=False,humanApproved=False))
    print(folder.name,sha(report),len(marks),counts,same)


if __name__=='__main__':
    if sys.argv[1:]!=['--check',CHECK]:
        raise SystemExit('Use --check with the native readback SHA')
    g=guard()
    if not native.idle(g) or not native.film.slot.clear(g) or native.WAIT.exists() or (native.W/'rush114-wait.json').exists():
        raise SystemExit('Wait for the current task')
    disk()
    with reserve('tank114-signs'):
        verify()
