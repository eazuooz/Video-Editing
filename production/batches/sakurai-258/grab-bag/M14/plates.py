from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from math import sin, cos
REFERENCE_SECONDS={f"{i:02}":17 if i!=49 else 10 for i in range(1,50)}
TITLES=["왜 저렇게 높이 날 수 있을까?","처음 모습을 다시 보면","처음 게임을 잡은 손","화면 뒤에 있던 도구","트윈 패미컴과 트랙볼","점 몇 개가 동작이 되기까지","그림이 먼저 움직이면","비트와 바이트를 같은 단위로","처음 목표와 실제 출시판","두 친구가 닮은 사정","두 명을 한 명 반의 용량으로","가시가 돌아가는 것처럼 보일 때","한쪽에 표시를 두고 뒤집기","다리는 셋, 머리는 둘","일부러 큰 상대를 둔 이유","조준을 그대로 두고 실험해 봅시다","작은 무늬로 큰 나무 만들기","다른 적과 나눠 쓴 눈","빈 곳에 하나 더 그리면 될까?","여덟 칸씩 떨어진 빈자리","첫 스테이지를 한 장으로 펼치면","바뀌는 것과 남는 것","글자 하나를 고를 때까지","배경에는 다른 제약이 있다","마지막 상대에게 자리를 양보하다","이제 그림이 움직일 차례","땅을 보고 떨어질까?","절벽만 옮겨 보면 보이는 차이","그림과 미리 짠 길을 맞추기","숫자를 넣는 데 쓰던 공","만들 때 든 시간과 플레이할 때의 차이","게임에 넣기 전에 정했던 것","기획서의 카메라 규칙","화면이 멈추면 경계가 생긴다","같은 타격, 다른 거리","같은 생각을 두 번 할 수 있을까","설명하지 않아도 받아들이는 세계","셋으로 늘어나고, 별에 올라타고","다음 장소를 알리는 방법","가면의 양쪽 끝을 보세요","세 모양 가운데 정답은?","같은 얼굴, 다른 상대","그림을 그린 크기도 영향을 줍니다","다음 기계를 기다리던 시간","화려한 효과가 나오기 전에","기술 이름에서 한 걸음 더","그림을 이어서 보는 이유","첫 기둥으로 돌아가서","화면 한 장에서 시작하기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def panel(f,x,y,word,c=WHITE,w=394,h=107,size=38):
    f.d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),13,outline=c,width=5)
    f.text(x,y,word,size,c)

# The samples are from two recordings with different palettes and padding.
CLIPS={
    1:((30.44,30.69,31.12,33.1,34.45),('첫 기둥','타이밍을 놓치면?','공중에서도 높이 조절','처음 하는 사람에게')),
    2:((19.9,21.46,24.0,24.28,24.28),('1992년  ·  게임보이','잠깐 머금기','별을 뱉는 순간','능력 복사는 후속작부터')),
    3:((20.12,21.3,22.4,23.5,24.6),('1990년 봄  ·  기획','첫 게임도 즐겁게','숙련하면 약 20분','회고 기준 세계 500만 장 돌파')),
    4:((2,3.1,4.2,5.4,6.6),('1992년  ·  발매','2017년  ·  25주년 공연','개발에 쓰인 도구','어떤 기계였을까?')),
    7:((10,11,12,13,14.71),('처음부터 움직여 보기','제목 화면도 직접','첫 도트에서 완성판까지','남은 공간은 얼마나?')),
    10:((22.7,23.3,25.2,25.2,25.2),('웨이들 디','잠시 뒤 큰 눈을 보세요','Waddle Doo  ·  둥근 oo','뒤쪽 그림을 나눠 쓴다면?')),
    12:((52.04,55.3,56.69,58.2,60.1),('가시를 보세요','서로 다른 그림이 몇 장일까?','같은 조각을 다시 쓰기','위아래와 좌우로 뒤집기')),
    14:((71.5,73.67,74.13,76.39,78.52),('폭탄을 던지는 중간 보스','다리 모양 3가지','머리 모양 2가지','더 큰 보스의 자리')),
    21:((17.1,17.6,18.2,18.55,18.7),('그린 그린','캐릭터 도트를 펼친 자료','자료 크기 256 × 256','세 가지 쓰임')),
    22:((26.25,27.46,28.8,29.72,30.36),('주인공','여러 곳에 공통','이 구간의 적','교체할 곳만 고르기')),
    24:((56,56.91,57.42,57.42,57.42),('당시 배경은 좌우 반전 제한','어디를 반복할까요?','위와 아래의 무늬','작은 그림으로 길게')),
    26:((39,40.63,42.52,44.2,46.1),('픽셀로 바로 그린 그림','발판 끝을 살펴보세요','바닥을 확인할까요?','다음은 이동 원리 실험')),
    31:((94.3,95.6,97.5,99.34,101.1),('숲에 나타난 적들','또 다른 사례  ·  캐피','줄어드는 지형 검사','만들 때와 실행할 때')),
    32:((99,102,104,107.1,109),('출시판의 이동','배경을 보세요','맞아 날아가면?','다음은 초기 기획안')),
    37:((27.3,27.8,28.52,29.6,30.2),('배경으로 시선을','뒤쪽의 둥근 기둥','무엇처럼 보이나요?','설명하지 않은 모양들')),
    48:((30.2,31.04,31.5,33.4,34.5),('첫 기둥','기둥을 낮출까요?','공중에서 다시 상승','더 오를 높이를 정하기')),
    49:((32.1,33.01,34.51),('쓸 그림과 움직일 길','함께 보고 시험하기'))
}

def play(f,n,k,u,grab):
    points,labels=CLIPS[n]
    bw=n in (2,12,26,32)
    source='puff' if bw else 'pillar'
    at=points[k]+(points[k+1]-points[k])*u
    crop=(0,0,1200,1080) if bw else (720,0,3120,2160)
    f.pic(134,180,768,691,grab(source,at),crop)
    f.text(1362,275,'성  ·  흑백 표시' if bw else '게임보이판  ·  컬러 표시',35,M)
    f.text(1362,427,labels[k],43,Y)
    if n in (1,48,49):
        for i in range(min(k+2,4)):
            a=1114+i*160
            y=726-([0,85,173,38][i])
            if i:f.line(a-160,726-[0,85,173][i-1],a,y,G)
            f.dot(a,y,Y if i==k+1 else G,16)
    elif n in (14,21,22):
        labels=['주인공','공통 그림','구간별'] if n!=14 else ['다리','머리']
        for i,word in enumerate(labels):
            x=1362+(i-(len(labels)-1)/2)*221
            if n==14:
                if k>i:
                    for j in range(3-i):f.dot(x-57+j*57,710,Y,16)
                    f.text(x,614,word,38,WHITE)
            else:
                if n==21 and k<3:continue
                panel(f,x,657,word,G if k==i else WHITE,191,99,35)
    elif n in (2,10,24,37):
        if n==10 and k>=2:
            f.dot(626,526,'#FBFCFB',63,True)
            f.text(1364,632,'한쪽 눈이 큰 웨이들 두',38,G)
        if n==24 and k>=2:
            for x,y,rx,ry in ((273,261,105,74),(564,616,77,31)):
                f.d.rounded_rectangle((x-rx,y-ry,x+rx,y+ry),10,outline=BG,width=12)
                f.d.rounded_rectangle((x-rx+3,y-ry+3,x+rx-3,y+ry-3),7,outline='#FFFFFF',width=5)
            f.text(1364,606,'구름  ·  풀',43,G)
        if n==2 and k==2:f.text(1362,627,'빨아들인 뒤 공격',40,G)
        if n==37 and k>=1:f.text(1362,636,'구름과 언덕 사이',38,G)
    elif n==3 and k==3:f.text(1362,684,'개발 기간  ·  1년 미만',38,G)
    elif n in (26,31,32) and k>=2:
        panel(f,1362,657,{26:'지형과 움직임',31:'실행 중 계산 줄이기',32:'계획과 출시 구분'}[n],G,560)

def photographs(f,n,k,grab):
    if n==15:
        f.pic(143,173,752,676,grab('power',0),(0,0,752,676))
        f.text(1370,320,'후속작  ·  패미컴판',40,M)
        f.text(1370,473,'큰 상대를 두는 이유',50,Y)
        if k>=1:f.arrow(1035,589,751,503,G)
        if k==3:f.text(1370,743,'빗나갈 여유',51,G)
    elif n==44:
        f.pic(322,221,276,498,grab('box',0),(0,0,276,498))
        f.text(460,788,'일본판 패키지',35,M)
        f.text(1259,288,'별의 커비 슈퍼 디럭스',51,Y)
        if k>=1:panel(f,1259,463,'슈퍼 패미컴용 게임',WHITE,601)
        if k>=2:f.arrow(1259,537,1259,622,G)
        if k>=3:panel(f,1259,706,'이전 도구로 먼저 크기 확인',G,674)
    else:
        f.pic(94,162,1280,720,grab('mask' if n==40 else 'duel',0),(0,0,1280,720))
        f.text(1623,319,'메타 나이트',43,WHITE)
        if n==40:
            if k>=1:
                f.arrow(1446,495,868,562,Y)
                f.text(1623,715,'눈 옆의 선',41,Y)
        else:
            f.text(1623,511,'함께 선 상대',39,Y)
            if k>=2:f.text(1623,671,'오목한 곡선',38,G)


def units(f,n,k,u):
    if n==5:
        for i,(x,tag) in enumerate([(407,'디스크'),(943,'트윈 패미컴'),(1480,'트랙볼')]):
            if (1,0,2)[i]>k:continue
            panel(f,x,408,tag,(WHITE,G,Y)[i],354,168)
        if k>=1:f.arrow(611,408,733,408,G)
        if k>=2:f.arrow(1282,408,1151,408,Y)
        if k==3:
            f.dot(1469,687,Y,79,True)
            f.line(1469,686,1469+round(65*sin(u*7)),686-round(65*cos(u*7)),Y,8)
            f.line(470,687,1122,687,M)
            f.dot(470+round(652*u),687,G,22)
            f.text(809,804,'커서 이동',40,G)
    elif n==6:
        x,y=202,225
        for j in range(12):
            for i in range(12):
                c=GRID
                if k>=1 and (3<=j<=7 and 2<=i<8):c=G
                if k>=2 and (3<=j<=7 and 8<=i<10):c=Y
                f.d.rectangle((x+49*i,y+49*j,x+49*i+45,y+49*j+45),fill=c)
        f.text(1317,310,('작동 원리 예시','왼쪽 조각','두 조각 합치기','함께 움직이기')[k],54,WHITE)
        if k>=2:
            a=1051+round(284*u) if k==3 else 1051
            f.d.rectangle((a,518,a+211,694),fill=G)
            f.d.rectangle((a+212,518,a+282,694),fill=Y)
    elif n==8:
        f.text(960,271,'목표 512킬로비트',52,Y)
        if k>=1:
            for i in range(8):
                x=515+127*i
                f.d.rounded_rectangle((x-46,392,x+46,489),9,outline=G,width=5)
                f.text(x,438,'1',41,G)
            f.text(960,579,'8비트  =  1바이트',43,WHITE)
        if k>=2:f.text(960,753,'512 ÷ 8'+('  =  64킬로바이트' if k==3 else ''),54,Y)
    elif n==9:
        for i in range(2):
            y=336+i*255
            f.text(353,y,('처음 목표','출시판')[i],43,WHITE)
            for a in range((1,4)[i]):
                l=556+234*a
                f.d.rectangle((l,y-61,l+209,y+61),fill=G if i==0 else Y)
            f.text(1613,y,('64KB','256KB')[i],47,WHITE)
        if k:f.text(960,796,'게임 팩 용량  ·  처음 목표의 4배',45,G)
    elif n==11:
        for j in range(2 if k else 1):
            y=356+j*258
            panel(f,437,y,'앞 '+str(j+1),(Y,R)[j],246)
            if k<2:panel(f,758,y,'뒤 '+str(j+1),G,246)
            else:f.arrow(598,y,934,485,G)
        if k>=2:panel(f,1094,485,'공통 뒤',G,287)
        f.text(1504,485,('두 조각','네 조각','세 조각','3 ÷ 2 = 1.5')[k],51,WHITE)
        if k>=2:f.text(960,797,'저장할 그림 4조각 → 3조각',41,Y)
    elif n in (13,17,18):
        if n==13:
            for j in range(3):
                if k<j:continue
                x=397+552*j
                f.d.rectangle((x-195,313,x+195,672),outline=M,width=5)
                a=x+(88 if j==2 and (k<3 or int(u*5)%2==0) else -88)
                y=394 if j==0 else 582
                f.line(a-54,y,a+54,y,Y,23)
                f.text(x,763,('시작','상하 반전','좌우 반전')[j],38,WHITE)
        elif n==17:
            f.text(430,323,'무늬 한 조각',46,Y)
            f.d.polygon([(301,472),(559,472),(301,620)],fill=G)
            if k>=1:
                f.arrow(677,515,881,515,Y)
                for i in range(3 if k>=2 else 1):
                    y=250+i*172
                    f.d.polygon([(1000,y+79),(1430,y+79),(1000,y)],fill=G)
                    f.d.polygon([(1000,y+89),(1430,y+89),(1000,y+168)],fill=G)
            if k==3:f.text(1232,818,'같은 묶음 3회  ·  원리 예시',39,Y)
        else:
            f.text(447,291,'몸통 조각',46,G)
            for i in range(4 if k else 1):
                x=295+(i%2)*157;y=412+(i//2)*157
                f.d.polygon([(x,y),(x+145,y+145),(x+145*(i%2),y+145*(1-i%2))],fill=G)
            if k>=2:
                panel(f,956,532,'눈 한 조각',Y,300)
                for x,y,label in ((1494,343,'크랙코'),(1494,679,'크랙코 주니어')):
                    f.arrow(1112,532,x-222,y,Y)
                    panel(f,x,y,label,WHITE)
    elif n==19:
        for i in range(2):
            x=616+688*i
            f.text(x,250,('정사각형','캐릭터 조각')[i],43,WHITE)
            if i and k<2:continue
            for a in range(8):
                for b in range(16 if i else 8):
                    l=x-108+a*27;t=(323 if i else 431)+27*b
                    f.d.rectangle((l,t,l+23,t+23),fill=G if i else Y)
            f.text(x,814,('8 × 8','8 × 16')[i],44,G if i else Y)
    elif n==20:
        for j in range(2):
            x=296+j*708
            f.text(x+290,247,('따로 남은 두 칸','붙어 있는 두 칸')[j],41,WHITE)
            empty=([1,6],[1,5])[j]
            for i in range(12):
                a=x+143*(i%4);b=330+137*(i//4)
                f.d.rectangle((a,b,a+131,b+129),outline=(Y if i in empty else GRID),width=5,fill=BG if i in empty else GRID)
            if k>=2 and j:f.d.rounded_rectangle((x+155,342,x+262,584),8,fill=G)
            f.text(x+277,811,('8 × 8  두 칸','8 × 16  한 조각')[j],43,Y if not j else G)
    elif n==23:
        f.line(960,261,960,662,GRID,4)
        for sign,c in ((-1,G),(1,Y)):
            if sign==1 and k==1:continue
            f.line(960+219*sign,632,960+219*sign,308,c,42)
            f.line(960+219*sign,308,960,519,c,42)
        f.text(960,797,('맥시멈 토마토의 M','왼쪽 절반','거울처럼 뒤집기','배경에도 쓸 수 있을까?')[k],46,WHITE)
    else:
        for j in range(3):
            x=586+376*j
            f.d.rectangle((x-165,313,x+165,604),outline=M,width=5)
            if k<2:f.text(x,460,'그림 '+str(j+1),40,G)
        if k>=2:
            f.d.rectangle((410,306,1510,612),fill=BG,outline=Y,width=8)
            f.text(960,453,'디디디 대왕 한 명',57,Y)
        f.text(960,754,'쓸 수 있는 자리  ·  개념도',41,WHITE)

def tests(f,n,k,u):
    if n==16:
        for i in range(2):
            x=164+i*861
            h=(42,160)[i]
            f.line(x,389,x+663,389,GRID,3)
            f.d.rectangle((x+546,507-h,x+630,507+h),outline=(R,G)[i],width=8)
            distance=(664,522)[i]*min(1,max(0,(k-1-i+u)*1.47))
            f.dot(x+round(distance),389,Y,23)
            f.text(x+330,761,('같은 높이','같은 높이')[i] if k<i+1 else ('위로 지나감','표적에 닿음')[i],42,(R,G)[i])
    elif n==30:
        f.text(960,273,'16진수  ·  값 선택 예시',45,WHITE)
        step=8 if k<1 else (8+min(2,round(2*u)) if k==1 else (10 if k==2 else min(15,10+round(5*u))))
        for i,c in enumerate('0123456789ABCDEF'):
            x=232+i*97;f.text(x,487,c,48,G if i==step else M)
            if step==i:f.arrow(x,653,x,557,Y)
        f.text(960,774,'선택한 값  '+str(step)+'  (10진수)',46,Y)
    else:
        for j in (range(2) if n==28 else (0,)):
            x=147+872*j if n==28 else 583
            shift=105 if n==29 and k>=2 else 0
            if n==28:
                shift=round(105*min(1,u*1.8)) if k==0 else 105
            edge=x+407-shift
            path=edge if n!=28 or j==0 else x+407
            f.line(x,438,edge,438,G,10)
            f.line(edge,438,edge,687,G,10)
            f.line(edge,687,x+732,687,G,10)
            f.line(edge+5,590,x+732,590,'#72B9D5',6)
            f.text(x+646,639,'물',35,WHITE)
            if n==28:
                label=('발밑 확인','미리 정한 길')[j]
                # Hold both at the same instant while the left starts falling.
                motion=(.18*u, .18+.312*min(1,u*1.5),
                         .492+.33*max(0,(u-.2)/.8), .822+.178*u)[k]
            elif n==27:
                label='걷기 → 낙하 → 물속 이동'
                motion=min(1,(k+u)/2.9)
            else:
                label='배경과 경로 맞추기'
                motion=min(1,(k%2+u)/1.83)
            f.text(x+354,252,label,42,Y)
            if n==29 or n==28 and j:
                f.line(x+38,399,path+28,399,M,4)
                f.line(path+28,399,path+28,646,M,4)
                f.line(path+28,646,path+172,646,M,4)
            drop=(path-x-10)/794
            a=round(min(x+38+motion*794,path+28)+min(144,max(0,motion-drop-.23)*515))
            b=399+round(247*min(1,max(0,(motion-drop)/.23)))
            f.dot(a,b,Y,21)
        if n==28 and (k==1 and u>.6 or k==2 and u<.2):
            f.text(960,797,'같은 순간  ·  왼쪽은 낙하, 오른쪽은 허공',41,WHITE)
        elif n==28 and k>=2:
            f.text(960,797,'오른쪽은 원래 절벽 위치에서 하강',41,WHITE)
        if n==29:f.text(960,790,'절벽을 옮길 때 이동 경로도 함께 수정',42,WHITE)

def cameras(f,n,k,u):
    if n==36:
        panel(f,502,477,'1990년  ·  초기 기획',G,568)
        if k>=1:
            for x in range(815,1135,53):f.line(x,477,x+22,477,M,6)
            panel(f,1418,477,'훗날 대난투',Y,480)
        if k>=2:f.text(960,714,'회고  ·  예전 구상을 잊고 있었다',43,WHITE)
        return
    f.d.rectangle((314,264,1606,720),outline=M,width=7)
    f.text(960,212,'초기 기획서의 구상  ·  설명용 예시',37,Y)
    if n==35:
        amt=min(1,(k+u)*.84)
        for j,label in enumerate(('체력 조건 A','체력 조건 B')):
            y=403+j*193
            f.text(510,y,label,37,WHITE)
            end=822+round((392+442*j)*amt)
            f.line(822,y,end,y,GRID,9)
            f.dot(end,y,(G,Y)[j],28)
        f.text(958,806,'같은 출발점과 타격  ·  다른 도착점',44,G)
    else:
        if n==33:
            v=min(1,u*1.45)
            d=0 if k<2 else min(1,u*2) if k==2 else 1-v*v*(3-2*v)
            px=960+round(440*d)
            offset=round(174*min(1,max(0,k+u-1)))+round(440*(1-d) if k==3 else 0)
            label=('주인공은 노란 점','가운데에 두고 이동','피격 중 카메라 정지','다시 중앙으로')[k]
        else:
            px=960+round(770*min(1,(k+u)/1.78))
            offset=174
            label=('더 강한 타격','카메라는 제자리','화면 밖  ·  목숨 하나 감소','날아가는 거리는?')[k]
        for x in range(385-offset,1742,158):
            if 337<x<1581:f.line(x,619,x,679,G,9)
        f.line(321,615,1599,615,GRID,7)
        if px>960:f.line(960,478,px,478,M,5)
        f.dot(px,478,Y if px<1606 else R,28)
        f.text(960,803,label,48,WHITE)

def finale(f,n,k,u):
    if n in (41,43):
        for i,label in enumerate(('각진 끝','좁아지는 끝','오목한 끝')):
            x=432+526*i
            f.line(x-149,429,x+154,337,Y,10)
            if i==2:
                pts=[(x+154-83*4*a*(1-a),337+a*248) for a in (j/40 for j in range(41))]
                f.d.line(pts,fill=Y,width=10,joint='curve')
            elif not i:f.line(x+154,337,x+154,585,Y,10)
            f.line(x-149,642,x+154,337 if i==1 else 585,Y,10)
            f.text(x,729,label,38,G if (n==43 and ((k==1 and i==1) or (k==2 and i==0))) or n==41 and k==3 else WHITE)
        f.text(960,826,('세 모양 모두 사용' if k==3 else '끝부분 모양만 따서 비교') if n==41 else ('작은 도트' if k<=1 else '삽화와 이후 작품'),38,G)
    elif n==38:
        for i,title in enumerate(('구간 완료','다음 장소')):
            x=535+836*i
            if i and not k:continue
            f.text(x,304,title,51,G)
            if i==0:
                for j in range(3):f.dot(x+130*(j-1),523+round(28*sin(6.28*u+j)),Y,34)
            else:f.arrow(x-194,596,x+169,437,Y,9)
            f.text(x,713,('셋이 되어 춤추기','워프스타로 이동')[i],42,WHITE)
    elif n==39:
        for i,label in enumerate(('고래의 물기둥','글자가 이동','성 전체가 상승')):
            x=434+526*i
            if i>k:continue
            panel(f,x,309,label,G)
            amt=1 if k>i else min(1,u*1.5)
            f.arrow(x-171,704,x-171,464,M)
            panel(f,x,round(682-195*amt),('하늘로','다음 장면','엔딩')[i],Y,253,94)
        if k==3:f.text(960,807,'전환 자체가 사건',45,WHITE)
    elif n==45:
        f.text(960,282,'빔  ·  기술을 구상한 순서',46,Y)
        for i,word in enumerate(('방향','자세','효과')):
            x=436+524*i
            if i>k:continue
            panel(f,x,483,word,WHITE if i==2 else G)
            if i:f.arrow(x-310,483,x-210,483,G,6)
        if k==3:f.text(960,717,'요요  ·  올라타서 회전하는 동작도 미리 확인',41,WHITE)
    elif n==46:
        f.text(960,266,'파이터',59,Y)
        for j,word in enumerate(('연속 주먹','다리 걸기','돌려차기','던지기')):
            if k<1 or j==3 and k<2:continue
            panel(f,312+432*j,498,word,G,351)
        if k==3:f.text(960,765,'한 가지 능력 안에서도 동작은 여러 가지',44,WHITE)
    else:
        f.text(960,292,'파이널 커터  ·  흐름을 확인하는 예',46,WHITE)
        for i,label in enumerate(('시작','연결','마무리')):
            x=434+526*i
            f.dot(x,515,G if i<=k else GRID,34)
            f.text(x,653,label,44,WHITE)
            if i>0:f.arrow(x-465,515,x-62,515,Y if i<=k else GRID)
        if k>=2:f.dot(434+round(1052*u),515,Y,17)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==49 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='원리 도식'
    if n in CLIPS:tag='별의 커비  ·  게임보이'
    if n in (15,40,42,44):tag='닌텐도  ·  공식 자료'
    if n in (33,34,35,36):tag='초기 기획  ·  개념도'
    f=Frame(TITLES[n-1],tag)
    if n in CLIPS:play(f,n,k,u,grab)
    elif n in (15,40,42,44):photographs(f,n,k,grab)
    elif n==16 or 27<=n<=30:tests(f,n,k,u)
    elif 33<=n<=36:cameras(f,n,k,u)
    elif n>=38:finale(f,n,k,u)
    else:units(f,n,k,u)
    return f.im
