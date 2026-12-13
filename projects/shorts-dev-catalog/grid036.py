"""Keep the original view unobstructed until the audience has seen the change."""
from grid032 import points, sample, caption, Image, ImageDraw, white, gold, mint, navy


def grid(c,t,engine):
    shot,local,index=c['views'][t]
    assert t==local and c['shot']==shot
    row=points(engine['folder'],engine['trace'])[index]
    assert int(row['view'])==int(shot[1:])
    name=f'{index:05}.png'
    im=sample(engine['folder'],name,engine['hashes'][name]).resize((902,902),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    tick=float(row['tick'])
    i=c['id']
    def ring(x,y,r,color=gold):
        for size,ink in [(12,navy),(7,color)]:
            d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=size)
    if i==4:
        for x in (215,687):
            caption(d,x,104,'같은 폭',white,39,290)
    elif i==11:
        ring(451,112,68)
    elif i==19 and 112<=tick<=138:
        ring(802,342,86)
    elif i==28:
        for j,x in enumerate([213,402,500,689],1):
            caption(d,x,233,str(j),gold,44,60)
    elif i==29 and int(row['merge']):
        caption(d,217,223,'한 다리',mint,40,280)
    elif i==31:
        ring(451,112,79)
    return im
