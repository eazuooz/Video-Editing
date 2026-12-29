from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=17 else 10 for i in range(1,18)}
TITLES=["이 불빛을 숫자로 그릴 수 있을까?","종이에 먼저 그리던 시절","아홉 다음에 왜 글자가 나올까?","한 자리에 담긴 네 칸","오른쪽부터 하나씩","셋 다음에 벌어지는 일","어느 칸을 더했는지 보세요","두 자리를 붙이면","불빛의 첫 줄을 읽어 보세요","이번 줄은 직접 맞혀 보세요","여덟 줄을 차례로 넣어 보면","색을 세 가지로 칠하려면","같은 자리를 겹쳐 보세요","입력할 때 줄일 수 있는 것","작은 불빛 하나가 보이기까지","그리기 쉬워진 뒤에 남은 일","첫 줄을 다시 읽으면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from PIL import Image
# On-screen lamp at logical (160,136). Each logical pixel uses a 6x6 sample on the Unity recording.
MASK=(0x18,0x3C,0x7E,0x7E,0x7E,0x7E,0x3C,0x3C)
LAMP=('00033000','00333300','02333320','02333320','02333320','02222220','00111100','00111100')
assert tuple(int(''.join('0' if c=='0' else '1' for c in row),2) for row in LAMP)==MASK
COLORS=(GRID,'#2d3765','#3376b9','#7becff')

def board(f,x,y,w,level=8,mode='mono',focus=-1,back=GRID):
    for v,row in enumerate(LAMP):
        for j,d in enumerate(row):
            a,b=x+j*w,y+v*w
            c=int(d) if v<level else 0
            if mode=='low':paint=G if c&1 else GRID
            elif mode=='high':paint=Y if c&2 else GRID
            elif mode=='mono':paint=G if c else GRID
            elif mode=='blank':paint=GRID
            else:paint=COLORS[c] if c else back
            if mode=='bright' and c==3:paint=WHITE
            f.d.rectangle((a,b,a+w-3,b+w-3),fill=paint)
    if focus>=0:
        y0=y+w*focus
        f.d.rectangle((x-6,y0-6,x+8*w+4,y0+w+4),outline=Y,width=5)


def number(f,x,y,val,w,c):
    for j,wt in enumerate([8,4,2,1]):
        a=x+j*w
        f.d.rectangle((a,y,a+w-8,y+w-8),fill=c if val>0 and wt&val else GRID)
        f.text(a+(w-8)//2,y+(w-8)//2,wt,36 if w>=90 else 28,BG if val>0 and wt&val else WHITE)
    if val>=0:f.text(x+2*w-4,y+w+68,format(val,'X'),60,c)


def count_up(f,n,k,u,t):
    if n==3:
        for i in range(17):
            x=200+i*95
            if i<=10:
                f.text(x,321,str(i),39,WHITE)
            if k>0 and (i<=9 or k==2 and i<11+int(6*u) or k>=3):
                f.text(x,595,format(i,'X'),44,G if i<=9 else Y)
            if 10<=i<=15 and k>=2 and (i<11+int(6*u) or k==3):
                f.line(x-30,659,x+30,659,Y,5)
        f.text(157,223,'10진수',37,M,'l')
        f.text(157,491,'16진수',37,M,'l')
        if k==3:f.note('16진수의 10은 우리가 평소에 쓰는 16입니다.')
    elif n==4:
        for digit in range(16):
            x=181+(digit%4)*430
            y=255+(digit//4)*146
            if not k and digit not in (10,15):continue
            f.text(x,y,format(digit,'X'),49,Y)
            if k<=1:f.text(x+145,y,f'=  {digit}',42)
            else:
                for j in range(4):
                    a=x+62+j*59
                    f.d.rectangle((a,y-27,a+49,y+23),fill=G if (8>>j)&digit else GRID)
        f.note(['A는 10, F는 15','0부터 15까지','왼쪽부터 8, 4, 2, 1','네 칸으로 16가지'][k])
    else:
        vals={5:[-1,0,1+int(u>=.405),3],6:[4,4,5+int(u>=.21)+int(u>=.42),8],7:[9,10,11+sum(u>=t0 for t0 in (.12,.34,.52)),15]}
        v=vals[n][k]
        number(f,644,319,v,160,G)
        if v>0:
            s=' + '.join(str(w) for w in (8,4,2,1) if w&v)
            f.note(s+f'   =   {v}' if v&(v-1) else f'값이 {v}인 칸만 켜요')
        elif v==0:f.note('모두 끄면 0')
        if n==6 and k==0:
            number(f,194,351,3,77,M)
            f.arrow(530,451,613,451,Y,5)


def reveal(f,n,k,u,t):
    if n==8:
        if k==3:
            for j in range(8):
                for i in range(8):
                    x=681+70*i
                    y=222+70*j
                    c=G if i<4 else Y
                    f.d.rectangle((x,y,x+63,y+63),fill=c if (128>>i)&78 and j<=int(u*8) else GRID)
            f.note('4E 한 줄을 반복한 모습')
        else:
            number(f,280,342,4,152,G)
            number(f,1040,342,14,152,Y)
            f.note('왼쪽 4칸과 오른쪽 4칸')
    elif n==10:
        number(f,272,340,3,154,G)
        number(f,1032,340,12,154,Y)
        if k<2:f.d.rectangle((270,527,901,615),fill=BG)
        if k<3:f.d.rectangle((1030,527,1660,615),fill=BG)
        f.note(['가운데 네 칸','먼저 왼쪽을 더해 보세요','2 + 1 = 3','8 + 4 = 12, 16진수로 C'][k])
    elif n==11:
        steps=[0,round(1+4*u),5+int(u*2),8][k]
        board(f,256,225,71,level=steps,focus=steps-1)
        f.line(539,202,539,814,WHITE,5)
        for j in range(steps):
            y=260+j*71
            for i,num in enumerate(f'{MASK[j]:02X}'):
                f.text(1077+i*171,y,num,43,G if i==0 else Y)
        if k>=2:f.text(1519,505,'가운데 4줄',45,Y)
    elif n in (12,13):
        if n==12 and k<2:
            board(f,301,269,65)
            f.text(561,207,'꺼짐과 켜짐',39)
            if not k:
                for i,(colour,txt) in enumerate(((GRID,'0  ·  꺼짐'), (G,'1  ·  켜짐'))):
                    y=378+i*175
                    f.d.rectangle((1084,y,1195,y+111),fill=colour)
                    f.text(1394,y+55,txt,50)
            else:
                f.arrow(888,534,1031,534,Y,6)
                board(f,1101,269,65,mode='color')
                f.text(1361,207,'투명과 세 가지 색',39)
            return
        for j,label in enumerate(['첫째 장','둘째 장','겹친 결과']):
            x=143+608*j
            f.text(x+216,242,label,39)
            board(f,x,325,54,mode=['low','high','color'][j])
            if n==13 or k==3:
                px,py=[(0,0),(3,6),(1,4),(4,2)][k if n==13 else 3]
                a=x+54*px
                b=325+54*py
                f.d.rectangle((a-3,b-3,a+54,b+54),outline=R,width=6)
        if n==13:f.note(['둘 다 꺼짐  ·  투명','첫째만  ·  남색','둘째만  ·  파랑','둘 다 켜짐  ·  하늘색'][k])
    elif n==14:
        board(f,206,239,69)
        for j,v in enumerate(MASK):
            f.text(1037,272+69*j,format(v,'02X'),42,Y if 1<j<6 else G)
        if k>=1:
            f.line(1147,381,1147,650,Y,6)
            f.line(1121,381,1147,381,Y,6)
            f.line(1121,650,1147,650,Y,6)
        if k>=2:
            f.text(1447,506,'7E를 4번',55,Y)
            f.text(1447,614,'같은 값과 반복 횟수',36)
    else:
        if n==16:
            back=['#213358','#213358','#e3e8ed','#e3e8ed'][k]
            for j in range(2):
                x=214+927*j
                board(f,x,242,71,mode='bright' if j and (k!=1 or t%88>44) else 'color',back=back)
                f.text(x+284,853,'불빛' if not j else '더 밝은 불빛',36)
        else:
            board(f,202,243,69,focus=0)
            f.line(478,199,478,807,WHITE,6)
            number(f,967,409,1,90,G)
            number(f,1422,409,8,90,Y)
            f.text(1379,281,'첫 줄의 두 자리',45)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==17 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'얌얌코딩  ·  유니티 픽셀 관찰' if n in (1,9,15) else '얌얌코딩  ·  모눈 실험')
    if n in (1,9,15):
        im=grab('courier',36.11+t/60%3.09 if n==1 and not k else 37.30)
        if n==1:
            f.pic(102,255,960,540,im,FULL)
            f.dot(594,675,Y,29,True)
            if k:
                f.arrow(664,660,1110,520,Y,6)
                board(f,1214,232,63,mode='color' if k==1 else 'mono',focus=0 if k==3 else -1)
            if k==3:f.text(1465,816,'첫 줄   18',49,Y)
        elif n==9:
            board(f,184,235,70,focus=0)
            f.line(464,214,464,805,WHITE,5)
            if k>=1:
                number(f,959,381,1,92,G)
                number(f,1393,381,8,92,Y)
            f.text(1373,251,'왼쪽 네 칸   /   오른쪽 네 칸',43)
            if k==3:f.text(1373,702,'1   8',72,Y)
        else:
            board(f,248,222,70,mode='color',back='#202648')
            crop=im.crop((960,816,1008,864)).resize((560,560), Image.Resampling.NEAREST)
            f.im.paste(crop,(1135,222))
            if k>=2:f.d.rectangle((1344,217,1484,364),outline=Y,width=6)
            f.text(528,843,'투명과 세 가지 색',38,G)
            f.text(1415,843,'실제 등  ·  최근접 확대',38,Y)
    elif n==2:
        count=min(8,round(8*u)) if k==2 else 8 if k==3 else 0
        board(f,252,225,70,count)
        if k<2:
            f.text(1341,447,'1980년대 초반',62,Y)
            f.text(1341,582,'모눈종이와 키보드',44)
        if k==3:
            for j,val in enumerate(MASK):
                f.text(1396,259+j*70,format(val,'02X'),45,G)
            f.arrow(915,511,1205,511,G,7)
    elif n<8:count_up(f,n,k,u,t)
    else:reveal(f,n,k,u,t)
    return f.im
