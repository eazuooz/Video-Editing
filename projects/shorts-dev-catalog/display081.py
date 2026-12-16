"""The two math glyphs absent from Malgun Bold need Korean labels on the review copy."""
from PIL import ImageDraw
from grid081 import plate,tag,trace,titles,pose
import grid081 as pilot

replacement={50:'1.5 - 1 = 0.5초',51:'1.5 - 1.15 = ?',54:'1.5 - 1.15 = 0.35초',
             60:'30 ÷ 21  →  약 1.43배',85:'30 ÷ 31  →  약 0.97배',86:'30 ÷ 31  →  약 0.97배'}

def panel(folder,index,s):
    im=pilot.panel(folder,index,s)
    if s['id'] in replacement:
        # Restore the original Unity pixels in this label lane before typesetting.
        rect=(0,718,902,795)
        im.paste(plate(folder,index).crop(rect),rect)
        tag(ImageDraw.Draw(im),451,754,replacement[s['id']],pilot.white,41,804)
    return im

def grid(c,v,engine):
    folder=engine['folder']
    index=c['views'][v][2]
    row,=trace(folder)[index]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
