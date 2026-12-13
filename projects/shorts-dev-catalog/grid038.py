"""Small explanations outside the part of the model being measured."""
from grid032 import points, sample, caption, Image, ImageDraw, white, gold, mint, pink, navy
import math

def outline(draw,xy,color,width=8):
    draw.line(xy,fill=navy,width=width+7)
    draw.line(xy,fill=color,width=width)

def focus(d,x,y,r,ink=gold):
    for width,color in ((12,navy),(7,ink)):
        d.ellipse((x-r,y-r,x+r,y+r),outline=color,width=width)

def parallax(d,row):
    x=round(float(row['nearX'])*902/1080)
    far=round(float(row['farX'])*902/1080)
    for pos,y,color in [(x,463,gold),(far,366,mint),(451,173,white)]:
        focus(d,pos,y,26,color)
    for y in range(215,695,26):
        if 322<y<400 or 415<y<505:continue
        outline(d,[(451,y),(451,y+13)],white,3)
    for pos,y,ink,name in [(x,776,gold,'깃발'),(far,683,mint,'산')]:
        caption(d,172,y,name,ink)
        outline(d,[(pos,y),(451,y)],ink,9)
        for col in [pos,451]:outline(d,[(col,y-14),(col,y+14)],ink,7)
        caption(d,680,y,f"{round(540-float(row['nearX' if name=='깃발' else 'farX']))}픽셀",ink)
    caption(d,451,78,'하늘은 제자리',white,35)

def meter(d,i,r):
    done=int(r['done'])
    strength=[0,.1,.5,.8,.5,.1] if i==45 else [0,.1,.2,.1,0,0]
    if i==42:strength=[0]*6
    fill=pink if i==45 else mint
    d.rectangle((0,661,902,902),navy)
    if i<40:
        caption(d,451,773,'카메라에서 산 쪽으로',gold,46)
        return
    if i==42:
        caption(d,451,714,'빈 길',white,39)
    else:
        caption(d,358,714,'아래쪽 길' if i==45 else '위쪽 길',fill,39)
        caption(d,573,714,f'{done} / 6칸',white,36)
    for j,x in enumerate(range(54,534,80)):
        k=strength[j]
        d.rounded_rectangle((x,759,x+68,841),8,fill='#203956',outline=fill if j<done else '#486181',width=4)
        if k>0:d.rectangle((x+9,829-round(64*k/.8),x+59,829),white)
    caption(d,702,795,f"{round(100*float(r['transmission']))}%",gold,70,218)
    if i<=43:caption(d,296,870,'칸마다 구름의 진하기',white,28,pill=False)
    caption(d,706,867,'남은 빛',white,30,pill=False)
    if i in (44,45):
        # Same peak with a veil whose transparency is the measured fraction.
        x,y=(816,339) if i==44 else (816,565)
        color=tuple(round(244+(v-244)*float(r['transmission'])) for v in (20,55,115))
        d.ellipse((x-74,y-74,x+74,y+74),'#f4f4f4',outline=navy,width=6)
        d.polygon([(x-54,y+31),(x-6,y-51),(x+14,y-12),(x+24,y-24),(x+55,y+31)],color)
        d.polygon([(x-21,y-25),(x-6,y-51),(x+7,y-25)],white)

def scattering(d,i,t):
    # Conceptual paths only, not measured ray counts.
    caption(d,451,110,'공기 속에서 흩어지는 빛',gold,42)
    for j,(y,ink,name) in enumerate(((331,'#83efff','푸른빛'),(573,'#ff9794','붉은빛'))):
        caption(d,130,y,name,ink)
        end=round(228+545*t)
        outline(d,[(227,y),(end,y)],ink,9)
        for a,direction in ([(333,-1),(425,1),(575,-1),(684,1)] if j==0 else [(464,1)]):
            if a>=end:continue
            w=min(end-a,66)
            outline(d,[(a,y),(a+w,y+direction*round(1.21*w))],ink,8)
            d.ellipse((a-13,y-13,a+13,y+13),white,navy,4)
    if i==54:caption(d,451,764,'밝은 하늘에 묻힌 별빛',white,40)

def grid(c,t,engine):
    shot,local,index=c['views'][t]
    assert t==local and c['shot']==shot
    row=points(engine['folder'],engine['trace'])[index]
    i=c['id']
    assert int(row['id'])==i and int(row['view'])==int(shot[1:])
    name=f'{index:05}.png'
    im=sample(engine['folder'],name,engine['hashes'][name]).resize((902,902),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    tick=int(row['tick'])
    p=tick/100
    u=p*p*(3-2*p)
    if 9<=i<=12:parallax(d,row)
    if i==8:caption(d,451,785,'스카이박스',gold,47)
    if i in (15,16):caption(d,451,829,'탑과 그림 사이의 간격',white,37)
    if i==19 and tick>=75:
        focus(d,448,315,78)
    if 24<=i<=28:
        x=round(451+3.35*(.30+.66*(u if i==26 else float(i>26))-1)*90.2)
        if i in (24,25,26):
            d.polygon([(x-21,543),(x+21,543),(x,568)],'#4fbaff',navy,5)
            other=int(row['nearest'])==1
            focus(d,469 if other else 203,596 if other else 617,24)
        if i in (25,26):
            caption(d,451,819,'옆 칸의 점이 더 가까워요' if other else '같은 칸의 점이 더 가까워요',gold,38)
        if i in (27,28):caption(d,451,819,'가까우면 밝게',gold,39)
    if i in (29,30,31,32):
        title={29:'워리 노이즈',30:'둥근 무늬에서 부드러운 무늬로',31:'개발진의 발표를 단순화한 모형',32:'펄린 노이즈'}
        caption(d,451,841,title[i],gold,38)
    if 38<=i<=45:meter(d,i,row)
    if i in (47,48,49,50):
        caption(d,451,806,'해를 향한 길이 길어요' if i==48 else '해를 향한 길이 짧아요' if i==50 else '원 안의 밝기를 보세요',white,39)
        focus(d,594,448,42)
    if i==52:caption(d,451,745,'별빛은 어디에 있을까요?',white,40)
    if i in (53,54):scattering(d,i,min(1,t/(c['count']*.7)) if i==53 else 1)
    if i in (55,56):
        caption(d,451,786,'별빛은 그대로',gold,44)
        d.rounded_rectangle((230,844,672,859),7,'#2a3e55')
        amt=round(float(row['day'])*442)
        if amt>0:d.rounded_rectangle((230,844,230+amt,859),7,'#a4e9ff')
    return im
