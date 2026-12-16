"""Centre the water label on the unobstructed water next to the test line."""
from PIL import ImageDraw
from grid082 import plate,tag,trace,titles as draft_titles,pose,project,panel as original,orange,ink,white,gold,say

titles={**draft_titles,57:'양 끝만 우회해요'}

def panel(folder,index,s):
    im=original(folder,index,s)
    if s['view']==4:
        x,y=project(s,(0,.49,s['z']))
        d=ImageDraw.Draw(im)
        d.ellipse((x-11,y-11,x+11,y+11),outline=ink,width=3,fill=gold)
    if s['id']==57:
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
        say(d,451,41,titles[57],white,40,806)
    if s['view']==14:
        # Restore the underlying deck before placing the callout in the water.
        box=(436,411,519,488)
        im.paste(plate(folder,index).crop(box),box)
        x,y=project(s,(3.24,0,0))
        d=ImageDraw.Draw(im)
        tag(d,x+106,y,'물',orange,40,122)
        d.line([(x+11,y),(x+68,y)],ink,6)
        d.line([(x+11,y),(x+68,y)],orange,3)
    return im


def grid(c,v,engine):
    folder=engine['folder']
    index=c['views'][v][2]
    row,=trace(folder)[index]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
