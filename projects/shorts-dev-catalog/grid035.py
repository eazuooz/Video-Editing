"""Read both cameras from the same Unity frame. Never move the rider independently."""
from grid032 import caption,points,sample,Image,ImageDraw,white,gold,mint,navy

def grid(c,t,engine):
    shot,v,index=c['views'][t]
    i=c['id']
    assert v==t and c['shot']==shot
    row=points(engine['folder'],engine['trace'])[index]
    assert int(row['view'])==int(shot[1:]) and float(row['width'])==12
    f=f'{index:05}.png'
    panel=sample(engine['folder'],f,engine['hashes'][f]).resize((902,902),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(panel)
    d.rectangle((0,447,901,454),navy)
    tick=int(row['tick'])
    speed=int(row['speed'])
    for lower,field in enumerate(('upper','lower')):
        y=451*lower
        cam=float(row[field]);bike=float(row['bike'])
        x=round((bike-cam+6)*902/12)
        assert 60<x<843
        color=mint if lower else white
        def note(s,ink=color):
            caption(d,451,y+55,s,ink,39,827)
        def span(a,b,value,ink=gold):
            h=y+355
            sign=1 if b>a else -1
            for width,col in [(16,navy),(8,ink)]:
                d.line((a,h,b,h),col,width)
                d.line((a,h-12,a,h+12),col,width)
                d.line([(b-sign*16,h-12),(b,h),(b-sign*16,h+12)],col,width,joint='curve')
            if value:caption(d,round((a+b)/2),y+406,value,ink,34)
        if i==3:
            note('같은 자전거' if not lower else '같은 출발점')
        elif i==4:
            note('가로 12m')
            span(24,877,'12m',color)
        elif 5<=i<=7 or i==11:
            back=i==11
            m=(6+cam-bike)
            if back:m=12-m
            note(('시야 중심 이동' if lower and i>=6 else '자전거가 중앙') if not back else '뒤쪽에 남는 거리')
            span(x,16 if back else 884,(f'{round(m)}m' if abs(m-round(m))<.005 else f'{m:.1f}m'),gold if lower else white)
        elif i in (8,9,10,12):
            first=(91,121) if speed==6 else (61,81)
            seen=tick>=first[1-lower]
            if i==10:
                note('발견 시각 차이' if not lower else '3m ÷ 초속 6m = 0.5초',gold)
            elif seen:
                note('주황 표지  ·  '+('먼저 보임' if lower else '여기도 보임'),gold)
            else:
                note(f'초속 {speed}m   ·   '+('앞길 9m' if lower else '앞길 6m'))
            if seen:
                cx=round((18.42-cam+6)*902/12)
                xx=max(60,min(870,cx))
                for w,col in [(18,navy),(9,gold)]:
                    d.line((xx,y+102,xx,y+144),col,w)
                    d.line([(xx-17,y+126),(xx,y+144),(xx+17,y+126)],col,w,joint='curve')
            if i in (9,10,12) and tick>=first[1]:
                if lower:caption(d,451,y+407,'0.5초 먼저' if speed==6 else '약 0.33초 먼저',mint,37)
                else:caption(d,451,y+407,'기준  ·  중앙',white,35)
        elif i==13 or i==14:
            note('중앙 고정' if not lower else ('여백을 늘리면' if i==13 else '진행 방향을 먼저 비추기'))
            span(x,880,f'{6+cam-bike:.1f}m',color)
        elif i<=20:
            note('바로 바꾸기' if not lower else '1m 기다리기')
            right=cam>bike
            span(x,865 if right else 36,'시야',color)
            if lower and (31<=tick<=35 or 66<=tick<=75):
                label=f'{(tick-30 if tick<=35 else tick-65)/10:.1f}m 후진'
                caption(d,710 if tick!=75 else 192,y+149,label,gold,32)
        elif i<=24:
            note('계속 따라가기' if not lower else ('문턱에서 정지' if tick<=100 else '문턱에서 풀기'))
            if lower and tick>=40 and tick<=100:caption(d,445,y+402,'오른쪽 끝을 보세요',gold,35)
        else:
            note('앞길을 계속 비추면' if not lower else '표지 둘을 함께 보기' if i<=27 else '울타리에서 화면 정지')
            if lower and tick>=30:
                for place in (15,21):
                    cx=round((place-cam+6)*902/12)
                    d.line((cx-37,y+319,cx+37,y+319),navy,16)
                    d.line((cx-37,y+319,cx+37,y+319),gold,8)
                if i>=28:caption(d,450,y+408,'화면 끝은 그대로',gold,34)
    return panel
