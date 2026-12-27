"""16:9 editorial overlays. Coordinates use the delivered 1920 x 1080 canvas."""
from core import *
from lake import lake,ease
from math import sin, cos, pi
from PIL import ImageOps
import random
gold='#ffdc79';white='#fffcf3';mint='#87edcf';coral='#ff907e';ink='#07131b';faint='#aabfc6';blue='#85c9ff'
nn=Image.Resampling.NEAREST
def clip(u):return max(0,min(1,u))
def span(u,a=.14,b=.84):return ease((u-a)/(b-a))
def blank():return Image.new('RGB',(1920,1080),'#071019')
def paste(im,p,x,y):
    im.paste(p,(round(x),round(y)),p if p.mode=='RGBA' else None)
@lru_cache(640)
def word(s,n,col,w,stroke):
    f=font(n,w);l,t,r,b=f.getbbox(s,stroke_width=stroke)
    p=Image.new('RGBA',(r-l+4,b-t+4))
    ImageDraw.Draw(p).text((2-l,2-t),s,fill=col,font=f,stroke_width=stroke,stroke_fill=ink)
    return p
def txt(im,x,y,s,n=44,c=white,w='Bold',anchor='c',maxw=1800,stroke=0):
    p=word(s,n,c,w,stroke)
    assert p.width<=maxw,(s,p.width,maxw)
    left=x-{'l':0,'c':p.width/2,'r':p.width}[anchor]
    assert -1<=left and left+p.width<=1921,(s,x,y,p.width)
    paste(im,p,left,y-p.height/2)
def label(im,x,y,s,c=gold,n=33,align='l'):
    p=word(s,n,c,'Bold',0)
    x=round(x if align=='l' else x-p.width-38)
    assert x>=0 and x+p.width+38<=1920,(s,x,p.width)
    d=ImageDraw.Draw(im);d.rectangle((x,y-32,x+p.width+38,y+32),ink)
    d.rectangle((x,y-32,x+5,y+32),c);paste(im,p,x+21,y-p.height/2)
def head(im,k,title,side='원리 시연'):
    txt(im,70,65,k,32,mint,anchor='l')
    txt(im,70,143,title,62,gold,'Black',anchor='l',maxw=1490)
    txt(im,1840,68,side,29,faint,'Medium','r')
def fit(pic,w,h,pixel=True):
    if pic.size==(w,h):return pic
    return ImageOps.fit(pic,(w,h),method=nn if pixel else Image.Resampling.BICUBIC)
def box(im,pic,x,y,w,h,pixel=True):
    paste(im,fit(pic,w,h,pixel),x,y)
def line(im,a,b,color=gold,th=7):
    d=ImageDraw.Draw(im)
    for width,c in [(th+5,ink),(th,color)]:d.line([a,b],fill=c,width=width)
def arrow(im,a,b,col=gold,th=7):
    line(im,a,b,col,th)
    x,y=b;theta=math.atan2(b[1]-a[1],b[0]-a[0])
    shapes=lambda length:[(x,y)]+[(x-length*cos(theta+t),y-length*sin(theta+t)) for t in [-.49,.49]]
    ImageDraw.Draw(im).polygon(shapes(32),col)
def ring(im,x,y,r,col=gold):
    d=ImageDraw.Draw(im)
    for delta,th,c in [(2,11,ink),(0,6,col)]:
        s=r+delta;d.ellipse((x-s,y-s,x+s,y+s),outline=c,width=th)
def bracket(im,x,y,w,h,c=gold):
    d=ImageDraw.Draw(im)
    d.rectangle((x-2,y-2,x+w+2,y+h+2),outline=ink,width=10)
    d.rectangle((x,y,x+w,y+h),outline=c,width=6)
def addr(im,key,caption=''):
    src=shots[key][0]
    label(im,52,66,'Emberwick  ·  Shikhar' if src==3 else 'Pixelcore  ·  트렌드딸깍',mint,29)
    if caption:label(im,1868,66,caption,gold,30,'r')
def fullcut(im,key,u,tier='',scale=1,cx=.5,cy=.5):
    p=excerpt(key,clip(u));w=p.width/scale;h=p.height/scale
    x=round((p.width-w)*cx);y=round((p.height-h)*cy)
    box(im,p.crop((x,y,x+round(w),y+round(h))),0,0,1920,1080,False)
    addr(im,key,tier)
def lakex(im,pic,y=59,h=135,x=0):
    box(im,pic.crop((x,y,x+round(16*h/9),y+h)),0,0,1920,1080)
def compare(im,left,right,la,lb,lc=gold,rc=mint):
    for pic,x,s,c in [(left,65,la,lc),(right,979,lb,rc)]:
        box(im,pic,x,248,874,546)
        label(im,x+20,301,s,c,34)
        ImageDraw.Draw(im).line((x,806,x+873,806),c,5)
def hero(im,pic,u,lines,mark='',tone=gold):
    # A square view preserves sky, hull and water on one side of the screen.
    box(im,pic,0,0,1030,1080)
    if mark:txt(im,1109,245,mark,36,mint,anchor='l')
    for i,s in enumerate(lines):
        txt(im,1108,365+i*108,s,72,tone if i==len(lines)-1 else white,'Black','l',746)
def catpop(im,pose,u,pt=(1585,643)):
    if .13<u<.91:
        s=round(248*min(span(u,.13,.25),1-span(u,.82,.91)))
        if s>=6:paste(im,cat(pose).resize((s,s),Image.Resampling.LANCZOS),pt[0]-s//2,pt[1]-s//2)
@lru_cache(12)
def sample(name,n,mode='final'):
    f=(str(n).zfill(4) if mode=='final' else mode+str(n))+'.png'
    with Image.open(B/'captures'/name/f) as pic:return pic.convert('RGB')
def official(im,name,n,caption):
    box(im,sample(name,n),0,0,1920,1080)
    label(im,58,64,'Pixelcore  /  '+name,mint)
    label(im,1862,64,caption,gold,31,'r')
def source_pair(im,key,u,title,note,sub):
    p=excerpt(key,u)
    head(im,note,title,'자료  ·  트렌드딸깍')
    box(im,p,70,223,1232,693,False)
    for i,s in enumerate(sub):
        txt(im,1360,337+88*i,s,46,gold if i==0 else white,'Bold','l',505)
def control(im,t,selected):
    for i,cmd in enumerate(['←','일시 정지','→']):
        x=691+182*i;col=gold if i==selected else white
        ImageDraw.Draw(im).rectangle((x,755,x+165,842),fill=ink,outline=col,width=4)
        txt(im,x+82,797,cmd,35 if i==1 else 46,col)
def banner(im,x,y,msg,c):
    label(im,x,y,msg,c,37)
def viewstrip(im,names,u):
    # Input, lighting and composite come from exactly the same simulation tick.
    for j,(mode,lab) in enumerate(names):
        x=56+611*j
        pic=sample('tipping',120,mode)
        box(im,pic,x,307,586,331)
        txt(im,x+293,247,lab,42,mint if j==len(names)-1 else white)
        if j:arrow(im,(x-58,715),(x+48,715),gold,4)
def stages(im,u):
    head(im,'LAYER  /  레이어','어떤 순서로 그리면 될까요?')
    for idx,(title,pic) in enumerate([('숲과 하늘',lake(0,0,0,0,0)),('수면',lake(0,0,0,1,0)),('배와 등불',lake(u*3,0,1))]):
        x=58+616*idx
        if u>.2*idx:
            box(im,pic,x,227,566,529)
            txt(im,x+283,820,str(idx+1)+'    '+title,43,gold if idx==2 else white)
def strips(im,k,u,t):
    step={'c03':1,'c04':2,'c05':3,'c06':4,'c09':6,'c10':6,'c11':6}[k]
    if k=='c04' and u<.46:step=1
    title={'c03':'등불 아래에 세로로 빛을 그립니다','c04':'세로 띠를 가로로 자릅니다','c05':'각 줄을 양옆으로 옮깁니다','c06':'줄 사이에 물색을 남깁니다','c09':'Sine Wave (사인파)','c10':'곡선을 따라 빛의 중심을 옮깁니다','c11':'시간을 흘려보내면 물결이 됩니다'}[k]
    head(im,'02   /   수면의 반사광',title)
    tm=1.5 if k in ('c09','c10') else t
    p=lake(tm,0,stage=step)
    box(im,p.crop((1,86,139,219)),72,202,689,666)
    if k=='c09':
        # Rotate the actual same waveform from horizontal to vertical.
        a=span(u,.36,.88)*pi*.5
        d=ImageDraw.Draw(im)
        d.rectangle((820,208,1850,868),fill=ink)
        def rot(dx,dy):
            return (1330+dx*cos(a)+dy*sin(a),520+dx*sin(a)-dy*cos(a))
        d.line([rot(-328,0),rot(328,0)],fill=faint,width=4)
        pts=[rot(i,124*sin((34+(i+305)/12.34)*.29-tm*3.6)) for i in range(-305,306)]
        d.line(pts,fill=mint,width=8)
        px,py=pts[round(610*u)];d.ellipse((px-12,py-12,px+12,py+12),fill=gold)
        return
    area=p.crop((44,162,92,216))
    box(im,area,843,202,594,666)
    bracket(im,837,196,606,678)
    if step<6:
        li={1:['등불을 기준으로','빛의 중심 잡기'],2:['세 칸 중','한 칸 비우기'],3:['←  왼쪽 두 칸','→  오른쪽 한 칸'],4:['밝은 줄과','어두운 틈']}[step]
        for i,x in enumerate(li):txt(im,1675,451+91*i,x,42,white if i==0 else gold,maxw=413)
        if step==3:
            arrow(im,(1150,505),(1072,505),mint,6)
            arrow(im,(1150,547),(1200,547),coral,6)
    else:
        d=ImageDraw.Draw(im)
        xC=1665
        d.line((xC,212,xC,863),faint,2)
        pts=[(xC+115*sin((34+i/12.34)*.29-tm*3.6),202+i) for i in range(665)]
        d.line(pts,fill=mint,width=8)
        ix=round(80+480*u);x,y=pts[ix]
        d.ellipse((x-11,y-11,x+11,y+11),fill=gold)
        line(im,(x-14,y),(1145+99*sin((34+ix/12.34)*.29-tm*3.6),y),gold,4)
def letters(im,y,msg,n=45):
    txt(im,960,y,msg,n,white,'Bold')
