"""Teachable inserts on the original 60 Hz timeline. Reserve bottom 190 px."""
from lines import *
from functools import lru_cache
import math,io
from PIL import Image,ImageFont,ImageDraw
OLD=BASE/'local/cohort-20261212'
def source(n):
    e=f'DS{n:02}'
    return OLD/'output'/e/(e+'.clean.mp4')
RANGES={1:(17420,18160),2:(16556,17431),3:(24421,25249),4:(22704,23261),6:(19312,21442),7:(3346,4174),8:(6221,8808),9:(8472,9785),10:(3382,4145),11:(3334,3991),12:(12564,13538),13:(8617,9768),14:(7459,9473)}
BG='#09120f';WH='#f3f6ed';M='#abc0b7';G='#76dfcc';Y='#f8d682';R='#ff907e';GRID='#2c413a'
@lru_cache(None)
def font(sz):
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',sz)
    try:f.set_variation_by_axes([680 if sz>=40 else 540])
    except Exception:pass
    return f
def clip(v):return max(0,min(1,v))
@lru_cache(600)
def glyph(s,z,c,anchor):
    f=font(z)
    a,b,x,y=f.getbbox(s,anchor=anchor)
    pad=3
    img=Image.new('RGBA',(x-a+6,y-b+6))
    ImageDraw.Draw(img).text((pad-a,pad-b),s,font=f,fill=c,anchor=anchor)
    return img,a-pad,b-pad
def txt(x,y,s,z=39,col=WH,anchor='mm'):
    a,u,v=glyph(str(s),z,col,anchor)
    x,y=int(x+u),int(y+v)
    assert x>10 and x+a.width<1910 and y+a.height<894,(s,x,y)
    im.paste(a,(x,y),a)
def line(x,y,a,b,c=GRID,w=4):d.line((x,y,a,b),fill=c,width=w)
def dot(x,y,r,c=Y,fill=True,w=5):d.ellipse((x-r,y-r,x+r,y+r),fill=c if fill else None,outline=c,width=w)
def box(x,y,x1,y1,c=G,w=5):d.rounded_rectangle((x,y,x1,y1),radius=12,outline=c,width=w)
def arrow(x,y,x1,y1,c=G,w=6):
    line(x,y,x1,y1,c,w);u=math.atan2(y1-y,x1-x)
    d.polygon([(x1,y1)]+[(x1-26*math.cos(u+a),y1-26*math.sin(u+a)) for a in [-.46,.46]],c)
@lru_cache(36)
def grab(n,s):
    b=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(s),'-i',str(source(n)),'-frames:v','1','-f','image2pipe','-c:v','png','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    return Image.open(io.BytesIO(b)).convert('RGB')
@lru_cache(64)
def crop(n,s,rect,w,h):return grab(n,s).crop(rect).resize((w,h),Image.Resampling.LANCZOS)
def pic(n,s,x,y,w,h,rect=(180,80,1740,890)):im.paste(crop(n,s,rect,w,h),(x,y))
def head(title,label='원리 도식'):
    txt(86,77,title,58,Y,'lm');txt(1828,80,label,31,M,'rm');line(86,148,1834,148,GRID,3)
def note(s):txt(960,825,s,41,WH)
def pair(a,b):
    line(960,205,960,741,GRID,3);txt(495,219,a,44,G);txt(1425,219,b,44,Y)
def scene(n,t,live=None):
    global im,d
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    if n==1:
        head('타격이 끝난 뒤, 무엇을 확인할까?','대난투 · 장면 분석')
        pair('접촉 직전','상대가 밀려나는 순간' if t<6 else '승부가 끝났다는 표시')
        pic(1,285,90,285,810,420)
        pic(1,285.43 if t<6 else 289,1020,285,810,420)
        if t>.35:dot(593,482,91,G,False,7)
        if 2<t<6:
            dot(1148,326,46,Y,False,7);arrow(1388,478,1194,362,Y)
        note('다음 조작이 이어지는가, 결과를 읽어야 하는가?' if t<6 else '접촉   →   화면 밖으로 이동   →   경기 종료')
    elif n==2:
        if t<7:
            head('큰 동작을 하는 동안 상대의 위치는?','대난투 · 장면 분석')
            pair('마리오가 떠오른 순간','쿠파와 거리가 벌어진 뒤')
            pic(2,264,90,278,810,420);pic(2,259,1020,278,810,420)
            for x,y,col in [(355,310,G),(633,474,Y),(1174,421,Y),(1735,554,G)]:
                dot(x,y,55 if col==G else 73,col,False,5)
            note('민트  마리오      /      노랑  쿠파')
        else:
            head('같은 길이로 누르고, 동시에 놓으면','입력 비교 모형')
            u=t-7
            txt(960,220,'버튼 누름' if u<2.8 else '버튼 놓음',39,WH)
            for i,(c,label) in enumerate([(G,'즉시 반응'),(Y,'늦은 출발 · 관성')]):
                y=390+i*235;txt(95,y,label,37,c,'lm')
                line(495,y,1780,y,GRID,6);line(495,y-56,495,y+56,WH,3)
                start=.35+i*.6;v=clip((u-start)/(2.8-start))
                x=495+(v*890 if not i else 710*v+410*(1-(1-clip((u-2.8)/1.35))**2))
                if u>=2.8:line(1385-180*i,y-55,1385-180*i,y+55,M,3)
                line(495,y,x,y,c,8);dot(x,y,23,c)
                if u>4.2:txt(x,y+67,'정지',31,c)
            note('세로선은 손을 뗀 위치, 점은 현재 위치입니다.' if u>=2.8 else '같은 입력에서 출발 시점부터 비교해 보세요.')
    elif n==3:
        head('점프 초반에 높이를 먼저 확보하는 방법','스매시의 원리 · 설명용 곡선')
        txt(105,221,'이륙 직후의 높이',39,WH,'lm')
        u=clip((t-.3)/9)
        for i in range(6):line(136,720-80*i,1140,720-80*i)
        for j in range(11):line(136+j*100,320,136+j*100,720)
        for k,c in [(0,G),(1,Y)]:
            def height(x):return 2*x-x*x if not k else .7*(2*x-x*x)+.3*(1-(1-min(x/.31,1))**2)
            for a in range(1,round(200*u)+1):
                line(136+(a-1)*5,720-height((a-1)/200)*400,136+a*5,720-height(a/200)*400,c,6)
            for a in range(1,1+int(u*10)):dot(136+a*100,720-height(a/10)*400,9,c)
            dot(136+1000*u,720-height(u)*400,14,c)
        txt(1280,256,'일정한 가속도',36,G,'lm');txt(1280,326,'초반에 큰 가속도',36,Y,'lm')
        for j,s in enumerate(['강한 상승 속도','잠깐 더 크게 감속','평소의 중력으로']):
            txt(1280,476+j*85,str(j+1)+'    '+s,41,WH if t>[0,2.4,6][j] else GRID,'lm')
        note('가로축은 시간  ·  같은 시각의 높이를 비교하세요')
    elif n==4:
        head('히트 스톱 중 칼끝은 어디까지 갔을까?','Unity · 정지 구간 확대')
        pair('멈춤이 시작된 순간','멈춤이 풀리기 직전')
        for x,s in [(80,383.42),(1010,383.50)]:pic(4,s,x,272,826,464,(1090,442,1570,712))
        for i,x in enumerate([80,1010]):
            if t<.4+i*1.8:continue
            dot(x+466,554,20,G,False,5)
            if i and t>3.2:
                dot(x+466,564,9,Y,False,5)
                arrow(x+602,495,x+493,547,Y)
                if t>4.25:
                    pic(4,383.50,1610,300,198,198,(1330,575,1395,640));box(1610,300,1808,498,Y,3)
                    dot(1701,391,16,G,False,4);dot(1701,412,10,Y,False,4)
        note('같은 타격 판정 1회   ·   공격자의 자세만 조금 진행')
    elif n==6:
        head('문 하나를 지나는 동안','바이오하자드 · 장면 분석')
        if live is None:
            for i,(s,text,col) in enumerate([(329,'길을 고른다',G),(335,'전환을 기다린다',Y),(341,'다시 움직인다',G)]):
                x=86+600*i
                pic(6,s,x,244,544,408,(370,12,1550,897))
                txt(x+272,721,text,38,col)
                if t>22 or t>1.8*i:line(x,672,x+544,672,col,7)
            note('조작이 돌아오는 지점을 기준으로 공백을 찾습니다.' if t>20 else '선택이 끝나고 다음 선택이 시작되는 곳을 봅니다.')
        else:
            im.paste(live,(122,173));v=t-(334.6-19312/60)
            for i,(s,a,b) in enumerate([('복도에서 조작',0,4),('문 열기',4,11.75),('다음 방에서 조작',11.75,17)]):
                y=285+i*171;c=Y if i==1 else G
                txt(1130,y,s,40,c if v>=a else M,'lm');line(1130,y+60,1760,y+60,GRID,9)
                if v>=a:line(1130,y+60,1130+630*clip((v-a)/(b-a)),y+60,c,9)
    elif n==7:
        head('화면을 가로지르는 시간','설명용 가정 · 초당 60프레임')
        u=clip((t-.65)*60/256);f=int(256*u);x=192+f*6
        txt(960,237,'256 픽셀',46,Y)
        line(192,310,1728,310,M)
        for i in range(257):line(192+i*6,310,192+i*6,352 if i%32==0 else 327,M,2)
        line(192,455,1728,455,GRID,10);line(192,455,x,455,G,10);dot(x,455,22,G)
        txt(960,558,f'{f} 프레임    /    {f} 픽셀 이동',51,G)
        if t>6.3:txt(960,702,'256 프레임   ÷   60 프레임/초   ≈   4.27초',59,Y)
        note('한 프레임마다 1픽셀씩 전진')
    elif n==8:
        second=t>21.1
        head('같은 끝선, 다른 결과' if not second else '끝선에 닿은 시점이 달라지면','대난투 · 상태별 이동 모형')
        pair(*(('폭스 일루전','팔콘 킥 · 전진 중') if not second else ('전진 구간에 도착','마무리 구간에 도착')))
        u=t if not second else t-21.1
        if not second and u>=14.15:u-=14.15
        for i in range(2):
            x=134+i*915;c=[G,Y][i]
            fall=(i==1)^second
            v=u-(4.93 if i and not second and t<14.15 else 0)
            line(x,539,x+550,539,M,15)
            for j in range(17):line(x+550,320+21*j,x+550,330+21*j,M,3)
            txt(x+550,290,'끝선',30,M)
            xx=x+45+505*clip((v-.3)/2.55)
            yy=503
            if fall:xx+=158*clip((v-2.85)/1.28);yy+=204*clip((v-2.85)/1.28)**2
            line(x+45,503,min(x+550,xx),503,c,6)
            if xx>x+550:
                for h in range(1,10):dot(x+550+(xx-x-550)*h/10,503+(yy-503)*(h/10)**2,5,c)
            dot(xx,yy,27,c)
            if v>3.5:txt(x+265,648,'발판 밖으로' if fall else '끝에서 정지',45,c)
        if live is not None:
            d.rectangle((0,156,1920,884),BG)
            im.paste(live.crop((0,24,1464,500)),(228,229))
            txt(520,184,'전진 중에 도착',39,G)
            txt(1380,184,'마무리 중에 도착',39,Y)
            for idx,edge in enumerate((745,1460)):
                for y in range(230,696,26):line(edge,y,edge,y+12,[G,Y][idx],3)
            for k in range(2):
                xx=160+920*k;line(xx,732,xx+445,732,G,10);line(xx+445,732,xx+650,732,Y,10)
                pos=xx+(199 if not k else 461)
                if t>37.15+3.45*k:dot(pos,732,16,WH)
                line(xx,755,xx+650*clip((t-34.51667)/8.6),755,M,4)
            note('민트  전진      /      노랑  마무리      /      흰 점  끝선에 닿은 시점')
        elif t>18:note('기술이 끝나 갈 때는 같은 끝선에서도 멈출 수 있습니다.' if second else '접근   →   끝선에 닿음   →   이동 결과')
        else:note('점은 캐릭터의 위치를 나타냅니다.')
    elif n==9:
        if t>=14.15:
            head('표지가 보이는 시점부터 코너를 빠져나갈 때까지','포르자 호라이즌 5 · 다시 보기')
            im.paste(live,(340,172))
        else:
            head('코너의 방향을 알려 주는 두 단서','포르자 호라이즌 5 · 장면 분석')
            pic(9,160.8,82,188,1180,611)
            x=82+(246-45)*1180/390;y=188+(65-20)*611/202
            if t>1:box(x-18,y-15,x+245,y+115,Y,7)
            if t>4:arrow(x+45,y+128,x+198,y+170,Y,9)
            txt(1547,250,'노란 방향 표지',42,Y)
            pic(9,160.8,1327,309,438,135,(955,286,1351,408))
            if t>=7.7:
                pic(9,160.8,1400,511,290,217,(180,655,486,884))
                box(1398,509,1691,730,G)
                txt(1544,777,'같은 순간의 미니맵',34,G)
                box(83,619,314,798,G,6)
    elif n==10:
        head('처리가 빨라지면 생각할 시간도 줄어든다','메테오스 사례 · 원리 모형')
        pair('기존 처리 속도','최적화 후')
        for i in range(2):
            x=184+930*i;c=[G,Y][i]
            for j in range(7):line(x,330+54*j,x+600,330+54*j,GRID,2)
            for j in range(11):line(x+60*j,330,x+60*j,654,GRID,2)
            u=clip((t-.35)/(8 if not i else 5.25))
            y=330+324*u;line(x,665,x+600,665,M,6)
            for j in range(2):dot(x+270+j*60,y-31,22,[Y,G][j])
            txt(x+300,722,'판단 가능' if u<1 else '도착',40,c)
            line(x,285,x+600,285,GRID,8)
            line(x,285,x+600*(1-u),285,c,8)
        note('계산 횟수에 게임 시간을 묶어 둔 경우')
    elif n==11:
        head('플릭 입력   ·   같은 위치까지 얼마나 빨리 갔을까?','입력 판정 모형')
        pair('천천히 기울임','빠르게 튕김')
        for i in range(2):
            x=170+i*930;col=[G,Y][i];u=clip((t-.6)/5);hit=[.68,.18][i]
            line(x,644,x+645,644,M)
            line(x,330,x,644,M)
            line(x,401,x+645,401,Y,3)
            txt(x+643,367,'기울기 기준',28,Y,'rm')
            for j in range(int(120*u)):
                def f(q):return 644-min(286,243*q/hit)
                line(x+645*j/120,f(j/120),x+645*(j+1)/120,f((j+1)/120),col,7)
            dot(x+645*u,f(u) if u>=1/120 else 644,13,col)
            if u>=hit:
                dot(x+645*hit,401,21,col,False)
                line(x+645*hit,422,x+645*hit,644,col,3)
                txt(x+322,716,['늦게 통과   →   걷기','일찍 통과   →   대시'][i],39,col)
        note('가로축은 시간  ·  세로축은 스틱 기울기')
    elif n==12:
        head('표적 하나를 추가하면 확인할 것','대난투 64 · 연습 과제')
        pair('마리오의 경로','동키콩의 경로')
        pic(12,156,98,272,792,426,(370,131,1549,765))
        pic(12,182,1030,272,792,426,(370,131,1549,765))
        a,b=(('표적까지 닿는가?','표적까지 닿는가?') if t<5.8 else ('놓친 뒤 다시 뛸 수 있는가?','다른 동작으로 재도전할 수 있는가?'))
        if t>2:
            if t<6.2:
                dot(602,323,32,G,False,6);dot(1224,322,32,Y,False,6)
            txt(493,750,a,37,G);txt(1425,750,b,37,Y)
        if t>8.3:note('배치   →   캐릭터별 도달 확인   →   실패 후 재시도')
    elif n==13:
        if t<5.45:
            head('화면 왼쪽 아래에 뜨는 네 가지 후보','대난투 · 용사')
            pic(13,145.05,80,190,1200,675,(180,12,1740,890))
            box(148,727,404,861,Y,6)
            pic(13,145.05,1310,282,515,308,(272,728,539,888))
            txt(1567,675,'메뉴를 연 순간',38,G)
        else:
            head('어떤 기술이 나왔고, 무엇을 골랐을까?','대난투 · 커맨드 선택')
            pair('첫 번째 메뉴','두 번째 메뉴' if t>=10.7 else '선택한 기술')
            s=145.05 if t<6.5 else 145.45 if t<7.4 else 145.85
            pic(13,s,118,284,756,454,(272,728,539,888))
            if t>=10.7:pic(13,162.84,1046,284,756,454,(272,728,539,888))
            else:
                pic(13,146.8,1046,284,756,454,(272,728,539,888))
            if t>=7.5:box(125,509,657,613,G,6)
            if t>=13.4:box(1052,342,1623,440,Y,6)
            note('후보 네 줄은 무작위   ·   커서가 가리킨 한 줄은 직접 선택' if t>=10.7 else '커서가 세 번째 줄에서 멈춥니다.')
    elif n==14:
        if t<22.84:
            head('뒤처진 사람에게 돌아오는 기회','대난투 · 상대적 보정 원리')
            pair('선두','추격자')
            for i in range(2):
                x=495+930*i;c=[G,Y][i]
                dot(x,394,72,c,False,9)
                line(x-71,394,x+71,394,c,9);line(x-26,331,x-26,457,c,9)
                txt(x,528,'스매시볼',38,c)
                if t>4.8:
                    if i:arrow(x+145,444,x+145,333,Y,9)
                    txt(x,611,['상대적으로 얻기 어려움','얻을 기회 증가'][i],38,WH)
                if t>7:
                    txt(x,715,['비장의 무기 게이지','게이지가 더 빠르게 충전'][i],38,c)
                    if i:arrow(x+269,755,x+269,686,Y,8)
            if t>17:
                d.rectangle((80,172,1840,869),BG)
                pair('경기 도중 등장하는 아이템','전투가 벌어지는 지형')
                pic(14,117,100,270,794,445,(180,12,1740,890));pic(14,145,1026,270,794,445,(180,12,1740,890))
                note('아이템과 지형도 경기의 흐름을 바꿉니다.')
            else:note('참가자가 선택한 경기 규칙에 따라 달라집니다.')
        else:
            head('설정에서 고르는 두 가지 규칙','대난투 · 규칙 설정 화면')
            pic(14,136.6,100,194,1050,630,(198,64,1298,824))
            for k,(a,s) in enumerate([('FS Meter','차지 비장의 무기'),('Items','아이템 설정')]):
                y=342+k*397;col=G if not k else Y
                if t>=22.84+2*k:
                    box(182,y-38,1058,y+38,col,6)
                    txt(1260,y-32,a,42,col,'lm');txt(1260,y+35,s,46,WH,'lm')
    else:raise KeyError(n)
    return im
def live_window(n):
    if n==8:return (8292,138.2,8.6,1464,500,"crop=1464:500:228:251")
    if n==6:return (round(334.6*60),327,17,855,642,'crop=1172:880:374:12')
    if n==9:return (8472+849,157.7,(9785-8472-849)/60,1240,696,'crop=1560:880:180:12')
def view(n,t):
    live=None
    if live_window(n):
        f,s,duration,w,h,_=live_window(n)
        rel=t-(f-RANGES[n][0])/60
        if rel>=0 and rel<duration:live=grab(n,round(s+rel,3)).crop((374,12,1546,892) if n==6 else (180,12,1740,892)).resize((w,h))
    return scene(n,t,live)
