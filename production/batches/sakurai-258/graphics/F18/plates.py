"""GR18. One character, one common mouth cycle, one camera per comparison."""
from math import cos,sin,pi
from early import CaptureFrame as Frame,G,M,Y,WHITE,clamp

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    (16,17,16,15,19,16,16,17,16,16,17,16,17,17,10),1)}
CUE_FRAMES={}
HEAD=["목소리 없이 찾아보세요","눈을 가리는 한 줄","정면에서 정한 자리","한 컷만 보면 좋은 자리","세 장으로 하는 말","이대로 정면을 본다면","시선에 맞춰 옮기기","게임에서 입을 그리는 법","몸 전체가 바뀐다면","머리부터 꼬리까지","어떤 모양을 미리 만들까","볼에 선을 그었더니","얼굴이 작아질수록","대사를 끄고 마지막 확인","표정이 전달되는 자리"]
FULL=(0,0,1920,1080)


def audio_windows(scene):
    return ()


def time_at(s,t):
    n=2 if s=='15' else 4
    starts=CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k=sum(round(t*60)>=a for a in starts[1:])
    return k,max(0,t-starts[k]/60)


def pair(f,left,right,words,small=False):
    w,h=(336,189) if small else (848,477)
    for x,tint,img,label in zip((508,1412),(Y,G),(left,right),words):
        f.text(x,207,label,38,tint)
        f.pic(x-w//2,497-h//2,w,h,img,FULL)


def single(f,image,title):
    f.pic(408,169,1104,621,image,FULL)
    f.text(960,836,title,38)


def glasses(f,k,tau):
    # Draw the two eyes on identical profiles and interrupt just one temple line.
    ink=(58,36,38)
    for j,c in enumerate((498,1422)):
        f.text(c,209,('테가 눈을 가릴 때','어디를 지울까요?' if k<2 else '눈 주변의 선을 덜었을 때')[j],37,(Y,G)[j])
        f.d.rounded_rectangle((c-400,258,c+400,731),radius=18,fill=(203,230,232))
        f.d.ellipse((c-195,282,c+194,691),fill=ink)
        f.d.ellipse((c-138,348,c+197,686),fill=(255,220,183),outline=ink,width=6)
        f.d.polygon(((c+180,472),(c+223,540),(c+173,548)),fill=(255,220,183))
        f.d.ellipse((c-191,288,c+125,456),fill=ink)
        f.d.ellipse((c-194,320,c-58,605),fill=ink)
        f.d.ellipse((c-103,478,c-24,585),fill=(242,187,145),outline=ink,width=6)
        f.d.ellipse((c+102,480,c+138,535),fill=ink)
        f.d.ellipse((c+110,484,c+123,496),fill=WHITE)
        f.line(c+74,466,c+126,448,ink,7)
        f.line(c+119,593,c+160,583,ink,9)
        rim=(26,67,95)
        f.d.ellipse((c+152,451,c+217,560),outline=rim,width=11)
        gap=int(54*clamp(tau*2)) if j and k==2 else 54 if j and k==3 else 0
        f.line(c-68,504,c+120-gap,504,rim,19)
        if gap<37:
            f.line(c+120+gap,504,c+160,504,rim,19)
        if j and k>=2:
            f.d.ellipse((c+55,440,c+185,570),outline=(176,72,39),width=5)
    f.note('안경 다리 한 줄을 어디까지 그릴까요?' if k<2 else '눈동자와 겹치는 선만 지웠습니다.')


def vertex(f,t):
    # A labelled diagram. The gate study itself uses whole-model scaling.
    for j in range(3):
        u=(0,clamp((t%5)/4),1)[j]
        cx=369+590*j
        f.text(cx,215,('원래 모양','두 모양의 중간','눌린 모양')[j],38,(M,Y,G)[j])
        def pos(a,v):
            return (cx+round((168+67*v)*cos(a)),713-round((164-70*v)*(1+sin(a))))
        points=[pos(i*pi/6,u) for i in range(12)]
        f.d.polygon(points,fill=(30,69,63))
        f.d.line(points+points[:1],fill=G,width=6)
        for x,y in points:
            f.dot(x,y,M,8)
        a=pos(pi/3,0)
        b=pos(pi/3,1)
        if j==1:
            for shape in (0,1):
                shapepts=[pos(i*pi/6,shape) for i in range(12)]
                f.d.line(shapepts+shapepts[:1],fill=M,width=2)
            f.arrow(*a,*b,Y,5)
        f.dot(*pos(pi/3,u),Y,15)
    f.note('블렌드 셰이프  ·  같은 점이 어디로 움직일지 정합니다.')

def expression(f,s,k,t,tau,take):
    cycle=t%4
    if s=='01':
        labels=('왼쪽','오른쪽') if k<2 else ('코 아래','볼 쪽')
        pair(f,take(0,cycle),take(1,cycle),labels)
        f.note('어느 쪽이 말을 걸고 있을까요?' if k<2 else '두 입은 같은 순간에 열립니다.')
    elif s=='03':
        u=[tau,3.96,3.96-tau,0][k]
        single(f,take(2,u),'같은 자리에 붙인 입  ·  '+('옆에서 정면으로' if k<2 else '정면에서 옆으로'))
    elif s=='04':
        pair(f,take(0,cycle),take(1,cycle),('정면에 고정','볼 쪽으로 옮김'))
        f.note('옆얼굴만 나오는 장면에서 말이 더 잘 보이는 쪽은?')
    elif s=='05':
        for j,sec in enumerate((.32,2.,3.56)):
            x=85+592*j
            f.text(x+280,231,('닫기','살짝 열기','크게 열기')[j],39,M)
            f.pic(x,288,560,315,take(5,sec),FULL)
            if j==int((t%4)*.75):
                f.line(x,620,x+560,620,Y,8)
        f.note('턱은 그대로 두고 입 모양만 바꿨습니다.')
    elif s=='06':
        u=t if k<3 else 3.96
        pair(f,take(2,u),take(3,u),('코 아래에 고정','볼에 고정'))
        f.note('고개를 돌리면 입의 자리가 어때 보이나요?')
    elif s=='07':
        u=t if k<2 else 2 if k==2 else 2+tau*.7
        pair(f,take(3,u),take(4,u),('볼에 고정','보는 각도에 따라 이동'))
        f.note('중간 각도에서 정지' if k==2 else '시선이 달라질 때도 자연스럽게 보이나요?')
    elif s=='08':
        if k<2:
            single(f,take(10,cycle),'다람쥐로 살펴보는 대화 장면의 원리')
        else:
            pair(f,take(0,cycle),take(1,cycle),('코 아래','볼 쪽'))
            f.note('입을 열고 닫는 횟수를 세어 보세요.')


def finish(f,s,k,t,tau,take):
    if s=='09':
        if k<2:
            single(f,take(11,t%4),'모자와 꼬리까지 한 번에 볼게요.')
        else:
            single(f,take(7,min(tau*.64,1.96) if k==2 else 1.96),'통로 높이를 표시한 막대')
    elif s=='10':
        u=min(2,t)
        pair(f,take(7,u),take(6,u),('원래 키','전체 크기 변형'))
        f.note('왼쪽은 막대에 머리가 겹칩니다.' if k==0 else '모자 챙과 꼬리도 함께 눌렸습니다.')
    elif s=='12':
        pair(f,take(8,1),take(9,1),('짧은 선을 더한 볼','입만 남긴 볼'),k>=2)
        f.note('얼굴의 크기가 달라지면 어떤가요?')
    elif s=='13':
        pair(f,take(0,t%4),take(1,t%4),('외곽에 닿은 입','뺨에 보이는 입'),k>=2)
        f.note('입이 벌어지는 순간을 보세요.')
    elif s=='14':
        if k<2:
            pair(f,take(0,t%4),take(1,t%4),('왼쪽','오른쪽'))
            f.note('두 얼굴을 다시 비교해 보세요.')
        else:
            pair(f,take(4,2),take(4,3.96),('회전 중간','정면'))
            f.note('입이 움직이는 모든 각도를 확인합니다.')
    else:
        pair(f,take(1,t%4),take(4,tau),('옆에서 읽히는 입','시점이 변할 때의 입'),k==1)
        f.note('게임에서 보이는 크기와 각도로 확인하세요.')


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau=time_at(scene,t)
    diagram=scene in ('02','11')
    f=Frame(HEAD[int(scene)-1],'원리 도식' if diagram else '얌얌코딩  ·  유니티 다람쥐 시연')

    def take(i,sec):
        return grab('faces',4*i+min(239/60,max(0,sec)))

    if scene=='02':
        glasses(f,k,tau)
    elif scene=='11':
        vertex(f,t)
    elif scene<='08':
        expression(f,scene,k,t,tau,take)
    else:
        finish(f,scene,k,t,tau,take)
    return f.im
