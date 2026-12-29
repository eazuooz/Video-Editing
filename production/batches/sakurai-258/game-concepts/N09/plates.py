from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=28 else 10 for i in range(1,29)}
TITLES=["대전의 점프로 여기까지 갈 수 있을까?","스물여섯 명으로 다시 출발할 뻔한 게임","같이 놀 때와 혼자 남았을 때","우리 집에서 가장 잘하던 사람","친구가 있는 쪽과 바로 붙는 쪽","한쪽에선 막고 한쪽에선 맞는다면","두 사람의 버튼을 한 칸에 모으면","차 한 대의 위치와 주먹 한 번의 차이","도쿄와 교토를 잇는 대전","모험에서 다음 날을 기다리게 하는 것","스티커를 한 장 더 붙일 자리","다리 공격을 얼마나 높일 수 있을까?","멀리서 작게 보이던 인물이 주인공으로","대전 하나에 모험 하나를 더 만드는 일","점프 높이가 같아도 떨어지는 자리","대전에서 멋진 점프가 모험에선 골칫거리","모두에게 같은 강한 무기를 준다면","한순간 등장해 판을 흔드는 손님","누구에게나 익숙한 한 곡을 고를 수 있을까?","목록에서 한 곡만 길게 밀어 보면","다른 회사의 주인공을 데려오는 법","빠른 대전을 보고 들어온 첫날","리모컨을 가로로 잡고 대전을 한다면","똑같이 끊겼는데 놓친 동작이 다르다","버튼을 누른 다음을 볼 여유","네 사람이 해보고 한 사람이 고친 것","친구들이 집에 돌아간 뒤","모드를 하나 더 만든다면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


STILLS = {int(n):v for n,v in {"1":["net5","story5"],"2":["fight1"],"3":["net1","maps5"],"4":["net4","online7"],"5":["net1","net2","online3"],"9":["online1","online6","online7"],"10":["maps5","story2","maps3"],"11":["st3","st4","st5"],"13":["net5","coop1","story3"],"17":["ball1","ball3","ball4"],"18":["assist2","assist4","assist5"],"19":["music2"],"20":["music1","music2"],"21":["sn1","so1"],"23":["remote1"],"26":["fight2","fight3"],"27":["net1","story5"]}.items()}
CAPTIONS = {
    1:['대전  ·  상대의 공격 피하기','모험  ·  다음 발판까지 닿기'],
    2:['발매된 X의 선택 화면'],
    3:['집에서 함께','혼자서 오래'],
    4:['친구들 사이의 승자','새 상대를 만나는 첫 판'],
    5:['두 갈래 입구','등록한 친구','임의의 상대'],
    9:['접속','상대 기다리기','대전 시작'],
    10:['다음 구역','길을 막은 적','스테이지 결과'],
    11:['남은 공간','두 장을 배치','빈칸 채우기'],
    13:['한 화면에 네 명','협력하는 두 명','이야기 속 역할'],
    17:['모두가 노리는 공','선수가 얻은 힘','각자의 비장의 무기'],
    18:['들어 올리기','도우미의 공격','시야를 가린 강아지'],
    19:['한 무대의 여러 곡'],
    20:['곡마다 다른 길이','길면 더 자주 들리는 곡'],
    21:['스네이크','소닉'],
    23:['오른쪽으로 달리는 모습'],
    26:['선수 고르기','상대를 골라 시험하기'],
    27:['같이 놀 때 맞출 속도','혼자 나아갈 거리']
}

def still(f,grab,key,x,y,w):
    src=grab(key,0)
    h=round(w*src.height/src.width)
    f.pic(round(x-w/2),round(y-h/2),w,h,src,(0,0,*src.size))

def archive(f,g,n,k,u):
    keys=STILLS[n]
    if len(keys)==1:
        still(f,g,keys[0],530,482,717)
        f.text(530,831,CAPTIONS[n][0],35,M)
        notes={
            2:['2005년  ·  신작 제안','독립한 감독에게 의뢰','거절할 경우의 구상','전작의 26명을 그대로'],
            19:['내가 먼저 떠올린 곡','처음 즐긴 시절의 차이','한 무대에 여러 곡','각자 다른 편곡'],
            23:['Wii 리모컨을 가로로','오른쪽 한 번  ·  걷기','빠르게 두 번  ·  달리기','두 입력 사이의 간격']
        }[n]
        for j,s in enumerate(notes):
            y=281+128*j
            if j<3:f.line(1040,y,1040,y+128,GRID,5)
            f.dot(1040,y,Y if j==k else G if j<k else GRID,15)
            if j<=k:f.text(1100,y,s,43,Y if j==k else WHITE,'l')
        return
    count=len(keys)
    step=906 if count==2 else 588
    w=735 if count==2 else 540
    active={1:[0,1,-1,-1],3:[-1,0,1,0],5:[0,1,2,-1],9:[0,1,2,-1],
            10:[0,1,1,2],11:[0,1,2,2],13:[0,1,2,-1],17:[0,0,1,2],
            18:[0,1,2,-1],20:[0,0,1,1],21:[-1,0,1,-1],27:[-1,0,1,-1]}.get(n,[0,1,1,-1])[k]
    for j,key in enumerate(keys):
        x=960+round((j-(count-1)/2)*step)
        color=G if active<0 else Y if j==active else M
        still(f,g,key,x,476 if count==2 else 486,w)
        y=792 if count==2 else 734
        f.line(x-w//2,y,x+w//2,y,color if active in (-1,j) else GRID,7)
        f.text(x,y+48,CAPTIONS[n][j],39,color)
    if count==3:
        f.text(960,205,{
            5:'당시 Wi-Fi 연결 메뉴',9:'당시의 접속 절차  ·  도쿄 ↔ 교토 시험은 별도 기록',
            10:'아공의 사자',11:'스티커는 붙이기 전에 자리를 바꿀 수 있습니다',
            13:'인물이 가까워지는 순간',17:'스매시볼과 비장의 무기',18:'어시스트 피규어'
        }[n],38,WHITE)
    if n==20:
        # Compare the short second bar against the longer first bar, on the right.
        y=445 if k in (0,3) else 354
        f.d.rectangle((1315,y-23,1737,y+24),outline=Y,width=7)
        f.arrow(1184,y,1298,y,Y,8)

def link(f,n,k,u):
    if n==8:
        for y,who in ((367,'먼 차의 위치'),(668,'맞을지 막을지')):
            f.text(230,y,who,40,WHITE)
            f.line(470,y,1710,y,GRID,8)
        f.text(1070,229,'이전 속도로 잠시 예상해 보는 경우',36,G)
        x=740+round(min(1,(k+u)/2)*700)
        f.line(480,367,740,367,G,11)
        for j in range(740,x,45):f.line(j,367,j+20,367,Y,7)
        f.dot(x,367,Y,25)
        if k>=2:
            f.arrow(588,668,1070,668,R)
            f.line(1120,581,1120,755,G,19)
            f.text(1120,528,'같은 순간에 닿은 공격과 방어',37,WHITE)
            f.text(1390,668,'결과 확인',40,G)
        return
    f.text(932,217,'두 사람이 누른 시점' if n==6 and k==0 else '같은 순간의 두 입력' if n==7 and k>=2 else '내 게임기에 도착한 입력',39,WHITE)
    for j,(label,event,c) in enumerate([('내 버튼','공격',R),('친구 버튼','방어',G)]):
        y=376+237*j
        f.text(240,y,label,43)
        f.line(445,y,1310,y,GRID,6)
        for x in [480,700,920,1140]:f.line(x,y-24,x,y+24,M,3)
        if n==6:
            x=920 if not j or k==0 else 920+round(220*min(1,k-1+u*2))
        else:
            x=1140 if j and k<2 else 920
        if j and x>920:
            f.dot(920,y,c,22,True)
            if x>=1100:
                f.arrow(959,y,x-35,y,c,5)
                f.text(1030,y-79,'도착 지연',36,Y)
        f.dot(x,y,c,21)
        f.text(x,y+69,event,39,c)
    f.line(920,277,920,342,M,3)
    f.line(920,483,920,573,M,3)
    if n==6:
        if k>1:f.text(1540,376,'내 화면  ·  적중',43,R)
        if k>2:f.text(1540,613,'친구 화면  ·  방어',43,G)
        f.note('입력을 기다리지 않고 판단한 예')
    else:
        if k>=2:
            for y in [376,613]:f.text(1540,y,'방어 성공',47,G)
        else:f.text(1540,495,'입력 대기',45,Y)
        f.note('두 입력을 같은 시점에 적용' if k>=2 else '친구의 입력이 도착할 때까지 판정 보류')

def flight(f,grab,n,t,k,starts):
    offset=0 if n==15 else 4
    # Full run, replay at half speed, then hold the two outcomes together.
    if t<240:
        i=t
    elif n==28:
        i=min(185,36+(t-240)//2)
    else:
        i=min(196,(t-240)//2)
    f.pic(365,167,1216,684,grab('jump',offset+i/60),FULL)
    for j in range(2):
        y=343+327*j
        c=Y if not j else G
        f.text(222,y,'5칸' if j and n==15 else '4칸',48,c)
        if n!=15:f.text(222,y+82,'회피' if not j else '건너기',35,M)
        if i>=156:
            ok=(j==1 if n==15 else j==0)
            f.text(1704,y,('착지' if n==15 else '회피') if ok else '추락',41,G if ok else R)
    if i>=156 and t>=240:
        if n==15:
            f.line(1348,275,1348,490,Y,4)
            f.arrow(1214,332,1342,332,Y,8)
            f.text(1279,274,'한 칸',37,Y)
        else:
            f.text(1715,480,'같은 점프',39,M)
    if t>=240:
        f.text(221,844,'결과' if i>=185 else '0.5배속',31,M)

def rhythm(f,n,k,u):
    if n==22:
        f.text(960,241,'붙어서 한 대 때리기',41,WHITE)
        for j,(s,d) in enumerate([('접근','얼마나 갈까?'),('정지','어디서 멈출까?'),('공격','언제 누를까?')]):
            x=394+574*j
            f.text(x,423,s,53,Y if j==min(k,2) else G)
            if k>=1:f.text(x,535,d,39,M)
            if j<2:f.arrow(x+166,423,x+386,423,M,6)
        f.line(194,708,1726,708,GRID,6)
        f.dot(241+round(648*min(1,(k+u)/2)),708,G,21)
        f.dot(932+round(721*max(0,(k+u-2)/2)),708,R,21)
        f.text(194,787,'처음 잡아 본 사람',36,G,'l')
        f.text(1726,787,'상대가 움직인 거리',36,R,'r')
        return
    f.text(960,213,'같은 시간',35,M)
    ax,bx=865,1275
    if n==25 or k>=2:
        for i in range(ax,bx-29,15):
            f.line(i,747,i+30,342,GRID,5)
        f.text(1070,296,'화면을 못 본 구간',38,Y)
    for y,label,dots in [(439,'빠른 연속 입력',range(470,1710,147)),
                         (672,'여유 있는 입력',[470,756,1042,1328,1614])]:
        f.text(234,y,label,39,WHITE)
        f.line(420,y,1665,y,M,4)
        hits=sum(ax<a<bx for a in dots)
        for a in dots:
            if n==24 and k==0 and a>445+1350*u:continue
            c=Y if (n==25 or k>=2) and ax<a<bx else G
            f.dot(a,y,c,19)
        if n==25 and (k>=1 or y==439):f.text(1751,y,str(hits)+'회',46,Y)
    f.note('점 하나가 버튼을 누른 순간입니다.' if n==24 else '입력은 이어져도 그 결과를 보기 어렵습니다.')

def custom(f,n,k,u):
    if n==12:
        f.dot(524,497,M,284,True)
        for j,(score,c) in enumerate([('+4',G),('+6',Y)]):
            if j>k:continue
            x=417+213*j
            f.dot(x,497,c,95,True)
            f.text(x,497,score,54,c)
        f.text(528,839,'다리 공격력',38,M)
        f.text(1334,333,'같은 능력 두 번',46,WHITE)
        f.text(1334,514,'+6' if k>=2 else '?',99,Y)
        if k>=2:f.text(1334,669,'더 강한 효과만 남습니다.',40,WHITE)
        if k==3:
            f.line(348,561,486,427,M,7)
            f.arrow(413,608,436,648,G,7)
            f.text(522,691,'다른 효과로 교체',36,G)
    elif n==14:
        f.text(345,480,'개발팀',56,G)
        for j,label in enumerate(['대전','모험']):
            y=331+298*j
            f.arrow(532,480,813,y,G,7)
            f.text(966,y,label,57,G)
        if k>=1:f.text(1430,629,'영상 연출은 별도',39,M)
        if k>=2:f.text(1430,331,'시리즈 첫 100명 돌파',42,Y)
        if k>=3:f.note('선수의 점프를 두 곳에서 그대로 쓸 수 있을까요?')


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==28 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (15,16,28):
        f=Frame(TITLES[n-1],'유니티  ·  설명용 거리')
        flight(f,grab,n,t,k,starts)
        return f.im
    f=Frame(TITLES[n-1],'대난투 X  ·  Smash Bros. DOJO!!' if n in STILLS else '해설용 모형' if n in (6,7,8,22,24,25) else '기획 자료')
    if n in STILLS:archive(f,grab,n,k,u)
    elif n in (6,7,8):link(f,n,k,u)
    elif n in (22,24,25):rhythm(f,n,k,u)
    else:custom(f,n,k,u)
    return f.im
