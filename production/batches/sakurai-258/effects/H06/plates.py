"""H06. Observe hit marks in recordings and check the timing on a separate Unity toy."""
from early import CaptureFrame as Frame, BG, G, Y, WHITE, M, R, GRID, clamp

REFERENCE_SECONDS={f'{i:02}':v for i,v in enumerate(
    (16,17,16,16,16,16,16,16,18,17,17,17,17,16,19,17,20,16,10),1)}
CUE_FRAMES={}
HEAD=["어디에 맞았을까요?","같은 주먹을 두 번 보면","한 대씩 끊어 보기","기계와 쇳조각","바닥이 어두울 때","막았을 때도 신호가 필요해요","첫째, 힘에 맞는 크기","둘째, 빛과 모양의 균형","셋째, 진짜로 닿은 곳","몸통 가운데가 어색한 이유","넷째, 겹치는 순서","다섯째, 표정이 보이나요?","여섯째, 다음 주먹이 오기 전에","일곱째, 밝은 바닥으로 옮겨 보기","주먹이 멈춘 사이","멈춰 있는 동안 한 장씩","어느 쪽으로 날아갈까?","어떤 표시를 먼저 고칠까요?","한 번에 읽히는 타격 표시"]
GAMES={"1":["sf2",6.58,8.18,[7.34,7.43,7.568],[720,200,1460,959],"무릎 옆의 작은 청록색 별과 오른쪽까지 길게 뻗는 다리."],"3":["falcon",14.16,14.82,[14.18,14.28,14.46],[360,0,1550,1080],"연타 사이 노란 섬광, 하얀 호와 다음 붉은 타격점."],"4":["zero",22.85,24.35,[23.02,23.21,23.4],[700,320,1540,930],"오른편 기계에 생기는 흰 표시와 주황색 불꽃, 그 위를 지나는 파편."],"5":["siren",25.61,27.41,[26.27,26.45,26.54],[536,58,1490,850],"도끼의 금색 궤도와 붉은 모양 안의 흰 중심, 그 위의 수치."]}
LABEL={1:'슈퍼 스트리트 파이터 2 터보',3:'대난투  ·  캡틴 팔콘',4:'록맨 제로',5:'하데스 II'}
FOCUS={1:('발차기 직전','무릎 근처의 별','별이 사라진 뒤'),3:('첫 불빛','하얀 곡선','다음 타격'),
       4:('표적','하얀 자국','남은 조각'),5:('도끼의 궤적','붉은 바탕과 흰 중심','피해량 확대')}
CENTER={1:(1033,680),3:(982,427),4:(994,477),5:(1020,467)}
WIDE=(0,0,1920,1080)
ACTION=(251,129,1675,922)
PIVOT=1036


def audio_windows(scene):
    return ()


def local(scene,t):
    count=3 if scene=='19' else 5
    marks=CUE_FRAMES.get(scene) or [round(REFERENCE_SECONDS[scene]*60*j/count) for j in range(count)]
    k=sum(t>=m for m in marks[1:])
    return k,t-marks[k]


def focus(f,x,y,r,col):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,col,r,True)


def game(n,t,k,grab):
    key,start,end,picks,box,prompt=GAMES[str(n)]
    count=round((end-start)*60)
    a,b,c,d=box
    freeze=t>=count*3+min(count*4,321)
    tag='기본 속도  ·  '+str(t//count+1)+' / 3' if t<count*3 else '¼배속' if not freeze else '세 순간 비교'
    f=Frame(HEAD[n-1],LABEL[n]+'  ·  '+tag)
    if freeze:
        for j,pos in enumerate(picks):
            x=372+588*j
            w=540
            h=round(w*(d-b)/(c-a))
            y=471-h//2
            region=(842,253,1285,621) if n==5 and j==2 else box
            f.pic(x-w//2,y,w,h,grab(key,pos),region)
            if n==5 and j==2:
                focus(f,x+161,y+round(.56*h),61,G)
            if j==1:
                f.d.rectangle((x-w//2-6,y-6,x+w//2+6,y+h+6),outline=Y,width=6)
            f.text(x,786,FOCUS[n][j],36,Y if j==1 else WHITE)
        f.text(960,856,prompt,33,M)
    else:
        pos=start+t%count/60 if t<count*3 else start+(t-3*count)/240
        image=grab(key,pos)
        rect=(0,0,image.width,image.height)
        if n==5:rect=(0,0,image.width,980)
        elif n==1:rect=(0,0,1450,1080)
        w=round(606*rect[2]/rect[3])
        x=701-w//2
        f.pic(x,183,w,606,image,rect)
        if t>=count*3 and abs(pos-picks[1])<.09:
            cx,cy=CENTER[n]
            focus(f,x+w*cx/rect[2],183+606*cy/rect[3],63 if n==1 else 90,R)
        f.text(1527,387,('무릎 근처','손이 닿을 때','오른쪽 기계','도끼의 궤적')[(1,3,4,5).index(n)],38,Y)
        f.text(1527,540,FOCUS[n][1],36)
        f.note('같은 순간을 세 번 본 뒤 천천히 살펴봅니다.' if t<count*3 else prompt)
    return f.im


def dual(f,shot,which,words,fr,caption,crop=ACTION):
    h=round(838*(crop[3]-crop[1])/(crop[2]-crop[0]))
    for j,idx in enumerate(which):
        x=519+j*882
        f.text(x,201,words[j],39,(Y,G)[j])
        f.pic(x-419,503-h//2,838,h,shot(idx,fr),crop)
    f.note(caption)


def triptych(f,shot,modes,words,fr,caption):
    crop=(478,107,1534,973)
    for j,(mode,title) in enumerate(zip(modes,words)):
        x=376+j*584
        f.text(x,220,title,37,(Y,G,WHITE)[j])
        f.pic(x-268,270,536,439,shot(mode,fr),crop)
    f.note(caption)


def boxes(f,shot,k,dt):
    fr=min(57,40+dt//6) if k==0 else 57
    f.pic(90,204,1088,612,shot(6,fr),WIDE)
    if fr==57:
        ratio=1088/1920
        focus(f,90+967*ratio,204+535*ratio,69*ratio,Y)
        if k>=2:focus(f,90+1170*ratio,204+535*ratio,134*ratio,G)
        if k>=3:f.dot(90+PIVOT*ratio,204+535*ratio,R,9)
    for j,(head,desc,col) in enumerate([('히트박스','공격을 검사하는 곳',Y),('허트박스','맞을 수 있는 곳',G),('두 원의 접점','이번 시연의 타격점',R)]):
        if k<j:break
        f.text(1496,294+171*j,head,42,col)
        f.text(1496,360+171*j,desc,34,M)


def hold(f,shot,k):
    crop=(550,89,1510,922)
    for j,fr in enumerate((57,61,65)):
        x=377+j*581
        f.pic(x-265,238,530,460,shot(20,fr),crop)
        px=x-265+(PIVOT-crop[0])*530/960
        if k>0:
            f.line(px,230,px,706,BG,8)
            f.line(px,230,px,706,G,4)
        f.text(x,755,('맞은 순간','4프레임 뒤','8프레임 뒤')[j],36,Y if j==1 else WHITE)
    f.note('초록 선은 주먹이 처음 닿은 자리입니다.' if k else '같은 동작에서 네 장 간격으로 골랐습니다.')


def replay(t,rapid=False):
    if t<342:
        return 24+t%114, '기본 속도  ·  '+str(t//114+1)+' / 3'
    start,span=(47,77) if rapid else (45,68)
    u=(t-342)%(span*4+115)
    if u>=span*4:return (76 if rapid else 62), '정지 비교'
    return start+u//4,'¼배속'


def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    k,dt=local(scene,t)
    if n in LABEL:return game(n,t,k,grab)
    def shot(idx,fr):
        return grab('marks',4*idx+fr/60)
    fr,speed=replay(t,n==13)
    # Hold the same contact frame while comparing small differences in size or placement.
    if n in (7,8,10) and t>=342:
        u=(t-342)%339
        fr,speed=(46+u//5,'1/5배속') if u<145 else (60,'정지 비교')
    tag='유니티  ·  태엽 권투'
    if n in (7,8,10,13,17) or n==15 and k<3:tag+='  ·  '+speed
    f=Frame(HEAD[n-1],tag)
    if n==2:
        if k<2:
            f.pic(349,158,1222,687,shot(0,fr),WIDE)
            f.text(960,852,'주먹과 로봇 사이를 보세요.',35,Y)
        else:
            stamp=31+dt%104 if k==2 else min(61,42+dt//4)
            if k==4:stamp=60
            dual(f,shot,(0,6),('동작만','동작과 별'),stamp,'별이 처음 나타나는 자리에서 주먹이 멈춥니다.')
    elif n==6:
        if k<3:
            dual(f,shot,(6,23),('맞을 때','막을 때'),fr,'별과 파란 테두리가 나타나는 곳을 비교해 보세요.')
        else:
            stamp=25+min(76,dt//2) if k==3 else 61
            triptych(f,shot,(6,23,24),('맞기','막기','피하기'),stamp,'피하면 주먹과 로봇 사이가 벌어집니다.')
    elif n==7:
        dual(f,shot,(1,2),('작은 별','큰 별'),fr,'같은 세기로 친 주먹입니다. 어느 쪽이 더 아파 보이나요?')
    elif n==8:
        dual(f,shot,(3,4),('가산 합성','별과 흰 중심'),fr,'한눈에 중심을 찾을 수 있는 쪽을 골라 보세요.')
    elif n==9:
        boxes(f,shot,k,dt)
    elif n==10:
        dual(f,shot,(5,6),('몸통 중심','두 원이 맞닿은 곳'),fr,'불빛이 얼굴에 뜨나요, 주먹 끝에 뜨나요?')
    elif n==11:
        if k<2:
            dual(f,shot,(6,7),('앞쪽의 별','뒤로 퍼지는 고리'),fr,'고리와 로봇이 겹치는 곳을 보세요.')
        else:
            stamp=min(68,51+dt//5) if k!=4 else 67
            triptych(f,shot,(7,8,9),('고리','둥근 조각','금속 불꽃'),stamp,'모양과 움직임으로 재질도 짐작할 수 있어요.')
    elif n==12:
        stamp=min(63,45+dt//5)
        if k<2:
            dual(f,shot,(10,12),('얼굴 앞에 그릴 때','얼굴 뒤에 그릴 때'),fr,'눈이 어떻게 바뀌는지 보세요.')
        else:
            triptych(f,shot,(10,11,12),('맨 앞','벽 뒤','벽과 얼굴 사이'),stamp if k<4 else 61,'눈과 별이 함께 보이는 순서를 찾습니다.')
    elif n==13:
        dual(f,shot,(13,14),('첫 별이 남는 쪽','첫 별이 사라지는 쪽'),fr,'세 번 때립니다. 박자를 따라 세어 보세요.')
    elif n==14:
        stamp=min(60,44+dt//5)
        if k==3:
            dual(f,shot,(16,18),('흰 별','남색을 받친 별'),stamp,'같은 벽에서 별 끝을 찾아보세요.')
        else:
            dual(f,shot,(17,18) if k==4 else (15,16),('어두운 곳','밝은 곳'),fr if k<2 else 60,'테두리와 바탕 사이에 남는 밝기 차이를 보세요.')
    elif n==15:
        if k>=3:
            fr=54+dt//10%19
        dual(f,shot,(19,20),('주먹과 불꽃이 함께 멈춤','주먹만 멈춤'),fr,'히트 스톱  ·  60 fps에서 12프레임  =  0.2초' if k>=2 else '맞은 뒤 위로 튀는 불꽃을 따라가 보세요.')
        if k>=2:
            for j in range(12):
                x=617+58*j
                f.line(x,763,x+46,763,Y if fr>=57+j else GRID,9)
    elif n==16:
        hold(f,shot,k)
    elif n==17:
        dual(f,shot,(21,22),('낮은 방향','높은 방향'),fr,'이 실험의 발사 방향  ·  화살표가 가리킨 곳으로 날아갑니다.',WIDE)
    elif n==18:
        if k<=1:
            dual(f,shot,(10,5),('가린 눈','떨어진 별'),fr,'크기와 위치 중 어디부터 바꿀까요?')
        elif k==2:
            dual(f,shot,(5,12),('눈앞에 놓인 별','주먹 끝에 놓인 별'),min(60,46+dt//5),'주먹이 멈춘 자리를 기준으로 삼습니다.')
        else:
            stamp=32+dt%109
            if k==4:stamp=50+dt//4%70
            dual(f,shot,(12,14),('얼굴과 별을 함께','다음 공격 전에 정리'),stamp,'위치와 크기를 고른 뒤 연타로 확인하세요.')
    else:
        for j,(idx,fr,title,word) in enumerate([(6,60,'위치','주먹과 맞닿은 곳'),(18,60,'대비','밝은 곳에서도 또렷하게'),(14,76,'시간','다음 타격 직전에 비우기')]):
            x=376+584*j
            color=Y if j==k else WHITE
            f.text(x,222,title,42,color)
            f.pic(x-268,276,536,420,shot(idx,fr),(533,137,1568,948))
            f.text(x,775,word,34,color)
            if j==k:f.line(x-210,709,x+210,709,Y,6)
    return f.im
