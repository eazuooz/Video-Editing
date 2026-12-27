"""Original pixel stage. All coordinates, including the light, live in a 240×240 grid."""
from functools import lru_cache
import math, random
import numpy as np
from PIL import Image,ImageDraw

S=240
Y,X=np.mgrid[:S,:S].astype('float32')
WATER=128
def ease(t):
    a=max(0,min(1,t))
    return a*a*(3-2*a)

def pine(d,r,x,y,h,c,glint):
    d.line((x,y,x,y-h),c,1 if h<48 else 3)
    for j in range(2,11):
        w=max(1,int(.022*h*j))
        yy=y-h+j*h//12
        d.polygon([(x,yy-h//4),(x-w,yy+2),(x-1,yy),(x+w,yy+1)],c)
        if h>23:
            for k in range(w*2):
                a=r.randint(-w,w)
                p=yy-int((w-abs(a))*.61)+r.randint(-1,3)
                d.line((x+a,p,x+a,p+r.randint(0,3)),glint if a>0 and r.random()<.18 else c)

@lru_cache(None)
def backdrop():
    r=random.Random(172)
    a=np.zeros((S,S,3),np.uint8)
    night=[(0,[5,15,39]),(32,[23,53,89]),(64,[41,99,128]),(95,[97,176,176]),(128,[249,189,136]),(240,[9,27,43])]
    for c in range(3):
        a[:,:,c]=np.interp((Y//3)*3,[p[0] for p in night],[p[1][c] for p in night])
    halo=np.exp(-((X-151)**2+(Y-49)**2)/1450)
    im=Image.fromarray((a+halo[:,:,None]*[34,49,38]).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for j in range(186):
        x,y=r.randrange(S),r.randrange(89)
        color=r.choice(['#8bb2c6','#507597','#eae5c7','#aadee5'])
        d.point((x,y),color)
        if j%29==0:
            d.line((x-1,y,x+1,y),color);d.line((x,y-2,x,y+2),color)
    d.ellipse((131,29,171,69),'#c1e3d4')
    d.ellipse((132,30,170,68),'#fff4cc')
    for x,y,w in [(143,40,4),(141,46,2),(140,54,5),(145,58,2),(157,35,2),(166,46,3)]:
        d.ellipse((x-w,y-w,x+w,y+w),'#f3ebc6')
    for cx,cy,w in [(95,59,49),(205,43,48),(166,68,37),(29,78,53),(16,48,33)]:
        for i in range(25):
            x,y=cx+r.randint(-w,w),cy-r.randint(0,5)
            d.line((x,y,x+r.randint(4,25),y),'#6cafbc' if i>5 else '#bbd5ce')
    for z,(y,dy,c) in enumerate([(92,13,'#477e95'),(104,9,'#305971'),(117,7,'#1f455b')]):
        for x in range(S):
            p=y+int(6*math.sin(x/21+z*3)+dy*math.sin(x/49+z)+r.random()*1.3)
            d.line((x,p,x,128),c)
            if z and r.random()<.25:pine(d,r,x,p+1,r.randrange(4,14),c,c)
    for x in range(-3,S+4,3):
        h=8+int(abs(x-126)**2/330)
        pine(d,r,x,127,r.randint(5,h+2),'#173546','#235568')
    for j in range(22):
        x=r.randint(57,176)
        y=126-r.randint(0,4)
        d.line((x,y,x+1,y),r.choice(['#ffc677','#e69c64','#90c6c6']))
    # A cabin on pilings at the far bank.
    for x in (36,52,80,96):d.rectangle((x,111,x+2,128),'#091d2a')
    d.rectangle((31,92,81,119),'#352635')
    for y in range(93,119,3):d.line((31,y,80,y),'#744338')
    d.rectangle((38,93,44,117),'#241f2a')
    d.rectangle((51,98,70,111),'#ff9851')
    for x in (52,59,66):
        d.rectangle((x,99,x+3,108),'#ffdd83')
        d.line((x,99,x+3,99),'#fffcc8')
    d.line((50,103,71,103),'#813930')
    d.rectangle((32,120,102,122),'#1d1e2a')
    d.line((32,119,102,119),'#c57d55')
    d.rectangle((65,73,71,89),'#142735')
    d.polygon([(23,94),(54,72),(89,94)],'#0a2233')
    for k in range(6):
        d.line((33-k,93-k,54,78-k,81+k,93-k),'#23465a')
    d.line((21,94,54,71,89,94),'#427588',2)
    d.line((28,94,83,94),'#feac59')
    for x,h in [(1,111),(15,79),(22,66),(204,52),(225,99),(235,113)]:
        pine(d,r,x,129,h,'#081e2d','#204555')
    return np.asarray(im).copy()

@lru_cache(None)
def sprite():
    # Wooden skiff with a small, scarf-wearing calico passenger.
    im=Image.new('RGBA',(148,54));d=ImageDraw.Draw(im)
    dark='#160f23'
    d.polygon([(0,27),(16,31),(127,31),(147,24),(132,46),(113,51),(26,51),(10,43)],dark)
    d.polygon([(4,30),(16,33),(126,33),(142,28),(130,43),(113,48),(26,48),(12,42)],'#724034')
    d.line((4,30,16,33,126,33,142,28),'#c58851',2)
    for y in [37,42,46]:
        x=(y-31)+4
        d.line((x,y,145-x,y),'#382130')
        d.line((x+2,y+1,138-x,y+1),'#a05936')
    for x in (20,51,84,118):
        d.rectangle((x,32,x+3,44),'#352335')
        d.rectangle((x,32,x+3,34),'#cb8555')
        d.point((x+1,39),'#ffe2a1')
    d.line((92,25,100,20,105,23,102,29,94,30),'#341a25',5)
    d.line((92,25,100,20,105,23,102,29,94,30),'#fac694',2)
    d.ellipse((68,17,96,32),dark);d.ellipse((70,19,94,32),'#d49255')
    d.rectangle((72,24,79,31),'#fff2d2')
    d.polygon([(66,15),(66,2),(74,7),(83,6),(89,1),(91,15),(87,22),(70,22)],dark)
    d.polygon([(68,15),(68,5),(74,9),(83,8),(88,5),(89,16),(85,21),(71,21)],'#fff0ca')
    d.polygon([(68,5),(75,9),(72,13),(68,14)],'#f18d42')
    d.polygon([(81,9),(88,5),(89,12),(85,14)],'#352439')
    for x in (71,81):d.rectangle((x,14,x+1,16),dark)
    d.line((75,17,77,17),'#9d4b39')
    d.rectangle((71,22,88,24),'#da372d');d.line((87,22,99,17,105,17),'#ea5430',2)
    return np.array(im)

@lru_cache(None)
def shore():
    r=random.Random(21)
    im=Image.new('RGBA',(S,S));d=ImageDraw.Draw(im)
    for x0 in (0,238):
        for i in range(68):
            x=x0+r.randint(-54,54)
            y=221+r.randrange(25)+int(abs(x0-x)*.3)
            w=r.randint(7,20)
            col=r.choice(['#09202d','#0e323b','#164949','#0b2333','#236166'])
            d.ellipse((x-w,y-4,x+w,y+4),col)
            d.line((x-w//2,y-4,x+w//2,y-4),'#418677')
            if i%3==1:d.line((x,y,x+r.randint(-5,7),y-r.randint(9,28)),'#08212d',2)
    return im

@lru_cache(None)
def water_data():
    y,x=np.mgrid[128:240,0:240].astype('float32')
    rng=np.random.default_rng(10)
    phase=rng.uniform(0,6.28,(112,1)).astype('float32')
    return x,y-128,phase

def lake(t,light=0,power=1,water=1,boat=1,ghost=False,occlude=False,stage=0):
    # light 0..1 traverses the SAME hull. Water slope varies with depth and time.
    t=round(t*60)/60
    x0=68+round(106*light)
    scene=backdrop().copy()
    d=ImageDraw.Draw(img:=Image.fromarray(scene))
    for i in range(18):
        x=round(6+(i*23+math.sin(i*3+t*.7)*8)%232);y=round(96+(i*43)%51+math.cos(i+t)*4)
        if math.sin(i*7+t*1.8)>.18:d.point((x,y),'#ffe38c')
    scene=np.array(img)
    x,y,q=water_data()
    amp=(1+y*.065)
    surface=(np.sin(x*.053+y*.44+t*1.6+q)*.9+np.cos(x*.14+y*.7-t*1.1+q*.2)*.55)*amp
    wave=np.rint(surface).astype(int)
    mirror=scene[(127-y*.93+wave*.38).clip(0,127).astype(int),(x+wave).clip(0,239).astype(int)]
    sea=mirror.astype('float32')*.51+[1,17,29]
    micro=(np.sin(.27*x+.7*y+q+t*1.65)+np.sin(.195*x-.54*y-q-t))
    sea+=np.where(micro>1.33,19,0)[:,:,None]*np.array([.54,1.,1.25])
    moon=np.exp(-((x-151+wave*1.7)/(7+y*.2))**2)
    sea+=moon[:,:,None]*np.where(micro[:,:,None]>.2,1.,.15)*[53,98,112]
    # A band of light broken into moving, uneven horizontal glints.
    sourceX=68 if ghost else x0
    mid=sourceX+wave*1.8+np.sin(y*.85+t+q)*(y*.062)
    reflection=np.exp(-((x-mid)/(4+y*.089))**2)*np.clip((y-28)/13,0,1)
    grain=np.clip((micro+.59)*1.85,0,1)
    sea+=power*(not stage)*(reflection*(.13+.94*grain))[:,:,None]*[278,168,55]
    sea+=power*np.exp(-((x-sourceX)**2+(y-45)**2)/660)[:,:,None]*[69,29,9]
    if stage:
        # A progressively built diagram using the actual lake as a backdrop.
        if stage < 3: offset=0
        elif stage == 3: offset=np.where((y//3)%2==0,-2,1)
        elif stage == 5: offset=np.random.default_rng(int(t*23)).integers(-10,10,(112,1))
        else: offset=np.rint(8*np.sin(y*.29-t*3.6))
        illum=(np.abs(x-sourceX-offset)<5)&(y>=34)&(y<92)
        if stage>=2:illum &= (y%3!=0)
        if stage>=4:illum &= (y%15!=3)&(y%15!=4)
        sea[illum]=[255,212,91]
    h=round(water*112)
    scene[128:]=[6,21,34]
    if h:scene[128:128+h]=sea[:h].clip(0,255).astype('uint8')
    im=Image.fromarray(scene);d=ImageDraw.Draw(im)
    if boat>0:
        hull=Image.fromarray(sprite());oy=111+round(1.05*math.sin(2.5*t))
        for i in range(8):
            xx=72+i*14+round(5*math.sin(t+i))
            d.line((xx,oy+52+i%3,xx+6,oy+52+i%3),'#66a7a3')
        # The carriage rolls along the gunwale, away from the passenger.
        y0=oy+13-round(23*math.sin(light*math.pi))
        d.line((x0+7,oy+31,x0+7,y0-9,x0,y0-9,x0,y0-6),'#261e2b',2)
        im.paste(hull,(46,oy),hull)
        d.rectangle((x0-5,y0-6,x0+5,y0+7),'#2b2229')
        d.rectangle((x0-4,y0-5,x0+4,y0+6),'#ff9b32' if power>.15 else '#5d5262')
        d.rectangle((x0-2,y0-4,x0+2,y0+5),'#fff8ab' if power>.15 else '#776471')
        d.line((x0-5,y0-7,x0+5,y0-7),'#e5af63')
        if power:
            region=(X-x0)**2+(Y-y0)**2
            glow=(np.exp(-region/710)*.36+np.exp(-region/110)*.91)*power*(.97+.03*math.cos(t*7))
            im=Image.fromarray((np.asarray(im)+glow[:,:,None]*[232,111,22]).clip(0,255).astype('uint8'))
        if math.cos(t*2.1)>.932:
            for ex in [117,127]:
                d.rectangle((ex,oy+14,ex+1,oy+16),'#ffedcf')
                d.line((ex-1,oy+15,ex+2,oy+15),'#452b33')
    if occlude: im.paste(Image.fromarray(scene[144:].copy()),(0,144))
    im.paste(shore(),(0,0),shore())
    return im
