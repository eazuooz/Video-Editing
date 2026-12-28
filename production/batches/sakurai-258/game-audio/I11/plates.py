"""I11. The confirmation stays put while the environment changes."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [26,15,30,17,25,18,25,19,18,26,16,23,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={'01':480,'03':720,'05':480,'07':480,'10':480,'12':480}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["이 방에서 소리가 몇 개 들리나요?","싸우느라 못 듣고 지나친 소리","장작과 비와 바람을 따로 듣기","동시에 들리면 무엇을 남길까?","저장 버튼이 두 번 눌렸어요","크기를 어디까지 내릴까요?","아무것도 누르지 않는 순간","귀를 어디에 놓고 듣는가","창가로 가까이 다가가면","같은 창인데 더 가까워진 빗방울","영화에서 쓰는 듣기 연습","끝까지 남겨 둘 소리","버튼을 누를 때와 손을 뗄 때"]
SOURCES={1:(0,0),3:(12,69,0),5:(39,39),7:(51,51),10:(69,69),12:(39,39)}
CAPTIONS={1:('작게 들었을 때','같은 소리를 키웠을 때'),3:('장작','빗방울','바람'),
          5:('큰 환경음','작은 환경음'),7:('환경음 끄기','환경음 켜기'),
          10:('바람을 더 크게','빗소리를 더 크게'),12:('확인음만','확인음과 환경음')}


def audio_windows(scene):
    start=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('room',0,length/round(60*REFERENCE_SECONDS[scene]),start/60,(start+length)/60),)
        start+=length
    return ()


def room(f,n,t,k,grab):
    duration=len(SOURCES[n])*240
    live=t<duration
    if live:
        j,pos=divmod(t,240)
    else:
        j=min(k,len(SOURCES[n])-1)
        pos=max(0,t-duration-18)%240
    stamp=SOURCES[n][j]+pos/60
    img=grab('lofi',stamp)
    if live:
        f.pic(403,170,1114,627,img,FULL)
        label=('첫 번째','두 번째','세 번째')[j]
        if n==7 and not j:label='처음 4초는 소리를 껐어요'
        if n in (5,12):label+='   ·   저장 확인음 실험'
        f.text(960,841,label,36,(G,Y,WHITE)[j])
        return
    if n in (5,12):
        f.pic(448,156,1024,576,img,FULL)
        f.text(960,820,'저장 확인음  ·  두 번 모두 같은 위치와 같은 크기',37)
        for x in (353,1567):
            for q in (60,150):
                f.dot(x,310+q*2,Y,28,ring=not q<=pos<q+12)
        return
    if n==3:
        for i,mark in enumerate((12,69,0)):
            x=73+603*i
            f.pic(x,269,568,320,grab('lofi',mark+pos/60),FULL)
            f.text(x+284,674,CAPTIONS[n][i],41,G if k==i or k==3 else M)
            if k==i or k==3:f.line(x,606,x+568,606,G,8)
        f.text(960,826,'셋이 모여 방 하나를 채웁니다',35)
        return
    f.pic(403,173,1114,627,img,FULL)
    for i,label in enumerate(CAPTIONS[n]):
        f.text(608+i*704,847,label,34,(G,Y)[i])


def ears(f,k):
    f.text(960,195,'왼쪽 창문에서 오는 빗소리',38)
    for i,c in enumerate((G,Y)):
        x=520+i*888
        f.d.rectangle((x-330,270,x+330,655),outline=GRID,width=6)
        f.line(x-330,332,x-330,483,WHITE,14)
        f.dot(x,428,c,40)
        f.line(x-84,502,x+84,502,c,20)
        eye=(x,409) if not i else (x+124,572)
        f.dot(*eye,WHITE,18)
        f.arrow(eye[0],eye[1]-28,x-270,389,WHITE,6)
        f.text(x,737,'눈높이에서' if not i else '어깨 너머에서',40,c)
    f.text(960,834,'위에서 내려다본 방  ·  흰 점은 카메라 위치',32,M)


def choices(f,n,k):
    rows={4:[('창밖의 비','눈과 귀로 확인'),('저장 완료','귀로만 확인')],
          11:[('영화','대사가 멈출 때'),('게임','조작을 멈출 때')],
          13:[('조작할 때','신호가 잘 들릴까?'),('손을 뗄 때','장소가 계속 느껴질까?')]}[n]
    for i,(name,note) in enumerate(rows):
        x=537+846*i
        c=(G,Y)[i]
        f.text(x,307,name,48,c)
        f.line(x-312,464,x+313,464,c,6)
        f.text(x,611,note,41)
    if n==4 and k>=3:f.text(960,815,'둘이 겹친다면 무엇을 먼저 들려줄까요?',33,M)
    if n==11 and k>=1:f.text(960,815,'사이에 남은 작은 소리',35,M)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    lead=CUTS[scene]+18 if scene in CUTS else 0
    count=3 if n in (2,11,12) else 2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(span-lead)/count) for i in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  로파이 방' if n in (*SOURCES,6,9) else '얌얌코딩  ·  듣기 실험'
    if n==2:tag='대난투 얼티밋  ·  LongplayArchive'
    f=Frame(TITLES[n-1],tag)
    if n in SOURCES:room(f,n,t,k,grab)
    elif n in (2,6,9):
        if n==2:
            idx=t if t<270 else ((t-270)//2)%270
            image=grab('smash',47+idx/60)
            text='무대 바깥에는 어떤 소리가 있을까요?  ·  실황 원음 제외'
        else:
            stamp=69 if n==9 and k>=1 else 12
            image=grab('lofi',stamp+t%240/60)
            text='장작불 옆에서 창가로' if n==9 else '이어폰과 스피커에서 한 번씩 듣기'
        f.pic(409,165,1102,620,image,FULL)
        f.text(960,840,text,36)
    elif n==8:ears(f,k)
    else:choices(f,n,k)
    return f.im
