# usage: still_src.py CODE MEDIA OUT.jpg t[:x0,y0,x1,y1] ...   -> exact frames (optionally cropped), stacked two per row
import sys, json, av
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H=Path('production/batches/sakurai-258'); sys.path.insert(0,str(H))
from inventory import load
state=load(H/'state.json')
code,media,out,*want=sys.argv[1:]
root=H/state['draftRoot'][code[0]]/code
src=load(root/'source-review.json')['media'][media]
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',26)
cells=[]
for w in want:
    t,_,crop=w.partition(':')
    t=float(t)
    with av.open(src['file']) as c:
        v=c.streams.video[0]; c.seek(int(max(0,t-1)*av.time_base))
        im=None
        for fr in c.decode(v):
            if fr.time is not None and fr.time>=t-1e-3:
                im=fr.to_image(); break
    if crop: im=im.crop(tuple(map(int,crop.split(','))))
    k=930/im.width; im=im.resize((930,round(im.height*k)))
    cell=Image.new('RGB',(930,im.height+36),'#222'); cell.paste(im,(0,36)); ImageDraw.Draw(cell).text((8,2),f'{t:.3f}s {crop}',font=F,fill='white'); cells.append(cell)
rows=[cells[i:i+2] for i in range(0,len(cells),2)]
sheet=Image.new('RGB',(1870,sum(max(c.height for c in r) for r in rows)),'#111'); y=0
for r in rows:
    for j,c in enumerate(r): sheet.paste(c,(j*940,y))
    y+=max(c.height for c in r)
sheet.save(out,quality=88); print(out,sheet.size)
