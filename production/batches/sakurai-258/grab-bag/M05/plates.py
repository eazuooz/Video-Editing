from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=8 else 10 for i in range(1,9)}
TITLES=["불이 켜진 방에서 찾아보세요","집에서 부르는 이름","여기가 단추 자리","소파에 자리가 나면","정말 잠든 걸까요?","코앞에 둔 꼬리","오늘의 마지막 할 일","불 끄기 전 한 번 더"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from PIL import ImageDraw
from math import cos,pi

CAMERA={1:'room',2:'cat-motion',3:'walk-source',4:'sofa-entry',
        5:'cat-motion',6:'cat-motion',7:'room',8:'cat-motion'}

def view(im,u,grab,key,seconds,crop):
    src=grab(key,seconds)
    im.paste(src.crop(crop).resize((1920,1080),3))

def label(im,x,y,text):
    d=ImageDraw.Draw(im)
    fg=ink(text,35,WHITE)
    d.rounded_rectangle((x-21,y-16,x+fg.width+21,y+fg.height+14),20,fill=BG)
    im.paste(fg,(x,y),fg)

def zoom(crop,progress):
    left,top,w,h=crop
    a=.5-.5*cos(pi*progress)
    return (round(a*left),round(a*top),round(1920+a*(left+w-1920)),round(1080+a*(top+h-1080)))

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==8 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    key=CAMERA[n]
    crop=FULL
    elapsed=t/60
    marker=None
    if n==1:
        at=min(10.29,elapsed)
        if k==2:marker=(1148,763,113)
        if k==3:
            at=51+min(6,(t-starts[k])/60)
    elif n==2:
        at=min(11.96,11.96*progress)
        crop=zoom((360,235,1264,711),progress)
    elif n==3:
        at=min(11.96,11.96*progress)
        if k>=2:crop=zoom((190,142,1520,855),min(1,(t-starts[2])/210))
    elif n==4:
        # Standing beside the seat, sitting, book up, then reading.
        if k==0:at=4.4+2.45*u
        elif k==1:at=6.85+2.8*u
        else:at=min(23.93,9.65+(t-starts[2])/60)
    elif n==5:
        at=min(11.97,11.97*progress)
        crop=(540,316,1404,802)
        if k==1:marker=(1350,372,141)
    elif n==6:
        at=min(11.97,11.97*progress)
        crop=(550,390,1398,867)
        if k==1:marker=(616,630,111)
    elif n==7:
        at=min(76,69+elapsed) if k<2 else min(81.75,79+u*2.7) if k==2 else 5+4*u
    else:
        at=min(11.98,elapsed)
        crop=zoom((438,270,1056,594),1-progress)
    im=Frame('', '').im
    view(im,u,grab,key,at,crop)
    label(im,98,74,'얌얌코딩   ·   유니티 로파이 방')
    if marker:
        x,y,r=marker
        ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),outline=Y,width=6)
    if n==2:label(im,98,158,'방 안의 삼색이   ·   오늘의 애칭은 단추' if k==3 else '화면은 게임 속 삼색고양이')
    if n==7 and k==2:label(im,98,158,'후쿠라시의 저녁 이야기')
    return im
