"""Pair the two Unity views with labels computed from the actual sampled pose."""
from functools import lru_cache
import math
from PIL import Image, ImageFont, ImageDraw
from score100 import pose

ink = '#101d32'
text = '#f5f8ff'
mint = '#7de9cf'
gold = '#ffe280'
blue = '#82c9ff'


def measure(x,unit,places=1):
    s = f'{x:.{places}f}'
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return ('0' if s=='-0' else s)+unit


def labels(row):
    i, v = row['id'],row['view']
    degrees = lambda a:measure(math.degrees(a),'°')
    cm = lambda a:measure(a*100,' cm')
    if v<=11:
        top = {
          1:'바퀴가 보여요' if i==2 else '같은 턱에서 바퀴만 숨겼어요',
          2:'바퀴가 없어도 남은 네 점',3:'앞바퀴 중심에서 아래로',4:'네 곳의 거리를 따로 재요',
          5:'모서리마다 스프링 하나',6:'오른쪽만 턱을 밟아요',7:'바닥이 가까워진 순간',
          8:'더 눌린 쪽이 더 세게 밀어요',9:'두 앞바퀴가 함께 올라가면',
          10:'스프링만 연결한 차',11:'댐퍼를 더한 차'}[v]
        if v<=5:
            bottom = ['앞쪽 두 점  ·  위아래 움직임 4배','노란 쪽이 오른쪽이에요','노란 선 끝이 바닥에 닿아요',
                      '앞쪽 두 선을 가까이 보면','앞쪽 두 스프링'][v-1]
        elif v==6:
            bottom = '오른쪽 바닥 높이  '+cm(row['road'][1])
        elif v==7:
            bottom = '왼쪽 '+cm(row['spring'][0])+'  ·  오른쪽 '+cm(row['spring'][1])+' 눌림'
        elif v==8:
            bottom = '밀어 올리는 힘   '+'  /  '.join(measure(row['force'][j],' N',0) for j in (0,1))
        elif v==9:
            bottom = '옆으로 기운 각도  '+degrees(abs(row['bank']))
        elif v==10:
            bottom = '기울기  '+degrees(row['bank'])+'   ·   흔들림을 멈출 장치가 없어요'
        else:
            bottom = '빨간 화살표  ·  흔들리는 반대 방향'
        return top,bottom
    if v<=14:
        return '둥근 바퀴가 올라간 높이  '+cm(row['circle']), '중심선으로 잰 높이  '+cm(row['ray'])
    if v==15:
        return '도는 바퀴','멈춘 바퀴  ·  높이는 같아요'
    if v==16:
        return '노란 표시가 돌아오면 한 바퀴', '지금까지  '+measure(row['spin']/math.tau,'바퀴',2)
    if v<=19:
        top = '둘레 2 m  ×  '+measure(row['spin']/math.tau,'바퀴')
        bottom = '미끄러지지 않으면  '+measure(row['rolling'],' m')
        if v==19:
            bottom = '예상 '+measure(row['rolling'],' m')+'  ·  실제 '+measure(row['travel'],' m')
            if i==34:
                bottom += '  ·  차이 '+measure(row['rolling']-row['travel'],' m')
        return top,bottom
    if v<=24:
        angle = degrees(row['angle'])
        if v==20:return '파란색  ·  바퀴가 향한 쪽','오른쪽 앞바퀴를 확대하면'
        if v==21:return '노란색  ·  실제로 가는 쪽','두 방향의 차이  '+angle
        if v==22:return '오른쪽으로 미끄러지는 차', ('초록색  ·  왼쪽으로 미는 힘' if i==39 else '바퀴가 향한 쪽보다 오른쪽으로')
        return '두 방향의 차이  '+angle, '이 모형에서 옆으로 미는 힘  '+measure(row['lateral']*100,'%',0)
    if v<=27:
        return '기본 차의 기울기  '+degrees(row['bank']), '복원력을 바꾼 차  '+degrees(row['assistBank'])
    if v<=29:
        return '기본 속도  '+measure(row['speed'],' m/s'), '추진력을 더하면  '+measure(row['assistSpeed'],' m/s')
    if v in (30,39):
        return '한 덩어리로 기우는 차체','지붕 모양은 그대로예요'
    if v==31:return '차체 안에 점을 놓아요','점 하나에도 무게가 있어요'
    if v==32:return '점들을 이은 차체','두 점을 연결하면' if i==54 else '한쪽이 밀릴 때 옆 점에도 힘이 전달돼요'
    if v<=34:return '바퀴를 둘러싼 24개 점', '바닥에 닿은 점  '+str(row['contacts'])+'개'
    if v<=38:
        return ('누르는 힘  '+measure(row['load']/1000,' kN',2)+'  ·  길이  '+cm(row['beam']),
                '힘을 빼면  '+cm(row['rest'])+'   ·   빨간 선은 2 kN')
    if v==40:return '앞부분의 연결부가 줄어들면', '처음보다 짧아진 길이  '+cm(1-row['beam'])
    raise ValueError(v)


@lru_cache(None)
def font(n):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)


def put(draw,center,s,color,size,width):
    face=font(size)
    l,t,r,b=draw.textbbox((0,0),s,font=face)
    x,y=center
    if r-l>width or b-t>51:
        raise ValueError((s,r-l,b-t))
    draw.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,font=face,fill=color)


def panel(rgb,i,tick):
    if rgb.size!=(1080,1080):
        raise ValueError(rgb.size)
    row=pose(i,tick)
    top,bottom=labels(row)
    canvas=Image.new('RGB',(984,984),ink)
    draw=ImageDraw.Draw(canvas)
    for k in (0,1):
        camera=rgb.crop((0,540*k,1080,540*(k+1)))
        canvas.paste(camera.resize((864,432),Image.Resampling.LANCZOS),(60,60+k*492))
    put(draw,(167,29),'직접 만든 모형',mint,32,225)
    put(draw,(620,29),top,gold,35,676)
    put(draw,(492,522),bottom,text,35,864)
    if row['view'] in (23,24):
        for x,angle in [(132,0),(540,8),(948,16)]:
            put(draw,(60+.8*x,938),str(angle)+'°',text,33,105)
    return canvas
