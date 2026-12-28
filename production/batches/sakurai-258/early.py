"""Frame-accurate replacement pictures for 9356. Cue clock and source audio stay intact."""
from functools import lru_cache
from math import atan2, cos, sin
from PIL import Image, ImageDraw, ImageFont

BG, WHITE, M, G, Y, R, GRID = '#09120f', '#f3f6ed', '#abc0b7', '#76dfcc', '#f8d682', '#ff907e', '#2c413a'

def clamp(u):
    return min(1., max(0., u))

@lru_cache(32)
def font(size):
    f = ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf', size)
    f.set_variation_by_axes([680 if size >= 40 else 540])
    return f

@lru_cache(384)
def ink(s, size, color):
    ft = font(size)
    a,b,c,d = ft.getbbox(s)
    image = Image.new('RGBA', (c-a+4,d-b+4))
    ImageDraw.Draw(image).text((2-a,2-b), s, font=ft, fill=color)
    return image

class Frame:
    def __init__(self, title, tag='원리 도식'):
        self.im = Image.new('RGB', (1920,1080), BG)
        self.d = ImageDraw.Draw(self.im)
        self.text(86,80,title,55,Y,'l')
        self.text(1834,83,tag,32,M,'r')
        self.line(86,145,1834,145,GRID,3)

    def text(self,x,y,s,size=39,color=WHITE,align='c'):
        glyph = ink(str(s),size,color)
        left = round(x - glyph.width * {'l':0,'c':.5,'r':1}[align])
        top = round(y - glyph.height*.5)
        assert 0 <= left and left + glyph.width <= 1920 and 0 <= top and top + glyph.height <= 890, (s,left,top)
        self.im.paste(glyph, (left,top), glyph)

    def line(self,x,y,a,b,c=GRID,w=5):
        self.d.line((x,y,a,b),fill=c,width=w)

    def dot(self,x,y,c=G,r=14,ring=False):
        self.d.ellipse((x-r,y-r,x+r,y+r),outline=c,fill=None if ring else c,width=6)

    def arrow(self,x,y,a,b,c=Y,w=8):
        angle=atan2(b-y,a-x)
        self.line(x,y,a,b,c,w)
        self.d.polygon([(a,b)]+[(a-25*cos(angle+k),b-25*sin(angle+k)) for k in (-.5,.5)],fill=c)

    def pic(self,x,y,w,h,src,crop=(180,80,1740,890)):
        self.im.paste(src.crop(crop).resize((w,h), Image.Resampling.LANCZOS), (x,y))

    def note(self,s):
        self.text(960,823,s,40)

class CaptureFrame(Frame):
    """Only for immutable frames from grab(). Keep up to two crops for the life of that frame."""
    def pic(self,x,y,w,h,src,crop=(180,80,1740,890)):
        key=(w,h,tuple(crop))
        cache=getattr(src,'_yam_crops',None)
        if cache is None:
            src._yam_crops=cache={}
        if key not in cache:
            if len(cache)==2:
                cache.pop(next(iter(cache)))
            cache[key]=src.crop(crop).resize((w,h),Image.Resampling.LANCZOS)
        self.im.paste(cache[key],(x,y))

def replay(raw,rate,game):
    result = raw.copy()
    ImageDraw.Draw(result).rectangle((1390 if game=='Unity' else 1035,0,1919,97 if game=='Unity' else 78),fill=BG)
    tag = ink(f'{game}  ·  {rate}',33,WHITE)
    result.paste(tag,(1840-tag.width,22),tag)
    return result

def exchange(f,grab):
    # Same uninterrupted attack, then the counter. Both circles track the crop, not the HUD.
    after = f >= round(284.62*60)
    a = Frame('큰 동작을 하는 동안 상대의 위치는?', '대난투  ·  같은 공방')
    entries = [
        (266.5,'쿠파가 달려드는 순간',(627,557,37),(503,538,61)),
        (268,'마리오가 떠오른 뒤',(1433,333,32),(1472,546,56))]
    if after:
        entries = [(268,'공중에 뜬 마리오',(503,333,32),(542,546,56)),
                   (270.5,'반격으로 떠오른 쿠파',(1435,563,41),(1347,439,65))]
    for i,(stamp,label,mario,bowser) in enumerate(entries):
        x=90+930*i
        a.text(x+405,219,label,44,(G,Y)[i])
        a.pic(x,278,810,420,grab(stamp))
        for (cx,cy,r),color in [(mario,G),(bowser,Y)]:
            a.dot(cx,cy,color,r,True)
    a.note('민트는 마리오, 노랑은 쿠파입니다. 둘 사이의 간격을 따라가 보세요.' if not after
           else '상대가 내려올 때, 어느 쪽이 먼저 다음 공격을 이어 갈까요?')
    return a.im

def jump(f,grab):
    t=f/60
    # Use a continuous parabola sampled at equal intervals. The wall clock stretches near the apex.
    if t < 50.32:
        u = 5*clamp((t-40.60)/8.9)
    elif t < 58.02:
        u = 0
    elif t < 73.48:
        u = 5*clamp((t-58.02)/8.14)
    else:
        u = 5+5*clamp((t-73.48)/9.73)
    a = Frame('높이는 올라가는데, 속도는 왜 줄어들까?' if t<73.48 else '최고점을 지나면 속도의 방향이 바뀝니다', '점프  ·  같은 시간 간격')
    pos = lambda v: (161+101*v,610-10.8*(10*v-v*v))
    a.line(115,610,1218,610,M,5)
    for k in range(11):
        x,y=pos(k)
        a.line(x,622,x,632,M,3)
        a.dot(x,y,GRID,10)
    for k in range(1,round(u*20)+1):
        a.line(*pos((k-1)/20),*pos(k/20),G,5)
    for k in range(int(u)+1):
        a.dot(*pos(k),G,10)
    x,y=pos(u)
    v=round(5-u,1)
    if abs(v)>1.15:
        a.arrow(x,y,x,y-32*v,Y)
    elif abs(v)>.2:
        a.line(x,y,x,y-32*v,Y,6)
    a.dot(x,y,G,16)
    a.dot(x,y,G,29,True)
    a.arrow(1210,290,1210,434,R,7)
    a.text(1335,266,'민트색 점은 현재 위치',34,G,'l')
    a.text(1335,365,'세로 속도',38,Y,'l')
    a.text(1740,365,f'{v:+g}' if v else '0',65,Y)
    a.text(1335,466,'가속도',38,R,'l')
    a.text(1740,466,'−1',65,R)
    a.text(1335,615,'한 칸의 시간이 지날 때마다',35,M,'l')
    a.text(1335,674,'세로 속도가 1씩 줄어듭니다.',35,WHITE,'l')
    a.note('점은 위치, 노란 화살표는 세로 속도입니다.' if t<50.32 else
           '출발할 때의 속도는 +5, 위쪽을 양의 방향으로 잡습니다.' if t<58.02 else
           '같은 시간 동안 올라간 높이가 점점 줄어듭니다.' if t<66.16 else
           '최고점에서 속도는 0이지만, 가속도는 계속 아래로 작용합니다.' if t<73.48 else
           '아래쪽으로 속도가 붙으면서 같은 시간 동안 더 멀리 떨어집니다.')
    return a.im

def horizontal(f,grab):
    a=Frame('점프 높이는 같아도 착지점은 달라집니다','공중 이동  ·  가로 속도 비교')
    u=clamp((f/60-133.0)/6.8)
    for i,(distance,label,c) in enumerate([(335,'천천히 전진',G),(648,'빠르게 전진',Y)]):
        x=176+901*i
        a.text(x+305,231,label,43,c)
        a.line(x-36,707,x+720,707,M)
        pos=lambda t:(x+t*distance,692-1320*t*(1-t))
        a.line(x-36,pos(u)[1],x+720,pos(u)[1],GRID,3)
        points = [pos(k/100) for k in range(101)]
        a.d.line(points,fill=GRID,width=6)
        if u>.01:a.d.line(points[:int(100*u)+1],fill=c,width=7)
        for k in range(int(u*10)+1):a.dot(*pos(k/10),c,9)
        a.dot(*pos(u),c,18)
    a.note('점은 같은 시간 간격으로 찍었습니다. 두 점은 동시에 땅에 닿습니다.')
    return a.im

def backward(f,grab):
    a=Frame('뒤로 뛰면서 앞을 향해 쏘려면?', '이동 방향과 공격 방향')
    u=clamp((f/60-318.55)/5.6)
    x,y=1230-u*820,686-1100*u*(1-u)
    a.line(142,712,1770,712,M)
    a.d.line([(1230-k*8.2,686-11*k*(1-k/100)) for k in range(101)],fill=GRID,width=7)
    a.text(426,228,'몸은 뒤쪽으로',42,G)
    a.text(1440,228,'탄은 앞쪽으로',42,Y)
    a.arrow(x-12,y-38,x-230,y-38,G,9)
    a.arrow(x+12,y-38,x+230,y-38,Y,9)
    a.dot(x,y,G,24)
    for k in (.12,.36,.60,.84):
        if 0<=u-k<.25:
            a.dot(1230-k*820+4040*(u-k),686-1100*k*(1-k),Y,12)
    a.note('민트는 가로 이동, 노랑은 발사 방향을 나타냅니다.')
    return a.im

def mario_run(f,grab):
    t=f/60-460.8
    if t<20.8:
        return grab(475.25+t).copy()
    return replay(grab(488.8+(t-20.8)*.5),'착지 다시 보기 0.5×','슈퍼 마리오브라더스')

def impact(f,grab):
    t=(f/60-260.94)
    a=Frame('피해량이 같다면 멈추는 시간도 같을까?', 'Unity  ·  비교용 설정')
    a.pic(360,175,1200,260,grab(253.3),(128,300,1792,661))
    for i,(x,c,factor) in enumerate([(418,G,.8),(1164,Y,2.1)]):
        a.text(x,550,'피해량',34,M,'l')
        a.text(x+351,550,'10',45,WHITE,'r')
        a.text(x,625,'정지 배율',34,M,'l')
        a.text(x+351,625,f'{factor:g}배',45,c,'r')
        a.line(x,712,x+423,712,GRID,16)
        a.line(x,712,x+min(factor,max(0,t-1)*.65)*200,712,c,16)
    a.note('두 공격이 주는 피해는 같습니다. 노란 쪽이 접촉 자세를 더 오래 유지합니다.')
    return a.im

def shake(f,grab):
    return replay(grab(min(3049/60,46.5+(f/60-61.68)*.75)),'흔들림 비교 0.75×','Unity')

def hunter(f,grab):
    t=f/60
    if t < 378.4:
        return replay(grab(363.6+(t-369.3)*.5),'같은 공격 0.5×','몬스터 헌터 월드 아이스본')
    if t < 400.48:
        return grab(357.12+t-387.68).copy()
    return replay(grab(357.62+(t-400.48)*.5),'칼끝 다시 보기 0.5×','몬스터 헌터 월드 아이스본')

def final_fight(f,grab):
    return grab(67.58+f/60-462.73).copy()

def span(start,end,renderer):
    return round(start*60),round(end*60),renderer

def cuts():
    return {
        2:[(16556,17431,exchange)],
        3:[span(38.53,83.52,jump),span(132.65,143.45,horizontal),
           span(318.42,326.82,backward),span(460.8,496.05,mario_run)],
        4:[span(61.68,67.56,shake),span(260.94,270.63,impact),
           span(369.3,378.4,hunter),span(387.68,412.48,hunter),span(462.73,470.43,final_fight)],
        6:[span(114.22,149.72,wait_for_input),span(163.9,171.68,wait_for_input),
           span(253.98,262.72,cutscene),span(334.6,351.6,door_label)],
        7:[span(33.27,44.32,speed_dots),(12972,14314,Corridor())],
        8:[span(90.5,103.68,residual),span(152.1,159.57,rolling),
           span(176.57,191.43,held_input),span(201.43,212.12,tangent)],
        9:[span(56.86,70.43,depth),(9321,9785,Corner())],
    }

def wait_for_input(f,grab):
    t = f/60
    if t < 122.08:
        a=Frame('기다리는 사이 무엇을 배웠을까?', '소닉 더 헤지혹 (2006)  ·  장면 분석')
        for i,(ts,title,desc) in enumerate([(108,'로딩 표시','잠시 기다린다'),(111.6,'스테이지 목표','골 링에 도착한다')]):
            x=92+i*925
            a.text(x+405,209,title,43,(G,Y)[i])
            a.pic(x,265,810,456,grab(ts),(180,12,1740,890))
            a.text(x+405,805,desc,39)
        return a.im
    if 131.43<=t<149.72:
        return grab(107.3+t-131.43).copy()
    a=Frame('준비가 끝나면 바로 움직일 수 있을까?', '시간선  ·  설명용 예시')
    for i,(label,end,color) in enumerate([('데이터 준비',1020,G),('연출 완료',1310,Y),('입력 허용',1660,WHITE)]):
        y=277+i*164
        a.text(107,y,label,42,color,'l')
        a.line(457,y,1754,y,GRID,8)
        a.line(457,y,end,y,color,12)
        a.dot(end,y,color,15)
    a.line(1310,451,1310,693,Y,3)
    a.line(1660,626,1660,693,WHITE,3)
    a.line(1310,686,1660,686,R,9)
    a.text(1485,734,'새 정보 없는 대기',33,R)
    a.note('이 틈을 줄여도 안내와 연출은 그대로 남습니다.' if t>=163.9
           else '데이터가 준비된 뒤에도 안내를 보여 주는 시간은 남길 수 있습니다.')
    return a.im

def cutscene(f,grab):
    a=Frame('장비를 발견하는 순간은 그대로', '루이지 맨션 3  ·  편집 예시')
    for i,(ts,label) in enumerate([(216,'장비 발견'),(224,'기능 확인'),(235,'다음 행동')]):
        x=107+597*i
        a.pic(x,185,515,257,grab(ts),(180,100,1740,878))
        a.text(x+258,491,label,37,(G,Y,WHITE)[i])
    u=clamp((f/60-255.9)/4.3)
    for i,(label,gap) in enumerate([('기존',400),('여백 조절',400-310*u)]):
        y=590+120*i
        a.text(110,y,label,34,M,'l')
        for x0,x1,c in [(370,751,G),(757,1116,Y),(1122,1122+gap,GRID),(1128+gap,1350+gap,WHITE)]:
            a.line(x0,y,x1,y,c,34)
    a.note('같은 정보를 전달한 뒤, 다음 조작까지의 여백만 줄입니다.')
    return a.im

def door_label(f,grab):
    # The old source label was cut off at the edge of this embedded frame.
    im=grab(f/60).copy()
    ImageDraw.Draw(im).rectangle((826,172,983,246),fill=BG)
    tag=ink('1996',30,M)
    im.paste(tag,(861,188),tag)
    return im

def speed_dots(f,grab):
    a=Frame('같은 시간에 얼마나 움직였을까?', '속력  ·  설명용 예시')
    u=clamp((f/60-33.68)/4)
    for i,(dist,c) in enumerate([(4,G),(8,Y)]):
        y=355+i*247
        a.line(287,y,1695,y,GRID,7)
        for k in range(9):
            x=287+176*k
            a.line(x,y-22,x,y+22,M,3)
        a.line(287,y,287+176*dist*u,y,c,6)
        a.dot(287+176*dist*u,y,c,24)
        a.text(287,y-94,f'4초에 {dist}칸',42,c,'l')
        if u==1:a.text(1695,y-94,f'초당 {dist//4}칸',45,c,'r')
    a.note('두 점이 동시에 출발합니다.' if u<1 else '초당 이동하는 칸 수가 두 배면 같은 시간에 두 배 멀리 갑니다.')
    return a.im

# These two inserts need the moments just outside the old cut. Use the exact
# independent source videos registered in the original edit plans.
class Clip:
    def __init__(self,filename,sha,start):
        self.filename=filename
        self.sha=sha
        self.first=round(start*60)
        self.stream=None
        self.last=-1

    def read(self,offset):
        import av, hashlib
        from pathlib import Path
        index=self.first+offset
        if self.stream is None or index<self.last:
            path=Path('D:/YamyamProduction/design-specifics-18-teaching-v2/recovered-footage')/self.filename[:4]/self.filename
            if self.stream is not None:
                self.stream.close()
            else:
                with path.open('rb') as raw:
                    assert hashlib.file_digest(raw,'sha256').hexdigest()==self.sha
            self.stream=av.open(str(path))
            video=self.stream.streams.video[0]
            assert video.average_rate==60
            video.thread_count=2
            self.stream.seek(int(self.first/60/video.time_base),stream=video)
            self.frames=self.stream.decode(video)
            self.last=-1
        while self.last<index:
            frame=next(self.frames)
            self.last=round(frame.time*60)
            if self.last>=index:self.cached=frame.to_image()
        assert index==self.last
        return self.cached

class Corridor(Clip):
    def __init__(self):
        super().__init__('DS07-kid-icarus-land.mp4','f1b1add3cf88a19993c3e592fb35f4b94fd68cf3893fb28ea2ecc5778b10d512',26)
    def __call__(self,f,grab):
        # The upper 1080x648 gameplay screen is displayed at native size.
        step=(f-12972)//2
        a=Frame('피트가 복도를 지나는 동안', '키드 이카루스 업라이징  ·  0.5×')
        a.im.paste(self.read(step).crop((0,0,1080,648)),(73,197))
        for i,(label,hint) in enumerate([('몸의 높이','어깨가 오르내리는 폭'),('바닥의 무늬','뒤로 지나가는 돌의 수'),('복도 출구','밝은 곳까지 남은 거리')]):
            c=G if i==(0 if step<160 else 1 if step<443 else 2) else M
            y=253+i*205
            a.line(1230,y,1825,y,c,5)
            a.text(1230,y+56,label,45,c,'l')
            a.text(1230,y+122,hint,35,WHITE,'l')
        return a.im

def residual(f,grab):
    a=Frame('공격이 끝난 뒤에도 움직이는 이유', '이동 거리  ·  설명용 모형')
    t=f/60-90.5
    # Contact displacement and residual velocity are different physical quantities.
    # Both arrows here encode displacement, not velocity.
    p=clamp((t-.55)/3.65)
    q=1-(1-clamp((t-4.2)/4.8))**2
    a.text(575,269,'공격 동작에 붙은 이동',45,G)
    a.text(1366,269,'남은 속력으로 더 간 거리',45,Y)
    a.line(180,566,1740,566,M,12)
    a.line(972,352,972,653,M,4)
    a.text(972,705,'공격 동작 종료',39,M)
    if p>.04:a.arrow(205,430,205+767*p,430,G)
    if q>.05:a.arrow(972,430,972+620*q,430,Y)
    a.dot(205+767*p+620*q,532,WHITE,26)
    a.note('공격 동작이 끝나도 관성 때문에 조금 더 움직일 수 있습니다.')
    return a.im

def rolling(f,grab):
    a=Frame('끝선에 닿을 때 얼마나 빠를까?', '구르기  ·  속력 조건 모형')
    t=f/60-152.1
    for i,(speed,label,c) in enumerate([(1.,'빠르게 굴러올 때',G),(.6,'천천히 굴러올 때',Y)]):
        x=154+907*i
        a.text(x+326,235,label,43,c)
        a.line(x,535,x+502,535,M,14)
        for k in range(14):
            a.line(x+502,367+24*k,x+502,380+24*k,M,3)
        v=max(0,t-.25)*speed
        r=clamp((v-2.52)/1.47) if not i else 0
        xx=x+51+451*clamp(v/2.52)+188*r
        yy=489+196*r*r
        a.dot(xx,yy,c,39,True)
        a.line(xx,yy,xx+34*cos(v*5),yy+34*sin(v*5),c)
        if v>=2.52:
            a.text(x+238,664,'경계에서 정지' if i else '경계 밖으로 진행',37,c)
    a.note('같은 기술이라도 경계에서 남은 속력을 보고 결과를 나눌 수 있습니다.')
    return a.im

def held_input(f,grab):
    t=f/60-176.566666667
    at=169.60+.5*min(13.82,max(0,t))
    a=Frame('잠깐 밀었을 때와 계속 밀었을 때', 'Unity  ·  0.5×  ·  입력 예시')
    a.pic(218,242,1484,478,grab(at),(218,284,1702,762))
    for i in range(2):
        x=239+741*i
        active=t>=.65 and t<(4.29 if not i else 10.94)
        c=(G,Y)[i]
        a.text(x+329,202,('잠깐 입력' if not i else '계속 입력'),39,c)
        a.line(x,743,x+647,743,GRID,11)
        a.line(x,743,x+647*clamp((t-.65)/10.29 if i else min(.354,(t-.65)/10.29)),743,c,11)
        a.text(x+322,818,'오른쪽으로 입력 중' if active else '입력 없음',36,c if active else M)
    return a.im

def tangent(f,grab):
    a=Frame('경계와 나란히 달리려면?', '위에서 본 입력 방향')
    t=f/60-201.43
    # Both characters start exactly on the boundary. Project in the top view.
    u=clamp((t-6)/3.55)
    for i,(label,c) in enumerate([('입력 전체를 막으면',R),('경계를 따라 움직이면',G)]):
        x=124+i*906
        a.text(x+355,222,label,42,c)
        a.d.rectangle((x,486,x+724,676),fill='#1c302c')
        a.line(x,486,x+724,486,M,7)
        a.arrow(x+104,486,x+585,350,Y)
        a.line(x+585,350,x+585,486,M,3)
        if i:
            a.arrow(x+104,486,x+585,486,G,13)
        else:
            a.line(x+180,408,x+240,490,R,12)
            a.line(x+180,490,x+240,408,R,12)
        a.dot(x+104+(481*u if i else 0),486,WHITE,19)
        a.text(x+354,595,'옆으로도 갈 수 없음' if not i else '바깥 방향만 제거',36,WHITE)
    a.note('같은 입력을 노란 화살표로 나타냈습니다. 오른쪽은 경계와 평행한 성분을 남깁니다.')
    return a.im

def depth(f,grab):
    t=f/60
    if t>=63.53:
        return grab(47.85+(f-round(63.53*60))/60).copy()
    a=Frame('지도에서 겹치는 길은 같은 깊이에 있을까?', '수중 이동  ·  설명용 모형')
    for i,(title,c) in enumerate([('위에서 본 위치',G),('옆에서 본 깊이',Y)]):
        x=128+i*910
        a.text(x+366,230,title,41,c)
        a.d.rectangle((x,314,x+743,719),fill='#112a33')
        for k in range(1,7):
            a.line(x+106*k,314,x+106*k,719,'#1c434b',2)
        for k in range(1,4):
            a.line(x,314+k*101,x+743,314+k*101,'#1c434b',2)
        a.line(x+61,521 if i==0 else 619,x+680,521 if i==0 else 619,G,21)
        if i:
            a.line(x+61,409,x+680,409,Y,21)
            a.arrow(x+380,438,x+380,590,WHITE,7)
        else:
            a.line(x+61,521,x+680,521,Y,9)
            a.dot(x+380,521,WHITE,37,True)
    a.note('같은 위치에 도착해도 위로 갈지 아래로 갈지 결정해야 합니다.')
    return a.im

class Corner(Clip):
    def __init__(self):
        super().__init__('DS09-forza-rally.mp4','c0471b2a94d01a2562fed71679cdf0cefca56d199b01ee7e1e580e139fcfc657',112.2)
    def __call__(self,f,grab):
        a=Frame('표지가 보이는 시점부터 코너를 빠져나갈 때까지','포르자 호라이즌 5 · 다시 보기')
        a.im.paste(self.read(f-9321).resize((1240,696),Image.Resampling.LANCZOS),(340,172))
        return a.im
