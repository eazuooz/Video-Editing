"""GR20. Deliberately separate the source case, our Unity tests and the schematic examples."""
from math import sin,cos,pi
from early import CaptureFrame as Frame,G,M,Y,R,WHITE,clamp

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [15,15,17,17,17,15,15,17,15,17,15,17,17,17,17,17,17,17,17,17,17,15,17,15,15,15,17,17,17,17,15,15,15,17,15,17,10],1)}
CUE_FRAMES={}
HEAD=["이 검은 어디를 지나갔을까?","무엇을 고쳐 달라고 할까?","뒤로 뛰는 힘","착지할 때 볼 곳","잠깐 사라지는 무기","손이 몸을 지나는 순간","휘두르고 난 다음","어깨를 보면 달라지는 것","맞은 사람이 가려지면","박수에도 힘이 들어간다","색이 같아 보이는 두 조각","눈의 높이와 표정","확대해야 보이는 점","햇빛 아래 사라지는 마법","위로 쓰면 짧아지는 기술","지상과 공중을 비교하는 기준","첫 자세까지의 시간","몸이 도는 중심","마지막 한 번은 뚫고 나가게","덜어낼 곳과 더할 곳","한 장의 메모가 주는 힌트","어디에 맞았나요?","별이 사라진 이유","물이 얼음처럼 보일 때","무대에 들어서면 얼굴이 어두워진다","구름 한쪽만 빽빽하다면","멀리서 납작해지는 기둥","같은 재료로 거리 만들기","화려한 무늬와 싸우는 주인공","눈에 띄는 선은 무엇을 뜻할까?","밟을 곳은 어디인가","바닥보다 먼저 봐야 할 것","얼굴을 바짝 당겨 보는 이유","눈 속의 작은 빛","엔딩 사진을 고른다면","고칠 곳을 어떻게 전할까?","감수할 때 남길 세 가지"]
COUNTS=[4,4,5,5,5,4,4,5,4,5,4,5,5,5,5,5,5,5,5,5,5,4,5,4,4,4,5,5,5,5,4,4,4,5,4,5,3]
GROUPS={"1":[2,3],"2":[1,6,3],"3":[0,1],"4":[6],"5":[4,5],"6":[3,5],"7":[2,3],"8":[2,3,6],"9":[9],"14":[8],"18":[10,11],"19":[4,5],"21":[5],"22":[5],"25":[14,15],"26":[12],"29":[13],"33":[15],"35":[3,13],"36":[1],"37":[1,3,15]}
WIDE=(0,0,1920,1080)
INK='#243947'
PAPER='#f9efd4'
BLUE='#489ebb'
DEEP='#143143'
PLUM='#693f5c'
CENTERS=(514,1406)


def audio_windows(scene):
    return ()


def time_at(s,t):
    n=COUNTS[int(s)-1]
    starts=CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k=sum(round(t*60)>=a for a in starts[1:])
    return k,max(0,t-starts[k]/60)


def panel(f,x,word,bg=PAPER):
    f.text(x,199,word,37,Y if x==514 else G)
    f.d.rectangle((x-422,248,x+422,746),fill=bg)


def disk(f,x,y,r,c):
    f.d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=c)


def burst(f,x,y,r,c,n=9):
    pts=[]
    for i in range(2*n):
        length=r*(1 if i%2==0 else .5)
        a=i*pi/n
        pts.append((x+cos(a)*length,y+sin(a)*length))
    f.d.polygon(pts,fill=c)


def gesture(f,s,k,t,tau):
    if s=='10':
        a=.5-.5*cos(t*4)
        for cx,title,w in zip(CENTERS,('팔과 손을 나란히','손목까지 접었다가'),(0,.77)):
            panel(f,cx,title,DEEP)
            for move in (-1,1):
                # Two forearms and palms projected in a flat joint diagram.
                tilt=.57-.47*a
                elbow=(cx+move*200,693)
                wrist=(elbow[0]-move*193*sin(tilt),elbow[1]-193*cos(tilt))
                bend=tilt-w*a
                tip=(wrist[0]-move*149*sin(bend),wrist[1]-149*cos(bend))
                f.line(*elbow,*wrist,'#94bcce',38)
                f.line(*wrist,*tip,Y,45)
                disk(f,*tip,22,Y)
                disk(f,*wrist,18,BLUE)
        f.note('손목 각도에 따라 손끝이 그리는 길이 달라집니다.')
    elif s=='11':
        for cx,label,sleeve in zip(CENTERS,('밝기가 비슷할 때','한쪽만 더 어둡게'),('#639ab4','#285171' if k>=2 else '#639ab4')):
            panel(f,cx,label)
            f.d.polygon([(cx-54,326),(cx-165,363),(cx-234,455),(cx-130,536),
                (cx-122,677),(cx+122,677),(cx+130,536),(cx+234,455),(cx+165,363),(cx+54,326)],fill='#639ab4')
            f.d.polygon([(cx+100,343),(cx+165,363),(cx+234,455),(cx+130,536),(cx+98,451)],fill=sleeve)
            f.d.polygon([(cx-63,325),(cx,412),(cx+63,325)],fill=PAPER)
            f.line(cx-110,618,cx+110,618,INK,13)
            disk(f,cx,617,20,'#dda33f')
        f.note('소매를 구별하게 만드는 작은 명도 차이')
    else:
        close=s=='13' and k>0
        for j,x in enumerate(CENTERS):
            label={'12':('눈의 세로 길이','피격 표정' if k>=2 else '조금 짧게'),
                   '13':('확인할 얼굴','수정한 얼굴'),'34':('빛을 가리는 앞머리','선을 옮긴 앞머리')}[s][j]
            panel(f,x,label,DEEP)
            scale=1 if s!='13' or close else .34
            rad=194*scale
            disk(f,x,500,rad,'#e5be95')
            disk(f,x,510,rad*.94,'#ffe0ac')
            for sign in (-1,1):
                ex=x+sign*79*scale
                h=scale*(72 if j==0 and s=='12' else 50)
                if s=='12' and j==1 and k>=2:
                    f.line(ex+sign*36,465,ex-sign*22,486,INK,13)
                    f.line(ex-sign*22,486,ex+sign*38,499,INK,13)
                    f.line(ex+sign*31,410,ex-sign*27,444,INK,13)
                else:
                    f.d.ellipse((ex-33*scale,482-h,ex+33*scale,482+h),fill=INK)
                    disk(f,ex-10*scale,458+25*(1-scale),11*scale,WHITE)
            if s=='13' and not j:
                disk(f,x+113*scale,548*scale+500*(1-scale),6*scale,PLUM)
                if k>=3:f.d.ellipse((x+88,523,x+138,573),outline='#b73828',width=5)
            if s=='34':
                f.d.polygon([(x-124,376),(x-50,347),(x-93+58*j,477),(x-107,411)],fill='#804630')
            f.line(x-30*scale,500+86*scale,x+30*scale,500+86*scale,INK,max(3,round(9*scale)))
        f.note({'12':'표정을 정할 때는 눈과 눈썹을 함께 봅니다.','13':'왼쪽 얼굴의 볼을 살펴보세요.',
                '34':'하얀 점이 앞머리와 겹치는지 보세요.'}[s])



def effects(f,s,k,t,tau):
    beat=(t%3.4)/3.4
    if s in ('15','16'):
        start=(232,681)
        rotate=clamp(tau*.75) if s=='16' and k==2 else float(s=='16' and k>=3)
        a=-.82*(1-rotate)
        y=681-268*rotate
        length=(t%3.1)/2.05
        size=clamp(length)
        for angle,yy,extent,c in [(0,681,843,G),(a,y,588,R)]:
            x1=start[0]+extent*cos(angle)
            y1=yy+extent*sin(angle)
            f.line(start[0],yy,x1,y1,c,8)
            disk(f,start[0],yy,15,WHITE)
            disk(f,start[0]+size*extent*cos(angle),yy+size*extent*sin(angle),22,c)
            f.dot(x1,y1,c,21,True)
        if not rotate:
            for yy in range(round(y1)+37,654,28):
                f.line(x1,yy,x1,yy+14,M,4)
        f.text(1260,338,'어느 쪽이 짧을까요?' if s=='15' else '가로 폭과 이동 거리',43,Y,'l')
        f.text(1260,458,'위로 이동',36,R,'l')
        f.text(1260,549,'옆으로 이동',36,G,'l')
        if s=='16' and k>=3:
            f.text(1260,667,'지상과 공중에서 각각 확인',34,M,'l')
        f.note('같은 지점에서 실제로 이동한 길이를 비교해 보세요.')
    elif s=='17':
        for j,(y,c,title) in enumerate(((350,Y,'돌아서 준비'),(659,G,'바로 준비'))):
            f.text(120,y,title,39,c,'l')
            points=[(465,y),(1032,y-136 if j==0 else y),(1584,y)]
            for first,last in zip(points,points[1:]):
                f.line(*first,*last,'#53645f',8)
            q=clamp((t%3.8)/(2.72 if not j else 1.45))*2
            step=min(1,int(q))
            x=points[step][0]+(points[step+1][0]-points[step][0])*(q-step)
            yy=points[step][1]+(points[step+1][1]-points[step][1])*(q-step)
            f.dot(1584,y,c,38,True)
            disk(f,x,yy,25,c)
            if q>=2:f.text(1696,y,'준비',34,c,'l')
        f.note('같은 순간에 눌렀을 때 출발 자세가 언제 완성되나요?')
    elif s=='20':
        for j,x in enumerate(CENTERS):
            panel(f,x,('주변까지 반짝일 때','폭발 자리에 집중할 때')[j],DEEP)
            for h in range(11 if j and k>=1 else 53):
                u=x+(h*407%755)-377
                v=278+(h*263+33*t)%421
                disk(f,u,v,4+(h%5),('#eedc8a','#9ccbcf')[h%2])
            if beat<.58:
                amount=sin(beat/.58*pi)**.5
                burst(f,x,474,209*amount,'#e77552',13)
                burst(f,x,474,164*amount,Y)
                disk(f,x,474,72*amount,WHITE)
            if j and k>=2 and beat>.36:
                for i in range(11):
                    p=2*pi*i/11+.11
                    v=(beat-.36)/.64
                    disk(f,x+cos(p)*(52+55*v),490+sin(p)*46-v*(85+i*3),(28+i*2)*(1.4-v),('#75909c','#869ca8','#94b2c0')[i%3])
        f.note('섬광이 사라진 뒤에도 폭발한 위치가 보이나요?')
    elif s=='23':
        for j,x in enumerate(CENTERS):
            panel(f,x,('몸 뒤에 갇힌 별','몸 밖까지 퍼진 별')[j],DEEP)
            extent=307 if j and k>=2 else 93
            for i in range(8):
                p=2*pi*i/8+.18
                r=extent*clamp(beat*1.65)
                burst(f,x+cos(p)*r,500+sin(p)*r*.6,35*(1-beat*.8),Y,5)
            f.d.rounded_rectangle((x-148,390,x+148,701),radius=90,fill='#497596')
            disk(f,x,398,78,'#739bba')
            f.dot(x,511,R,18,True)
        f.note('빨간 원이 시작점입니다. 별이 어깨 너머로 보이나요?')



def pillar(f,x,top,bottom,width,strength):
    for j in range(width):
        lit=.5+.5*cos(4.35*(j/width-.29))
        shade=(lit-.5)*strength
        f.line(x-width//2+j,top,x-width//2+j,bottom,tuple(round(m+shade) for m in (81,135,148)),1)
    f.d.ellipse((x-width//2,top-13,x+width//2,top+13),fill='#a2c8c6')


def stage(f,s,k,t,tau):
    if s=='24':
        for j,x in enumerate(CENTERS):
            panel(f,x,('비슷한 푸른빛','초록빛을 섞은 수면')[j],'#a5cce0')
            for n in range(7):
                u=x-422+n*112
                h=300+(n*37)%112
                f.d.polygon(((u,648),(u+36,h+78),(u+119,h),(u+142,645)),fill='#698caf')
                f.d.polygon(((u,648),(u+36,h+78),(u+119,h),(u+74,555)),fill='#c1e3ee')
            water='#388d82' if j and k>=2 else '#82adcd'
            f.d.rectangle((x-422,539,x+422,746),fill=water)
            for q in range(22):
                u=x-398+(q*137+t*19)%650
                yy=546+(q*81)%191
                f.line(u,yy,u+q%6*20+35,yy,'#a5dfda',5)
        f.note('물과 바위가 만나는 경계를 살펴보세요.')
    elif s in ('27','28'):
        for j,x in enumerate(CENTERS):
            label=('얇은 빛의 띠','넓어진 명암') if s=='27' else ('뒤쪽이 또렷할 때','앞쪽이 또렷할 때')
            panel(f,x,label[j],'#7ea9b5')
            if s=='27':
                for q in range(5):
                    u=x+(q-2)*150
                    w=round(68+51*(1-clamp((t-1)/3)))
                    if k>=2 and j:
                        pillar(f,u,327,746,w,141)
                    else:
                        f.d.rectangle((u-w//2,327,u+w//2,746),fill='#508093')
                        f.line(u-w//4,327,u-w//4,746,'#b4ccdc',4)
                        f.d.ellipse((u-w//2,314,u+w//2,340),fill='#a2c8c6')
            else:
                weight=bool(j and k>=2)
                for q in (-1,0,1):
                    pillar(f,x+q*258,313,588,129,42 if weight else 152)
                f.d.polygon(((x-422,562),(x+422,562),(x+422,746),(x-422,746)),fill='#557991')
                for q in (-1,1):
                    pillar(f,x+q*164,439,705,203,149 if weight else 43)
        f.note('같은 거리에서 양쪽의 둥근 면을 비교하세요.' if s=='27' else '어느 기둥이 더 가까워 보이나요?')
    else:
        # Players must pick the upper shelf before following the small projectile.
        f.d.rectangle((150,207,1770,744),fill=DEEP)
        for i in range(11):
            u=152+i*147
            f.d.polygon(((u,209),(u+142,209),(u+91,730),(u+4,730)),fill=('#365566','#346470','#514a69')[i%3])
        x=960+int(330*sin(t*1.1)) if s in ('31','32') else 960
        mark=(s=='31' and k>=2) or s=='32' or (s=='36' and k>=2)
        f.d.rectangle((490,340,1430,364),fill='#738c91')
        if s=='36':f.d.rectangle((1134,412,1640,630),fill='#738c91')
        f.d.rectangle((x-409,522,x+409,552),fill='#738c91')
        if mark:
            f.line(x-408,522,x+408,522,Y,10)
            for edge in (x-408,x+408):f.line(edge,522,edge,546,Y,9)
        if s=='32':
            floor='#d6cc8a' if 1<=k<3 else '#325662'
            f.d.rectangle((150,631,1770,744),fill=floor)
            y=668
            q=1694-(t*342)%1443
            burst(f,q,y,28,Y,5)
            disk(f,q,y,10,WHITE)
        else:
            if s=='31' and k<2:
                disk(f,x,342+(t%2.5)*159,19,G)
            elif k>=2 or s=='31':
                u=(t%2.8)/2.8
                cx=x-239+462*u
                cy=502-108*4*u*(1-u)
                disk(f,cx,cy,19,G)
                f.line(x-235,522,x-235,512,G,5)
        f.note({'30':'장식과 밟을 수 있는 발판을 구분할 수 있나요?',
                '31':'밟는 면의 양 끝이 배경을 지나도 보이나요?',
                '32':'바닥을 따라 움직이는 노란 빛을 찾으세요.',
                '36':'오른쪽에서 발판 끝을 찾고, 그다음 점프를 시험합니다.'}[s])



# Durations from the Unity clip sampler. Both views of a pose use identical time codes.
SECONDS=(2.3333,2.3333,1,1,1.6,1.6,2/3,16/15,14/15,2/3,2.4,2.4,.8,16/15,16/15,16/15)


def view(f,img,line):
    f.pic(416,167,1088,612,img,WIDE)
    f.note(line)


def split(f,a,b,left,right):
    for x,img,label,c in zip(CENTERS,(a,b),(left,right),(Y,G)):
        f.text(x,204,label,37,c)
        f.pic(x-424,250,848,477,img,WIDE)


def motion(f,s,k,t,tau,take):
    number=int(s)
    seq=GROUPS[str(number)]

    def once(n):
        seconds=SECONDS[n]
        if t<seconds*3:
            return (t%seconds)/seconds
        return .998*((t-3*seconds)%4)/4

    if s=='01':
        phase=once(3)
        if k<2:
            view(f,take(3,phase),'검 끝을 따라가 보세요.' if t<3 else '같은 동작을 느리게 다시 봅니다.')
        else:
            split(f,take(2,phase),take(3,phase),'앞에서 본 베기','옆에서 본 베기')
            f.note('같은 순간  ·  두 방향')
    elif s=='02':
        idx=seq[min(2,k)]
        view(f,take(idx,(t%4)/4),('우리 기사의 도약','착지','검을 거두는 순간','개발 중에 확인할 질문')[k])
    elif s in ('03','07','19'):
        phase=once(seq[0])
        if s=='03' and k in (1,2):phase=.434
        if s=='07' and k==3:phase=.705
        if s=='19' and k in (2,3):phase=.47
        split(f,take(seq[0],phase),take(seq[1],phase),'정면에 가깝게','옆에서')
        f.note({'03':'팔과 몸이 겹치지 않는 쪽을 찾으세요.',
                '07':'플레이어가 보게 될 검의 끝 자세',
                '19':'검 끝이 얼마나 뻗어 나가는지 보세요.'}[s])
    elif s=='04':
        phase=once(6)
        view(f,take(6,phase),'발이 닿은 자리에 기준선을 놓습니다.')
        if k>=1 and phase>.33:
            f.line(866,687,1058,687,G,6)
            f.dot(957,667,Y,40,True)
    elif s in ('05','06'):
        if s=='05':
            split(f,take(4,.47),take(5,.47),'정면에서 가려지는 검','옆에서 드러나는 검')
            f.note('무기를 숨기는 시점은 어느 각도에서 보일까요?')
        else:
            a,b=(.47,.25) if k<3 else ((tau%1.60)/1.60,tau%1)
            split(f,take(5,a),take(3,b),'몸에서 먼 검','몸을 지나는 검')
            f.note('같은 기사의 찌르기와 베기' if k<3 else '두 동작을 기본 속도로 재생합니다.')
    elif s=='08':
        if k==4:
            view(f,take(6,(tau%4)/4),'별도의 착지 동작  ·  상체가 다시 서는 순간')
        else:
            phase=.18+.585*(t%4)/4
            split(f,take(2,phase),take(3,phase),'상체가 돌아가는 방향','검이 이어 가는 방향')
            f.note('검 끝을 따라가다 어깨 쪽을 다시 보세요.')
    elif s=='09':
        phase=(t%4)/4
        split(f,take(9,phase),take(9,phase),'몸을 덮는 빛','몸 바깥으로 퍼지는 빛')
        amount=max(0,sin((phase-.08)*pi*1.62))
        if amount>.01:
            burst(f,514,481,200*amount,Y)
            burst(f,514,481,120*amount,WHITE)
            for j in range(8):
                a=j*pi/4
                burst(f,1406+148*cos(a),487+156*sin(a),30*amount,Y,5)
        f.note('같은 피격 동작 위에 설명용 섬광을 겹쳤습니다.')
    elif s=='18':
        phase=once(10)
        if k<2:
            split(f,take(10,phase),take(11,phase),'회전하는 어깨','바깥으로 도는 검')
            f.note('다음 도식에서 중심을 바꿔 봅니다.')
        else:
            for j,x in enumerate(CENTERS):
                panel(f,x,('몸을 지나는 축','등 뒤에 있는 축')[j],DEEP)
                a=2*pi*phase
                center=(x+85*j*cos(a),500+85*j*sin(a))
                f.d.ellipse((x-156-85*j,500-156-85*j,x+156+85*j,500+156+85*j),outline='#629caa',width=5)
                disk(f,*center,51,BLUE)
                f.line(*center,center[0]+156*cos(a),center[1]+156*sin(a),Y,14)
                disk(f,x,500,11,WHITE)
            f.note('위에서 본 회전  ·  흰 점은 축, 파란 원은 몸입니다.')
    elif s in ('21','22'):
        phase=.47 if k<3 or s=='21' else (tau%3)/3
        view(f,take(5,phase),'표시한 두 선은 검토 의견입니다.' if s=='21' else '표시한 곳은 설명을 위한 예시입니다.')
        if s=='21' and k>=2:
            f.line(1099,524,1356,540,Y,6)
            if k>=3:f.arrow(1099,514,1350,453,G,7)
        if s=='22' and (.36<phase<.52):
            f.dot(1356,540,G,38,True)
            burst(f,1448 if k<2 else 1356,540,42,Y)
    elif s=='25':
        split(f,take(14,t%4/4),take(15,t%4/4),'약한 조명','얼굴과 어깨에 비치는 빛')
        f.note('같은 거리에서 투구의 바깥선을 비교하세요.')
    elif s=='33':
        img=take(15,(t%4)/4)
        f.pic(250,303,528,297,img,WIDE)
        f.pic(1012,223,688,538,img,(574,40,1342,640))
        f.note('같은 기사를 작게 보고 얼굴을 확대했습니다.')
    elif s=='35':
        split(f,take(3,.38),take(13,.57),'검을 힘껏 휘두른 순간','공격을 버티는 순간')
        f.note('마지막 한 장에 어떤 이야기를 담고 싶으세요?')
    elif s=='37':
        images=(take(1,.43),take(3,.39),take(15,.60))
        for j,img in enumerate(images):
            x=372+588*j
            f.pic(x-284,308,568,320,img,WIDE)
            f.text(x,695,('관찰한 위치','원하는 결과','확인할 거리')[j],39,G if j<=k else M)
        f.note('한 장에 표시하고 직접 다시 확인합니다.')

def staging(f,s,k,t,tau,take):
    if s=='14':
        img=take(8,t%4/4)
        split(f,img,img,'흰 조각','어두운 면을 더한 조각')
        for j,cx in enumerate(CENTERS):
            for n in range(9):
                u=(.36*t+n*.101)%1
                x=cx-84-u*309
                y=494+sin(n*2.07)*u*151
                f.d.polygon([(x-23,y),(x+3,y-15),(x+25,y),(x+5,y+14)],fill=WHITE)
                if j and k>=3:
                    f.d.polygon([(x-23,y),(x+25,y),(x+5,y+14)],fill=BLUE)
        f.note('밝은 곳에서도 조각이 날아가는 방향을 볼 수 있나요?')
    elif s=='26':
        view(f,take(12,t%.8/.8),'오른쪽의 구름을 몇 덩어리로 합쳐 봅니다.')
        # Keep the clouds clear of the runner in the middle.
        for side in (0,1):
            n=3 if not side or k>=2 else 15
            for j in range(n):
                cx=(478 if not side else 1265)+(j*87+17*t)%175
                y=255+47*(j%3)
                r=28 if n==3 else 13
                for a,b in ((-1,0),(0,-.36),(1,0)):
                    disk(f,cx+a*r*.87,y+b*r,r,('#9bb8c5','#688fa7','#b6cad8')[j%3])
    elif s=='29':
        img=take(13,(t%4)/4)
        phase=clamp((t-1)/4)
        for j,cx in enumerate(CENTERS):
            panel(f,cx,('무늬가 강한 유리','빛을 낮춘 유리')[j],DEEP)
            values=(('#22566b','#405175','#44426b','#577389') if j and k>=3
                    else ('#9dd1db','#e3aa56','#ae705c','#88a6bf'))
            # Intersect a synthetic glass pattern with the empty Unity backdrop.
            from PIL import Image,ImageChops,ImageDraw
            tile=img.resize((844,475),Image.Resampling.LANCZOS)
            glass=Image.new('RGB',tile.size,tile.getpixel((0,0)))
            mask=ImageChops.difference(tile,glass).convert('L').point(lambda v:255 if v<14 else 0)
            pen=ImageDraw.Draw(glass)
            for a in range(-1,11):
                for b in range(-1,5):
                    if (a+1)*5+b>66*phase:continue
                    x=89*a
                    y=133*b+(67 if a%2 else 0)
                    pen.polygon(((x,y-64),(x+82,y),(x,y+64),(x-82,y)),fill=values[(a+b)%4])
            tile.paste(glass,(0,0),mask)
            f.im.paste(tile,(cx-422,261))
        f.note('표면의 장식보다 먼저 방패를 찾을 수 있나요?')
    elif s=='36':
        if k<4:
            stage(f,s,k,t,tau)
        else:
            view(f,take(1,clamp(tau/3.2)),'다음에는 이 점프를 발판이 있는 무대에서 시험합니다.')


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau=time_at(scene,t)
    def take(i,phase):
        return grab('knight',4*i+min(239/60,4*max(0,phase)))

    diagram=(str(int(scene)) not in GROUPS or (scene=='36' and k<4) or (scene=='18' and k>=2))
    f=Frame(HEAD[int(scene)-1],'얌얌코딩  ·  원리 도식' if diagram else '얌얌코딩  ·  유니티 기사 시연')
    if scene in ('10','11','12','13','34'):
        gesture(f,scene,k,t,tau)
    elif scene in ('15','16','17','20','23'):
        effects(f,scene,k,t,tau)
    elif scene in ('24','27','28','30','31','32'):
        stage(f,scene,k,t,tau)
    elif scene in ('14','26','29','36'):
        staging(f,scene,k,t,tau,take)
    else:
        motion(f,scene,k,t,tau,take)
    return f.im
