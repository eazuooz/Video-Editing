"""Read measured arm centres and speed in the two physical comparisons in 119."""
from math import dist, hypot
from PIL import Image, ImageDraw
from checks119 import check, position, vec
from guide119 import INK, MINT, GOLD, PAPER, text, ring

TRIALS = {4: ('loose','joined'), 12: ('rest','shoulder')}
HEADINGS = {
    4: {'ko': ('연결 해제','관절 연결'), 'en': ('Loose parts','Jointed parts')},
    12: {'ko': ('밀지 않음','어깨 밀기'), 'en': ('No push','Shoulder push')}
}


def labels(row, cameras, archive, lang):
    i,v = row['id'],row['view']
    check(v in TRIALS and lang in ('ko','en') and
          (16 <= i <= 19 if v == 4 else 51 <= i <= 53), 'Wrong arm cue')
    check(len(cameras)==4 and len({c['time'] for c in cameras})==1 and
          len({c['frame'] for c in cameras})==1, 'Mixed exposures')
    for j,c in enumerate(cameras):
        check((c['view'],c['trial'],c['panel'],c['column']) ==
              (v,TRIALS[v][j%2],j//2,j%2), 'Mixed arms or views')
    t = cameras[0]['time']
    check(t == (row['a']*(60-row['tick']) + row['b']*row['tick'] + 30)//60,
          'Comparison belongs to a different physics step')
    lines = list(HEADINGS[v][lang])
    for trial in TRIALS[v]:
        f = archive[trial][t]
        if v == 4:
            # This is centre-to-centre distance, not a gap at the elbow joint.
            cm = 100 * dist(position(f,3),position(f,4))
            tag = '두 점 사이' if lang=='ko' else 'Centres'
            lines.append(f'{tag}  {cm:.1f} cm')
        else:
            speed = hypot(*vec(f['pieces'][3]['v']))
            tag = '위팔' if lang=='ko' else 'Upper arm'
            lines.append(f'{tag}  {speed:.2f} m/s')
    return lines


def mark(im,c):
    d = ImageDraw.Draw(im)
    upper,lower = [tuple(c['centres'][j:j+2]) for j in (6,8)]
    if c['view'] == 4:
        # Leave the upper two cameras unobstructed for the actual fall.
        if c['panel']:
            for ink,width in ((INK,10),(PAPER,5)):
                d.line((upper,lower),fill=ink,width=width)
            for p,ink in ((upper,GOLD),(lower,MINT)):
                x,y = p
                d.ellipse((x-12,y-12,x+12,y+12),ink,INK,4)
    elif c['panel']:
        ring(d,upper,MINT,19)
    elif c['trial']=='shoulder' and c['time']<=1:
        x,y = c['point']
        for ink,w in ((INK,15),(GOLD,8)):
            d.line((x-105,y,x-20,y),fill=ink,width=w)
        d.polygon([(x-7,y),(x-41,y-20),(x-41,y+20)],fill=GOLD,outline=INK,width=3)


def panel(rgb,row,cameras,archive,lang):
    check(rgb.size==(1080,1080),'Expected four physical views')
    lines = labels(row,cameras,archive,lang)
    tile = Image.new('RGB',(984,984),INK)
    pen = ImageDraw.Draw(tile)
    for j,(c,label) in enumerate(zip(cameras,lines,strict=True)):
        col,side = j%2,j//2
        x,y = col*540,side*540
        part = rgb.crop((x,y,x+540,y+540))
        mark(part,c)
        tile.paste(part.resize((432,432),Image.Resampling.LANCZOS),(60+col*432,60+side*492))
        text(pen,276+col*432,29+side*492,label,(MINT,GOLD)[col] if not side else PAPER)
    for y in (60,552):
        pen.line((492,y,492,y+431),INK,width=5)
    return tile
