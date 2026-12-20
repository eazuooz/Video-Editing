"""Post-exposure marks and phone preview. No overlay contributes to the sensor."""
from functools import lru_cache
from math import cos,sin,radians
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import score117 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, GOLD, MINT, CORAL = '#091929','#f3fbff','#ffe068','#75f3da','#ff927d'


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    v,i = row['view'],row['id']
    def tr(ko,en):
        return ko if lang=='ko' else en
    if row['road']:
        if v==7:
            top = tr('카메라 고정  ·  모형차 초속 12 m','Fixed camera  ·  Car at 12 m/s')
            lower = tr('별은 오른쪽 16 px      기둥은 0 px','Star 16 px right      Post 0 px')
        if v==8:
            top = tr('차와 카메라  ·  모두 초속 12 m','Car and camera  ·  12 m/s')
            lower = tr('별은 0 px      기둥은 왼쪽 16 px','Star 0 px      Post 16 px left')
        if v==9:
            top = tr('잘못된 예  ·  화면 전체에 같은 흐림','Wrong example  ·  Uniform blur')
            lower = tr('별과 기둥에 똑같이 16 px','Same 16 px blur on both')
        if v==10:
            top = tr('각 부분이 움직인 만큼만','Use each part’s own motion')
            lower = tr('5배 확대  ·  별 0 px      기둥 ← 16 px','5× detail  ·  Star 0 px      Post ← 16 px')
        if v==16:
            angle = 0 if i==66 else 90 if i==67 else 180
            top = tr(f'추적 촬영  ·  셔터 {angle}°',f'Tracking  ·  {angle}° shutter')
            lower = tr('별의 끝과 기둥의 가장자리','Star tips and post edges')
        return top,lower
    top,bottom = {
        1:(('같은 풍차  ·  같은 순간','Same rotor  ·  Same instant'),
           ('순간 표본        짧은 노출','Instant        Short exposure')),
        2:(('초당 한 바퀴  ·  24칸','One turn per second  ·  24 marks'),
           ('한 장씩 보기  ·  날개 끝 8배 확대','Stepped photos  ·  Tip at 8×')),
        3:(('두 장의 중심 간격  ·  15°','15° between photo centers'),
           ('한 장에 남은 길  ·  7.5°','7.5° during one exposure')),
        4:(('한 장 안에서 일어난 일','Inside one exposure'),
           ('순간 표본        33개 시점의 평균','Instant        33 samples averaged')),
        5:(('초당 30장  ·  순간 표본','30 fps  ·  Instant samples'),
           ('다음 장까지 12°','12° to the next frame')),
        6:(('초당 30장  ·  회전 속도는 동일','30 fps  ·  Same spin speed'),
           ('선명한 점        모션 블러','Sharp point        Motion blur')),
        11:(('초당 30장        초당 60장','30 fps        60 fps'),
            ('다음 점까지 12°        다음 점까지 6°','12° step        6° step')),
        12:(('초당 60장  ·  회전 속도만 변경','60 fps  ·  Change the rotation speed'),
            ('초당 한 바퀴        초당 두 바퀴','1 turn per second        2 turns per second')),
        13:(('시간 원판  ·  한 바퀴가 한 장','Time dial  ·  One turn per frame'),
            ('빛을 받는 시간  ·  한 장의 절반','Open for half the frame')),
        14:(('셔터 180°  ·  같은 회전 속도','180° shutter  ·  Same rotation speed'),
            ('초당 30장        초당 60장','30 fps        60 fps')),
        15:(('같은 노출 시간  ·  1/120초','Equal exposures  ·  1/120 s'),
            ('30장  ·  셔터 90°        60장  ·  셔터 180°','30 fps  ·  90°        60 fps  ·  180°')),
    }[v]
    return tr(*top),tr(*bottom)


def text(d,x,y,s,color=WHITE,size=36,room=845,chip=True):
    face = font(size)
    box = d.textbbox((x,y),s,font=face,anchor='mm')
    if box[2]-box[0]>room or min(box[0],box[1])<6 or max(box[2],box[3])>978:
        raise ValueError(('Clipped phone text',s,box))
    if chip:
        d.rounded_rectangle((box[0]-9,box[1]-6,box[2]+9,box[3]+6),8,fill=INK)
    d.text((x,y),s,font=face,anchor='mm',fill=color)


def dial(d,x,y,angle,phase):
    box = (x-68,y-68,x+68,y+68)
    d.ellipse(box,fill=INK,outline=WHITE,width=4)
    if angle:
        d.pieslice(box,90-angle/2,90+angle/2,fill='#117762',outline=MINT,width=4)
    a = radians(360*phase-90)
    d.line((x,y,x+60*cos(a),y+60*sin(a)),fill=GOLD,width=6)
    d.ellipse((x-6,y-6,x+6,y+6),fill=WHITE)
    text(d,x+126,y,f'{angle}°',MINT,32,100)


def arrow(d,x,y,delta):
    if not delta:
        d.ellipse((x-9,y-9,x+9,y+9),outline=MINT,width=5)
        return
    end = x+delta
    off = 14 if delta<0 else -14
    d.line((x,y,end,y),fill=INK,width=11)
    d.line((x,y,end,y),fill=MINT,width=5)
    d.polygon([(end,y),(end+off,y+11),(end+off,y-11)],fill=MINT)


def panel(rgb,row,logs,lang='ko'):
    if rgb.size!=(1080,1080) or len(logs)!=len(row['lanes']):
        raise ValueError('Wrong exposure panels')
    v,i = row['view'],row['id']
    out = Image.new('RGB',(984,984),INK)
    d = ImageDraw.Draw(out)
    for k,head in enumerate(titles(row,lang)):
        y = 60+k*492
        out.paste(rgb.crop((0,k*540,1080,k*540+540)).resize((864,432),Image.Resampling.LANCZOS),(60,y))
        parts = head.split('        ')
        for j,label in enumerate(parts):
            text(d,492 if len(parts)==1 else 276+432*j,y-32,label,WHITE,36,845 if len(parts)==1 else 410,False)
    if v!=16:
        d.line((492,552,492,983),fill=INK,width=6)
    def tr(ko,en):
        return ko if lang=='ko' else en
    for j,(clock,p) in enumerate(zip(row['lanes'],logs,strict=True)):
        if (p['lane'],p['id'],p['tick'])!=(j,row['id'],row['tick']):
            raise ValueError('Incorrect exposure sample')
        if row['road']:
            if v==16:
                x = 204+j*288
                angle=clock['shutter']
                text(d,x,765,f"{angle}°   {abs(p['postTravel']):g} px",MINT,32,248)
                if j:
                    d.line((60+j*288,552,60+j*288,983),fill=INK,width=6)
            else:
                if v==10 and i>=42:
                    arrow(d,276,613,p['carTravel']*4)
                    arrow(d,740,613,p['postTravel']*4)
                text(d,276,934,tr('별','Star'),GOLD,33,185)
                text(d,708,934,tr('기둥','Post'),WHITE,33,185)
            continue
        x = 276+j*432
        if v in (2,3,5):
            text(d,x,448,tr(f"{clock['frame']+1}번째 사진",f"Photo {clock['frame']+1}"),WHITE,32,310)
        if v in (5,11,12) or (v==3 and j==0):
            px,py = p['nextXY']
            a,b = x+.8*(px-270),60+.8*py
            d.ellipse((a-7,b-7,a+7,b+7),outline=MINT,width=3)
            # Adjacent photo centres at radius 160; move the annotation
            # outward so the actual exposed marker remains unobstructed.
            start = p['center']-90
            d.arc((x-144,132,x+144,420),start,start+p['step'],fill=MINT,width=5)
            if v==3:
                text(d,x,96,'15°',MINT,36,130)
            else:
                text(d,x,901,f"{p['step']:g}°",MINT,39,120)
        if v in (13,14,15):
            phase = row['phase'] if v==13 else .50
            dial(d,x-56,651,clock['shutter'],phase)
            text(d,x,901,tr(f"날개 {p['sweep']:g}°",f"Blade {p['sweep']:g}°"),GOLD,35,246)
        if v in (1,2,3,6) or (v==4 and j==0):
            value = p['sweep']
            text(d,x,901,f'{value:g}°',GOLD if value else WHITE,38,180)
        if v==4 and j==1:
            f = row['phase']
            # True interval edges bracket the 33 samples. They are not
            # additional inputs to the exposure average.
            a = radians((f-.5)*p['sweep'])
            z = x+1280*.8*sin(a)
            d.polygon([(z,732),(z-14,708),(z+14,708)],fill=GOLD)
            title = tr('시작','Open') if f==0 else tr('끝','Close') if f==1 else tr('중간','Middle')
            text(d,x,901,title,GOLD,35,245)
        if v in (3,4,6,14,15) and p['sweep']:
            for u in p['zoomEdges'][::2]:
                z = x+.8*(u-270)
                d.line((z,810,z,833),fill=GOLD,width=5)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if not frames or cols<1 or any(f.size!=(984,984) for f in frames):
        raise ValueError('Expected 984 px inserts')
    result = Image.new('RGB',(375*cols,375*((len(frames)+cols-1)//cols)),INK)
    for i,f in enumerate(frames):
        result.paste(f.resize((375,375),Image.Resampling.LANCZOS),(i%cols*375,i//cols*375))
    return result
