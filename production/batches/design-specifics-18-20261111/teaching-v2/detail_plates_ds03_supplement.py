"""Explicit DS03 states for discrete velocity, asymmetric gravity and button hold."""
import math
from detail_plates_01_06 import board, txt, arrow, circle, actor, BG, PANEL, LINE, WHITE, GOLD, TEAL, CORAL, MUTED
from config import paths, save, load, sha


def discrete(stage):
    im,d=board('속도 5 → 0: 올라가는 거리가 줄어든다','같은 시간 간격의 설명 모형')
    heights=[0,5,9,12,14,15];velocities=[5,4,3,2,1,0]
    xs=[180+i*304 for i in range(6)]
    for i,(x,h,v) in enumerate(zip(xs,heights,velocities)):
        active=stage>0 or i==0
        color=TEAL if active else LINE
        yy=710-h*23
        d.line((x,710,x,yy),fill=LINE,width=3)
        circle(d,x,yy,20,color)
        txt(d,str(i)+'단계',x,775,34,MUTED,'mm')
        txt(d,'위쪽 속도 '+str(v),x,250,32,GOLD if (stage==2 and i==5) else color,'mm')
        if i<5:
            nxt=710-heights[i+1]*23
            d.line((x,yy,x+304,yy,x+304,nxt),fill=color,width=4)
            if active: arrow(d,(x+30,yy),(x+30,yy-18*v),color,5)
        else:
            d.line((x-23,yy,x+23,yy),fill=GOLD,width=7)
            if stage==2:
                arrow(d,(x+65,yy-20),(x+65,yy+95),CORAL,6)
                txt(d,'아래로 바꾸는 규칙은 계속',x-125,yy+150,31,CORAL,'rt')
    d.line((100,740,1820,740),fill=LINE,width=3)
    txt(d,['출발 속도는 위로 5 · 같은 시간마다 속도에 -1',
           '이동 거리도 5, 4, 3, 2, 1로 줄어듭니다',
           '정상에서 속도 0 · 다음 계산에는 아래쪽으로 움직입니다'][stage],960,864,40,WHITE,'mm')
    return im


def asymmetry(stage):
    im,d=board('상승과 하강의 시간을 따로 설계하기','원리 비교 · 게임 내부 수치 아님')
    for j,(label,down,color) in enumerate([('같은 중력: 대칭',1,TEAL),('하강 중력 증가: 빨리 착지',.55,CORAL)]):
        base=455+j*330;left=230;scale=720
        txt(d,label,90,225+j*330,39,color)
        d.line((left,base,1760,base),fill=LINE,width=4)
        pts=[]
        for i in range(101):
            t=(1+down)*i/100
            height=1-(1-t)**2 if t<=1 else 1-((t-1)/down)**2
            pts.append((left+t*scale,base-180*height))
        d.line(pts,fill=color,width=8)
        for t in [0,.5,1,1+down]:
            height=1-(1-t)**2 if t<=1 else 1-((t-1)/down)**2
            circle(d,left+t*scale,base-180*height,12,color)
        txt(d,'상승',left+310,base+47,33,WHITE,'mm')
        txt(d,'하강',left+scale+down*scale/2,base+47,33,WHITE,'mm')
        txt(d,'시간 →',1810,base+47,30,MUTED,'rm')
        d.line((left+scale,base-195,left+scale,base+15),fill=GOLD,width=3)
    txt(d,'같은 최고 높이 · 내려오는 구간의 시간만 비교',960,882,37,WHITE,'mm')
    return im


def button_hold(stage):
    im,d=board('버튼 유지 시간으로 점프 높이를 조절하기','입력은 설명 모형 · 녹화의 입력을 추정하지 않음')
    for j,(label,hold,apex,color) in enumerate([('짧게 누르기',150,150,TEAL),('길게 유지하기',480,310,CORAL)]):
        x=80+j*960
        txt(d,label,x+405,270,45,color,'mm')
        txt(d,'버튼',x+5,350,32,MUTED)
        d.line((x+120,375,x+730,375),fill=LINE,width=16)
        d.line((x+120,375,x+120+hold,375),fill=color,width=16)
        txt(d,'유지',x+120+hold/2,420,30,color,'mm')
        floor=825;left=x+140;right=x+730
        d.line((x+70,floor,x+800,floor),fill=LINE,width=5)
        pts=[(left+(right-left)*i/90,floor-apex*4*(i/90)*(1-i/90)) for i in range(91)]
        d.line(pts,fill=color,width=7)
        circle(d,(left+right)/2,floor-apex,19,color)
        arrow(d,(x+800,floor),(x+800,floor-apex),color,6)
    txt(d,'낮은 장애물과 높은 발판에 맞춰 높이를 선택',960,883,36,WHITE,'mm')
    return im


def main():
    _,work,_=paths('DS03');out=work/'details';out.mkdir(exist_ok=True)
    path=out/'manifest.json';data=load(path)
    for sid,fn,count in [('03',discrete,3),('08',asymmetry,1),('09',button_hold,1)]:
        assets=[]
        for k in range(count):
            p=out/f'{sid}-{k}.png';fn(k).save(p)
            assets.append({'path':str(p),'sha256':sha(p),'sentenceIndex':k if sid=='03' else (2 if sid=='08' else 2),
                           'purpose':'New explicit state for the corresponding locked narration; no retail telemetry.', 'visualReviewed':False})
        data['scenes'][sid]={'assets':assets,'limitations':['Original explanatory model; static state does not replace required continuous native motion.']}
    save(path,data)


if __name__=='__main__':main()
