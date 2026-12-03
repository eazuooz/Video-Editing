"""Group final-master inspection frames for the four changed visual scenes."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[3];L=R/'projects/indie-publishing-trap/production/local';Q=L/'qa'
read=lambda p:json.loads(p.read_text('utf8'))
index=read(Q/'visual-frame-index.json');jobs=read(L/'visual-jobs.json')['jobs']
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',19);sheets=[];samples=[]
for sid in ['01','02','21','20']:
    j=next(j for j in jobs if j['id']==sid)
    rows=[x for x in index['samples'] if 120+j['startFrame']<=x['frame']<120+j['startFrame']+j['sceneFrames']]
    samples.extend(rows)
    for base in range(0,len(rows),9):
        canvas=Image.new('RGB',(1920,1170),'#17241d');draw=ImageDraw.Draw(canvas)
        for off,row in enumerate(rows[base:base+9]):
            x=(off%3)*640;y=(off//3)*390
            with Image.open(Q/row['file']) as im:canvas.paste(im.resize((640,360)),(x,y))
            draw.text((x+7,y+361),f"{row['seconds']:.2f}s scene{sid} "+row['reasons'][0],font=font,fill='white')
        file=Q/f'correction-{sid}-{base//9+1:02}.jpg';canvas.save(file,quality=90);sheets.append(file.relative_to(R).as_posix())
report={'masterSha256':index['masterSha256'],'sampleCount':len(samples),'contactSheets':sheets,'actuallyViewed':False}
(Q/'critical-correction-contacts.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
print(json.dumps(report,ensure_ascii=False))
