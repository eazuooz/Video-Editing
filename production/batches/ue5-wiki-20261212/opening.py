"""UE5 6.1 timing study. Wiki reference shown only as an inset, never a publication master."""
from voice import HERE,BASE,plan
import numpy as np, soundfile as sf, subprocess as sp, json,math,sys,io
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
V=BASE/'review'; C=BASE/'captures'; W=BASE/'work'; F=60; SR=24000
bg='#0D1318';card='#172029'; ivory='#F4F7F5'; muted='#ADC0CC'; yellow='#FFD65D';mint='#69E6C0'; cool='#80CBFE'; ink='#101926'; red='#FF786E'
@lru_cache(None)
def font(n,b=True):
    return ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if b else 'malgun.ttf'),n)
def tx(im,xy,s,n,c=ivory,a='lm',b=True):
    d=ImageDraw.Draw(im); f=font(n,b); box=d.textbbox((0,0),s,font=f,anchor='lt')
    x,y=xy; x=int(x-box[2]*(.5 if a=='mm' else 1 if a=='rm' else 0));y=int(y-box[3]*.5)
    assert x>=0 and x+box[2]<=1920,(x,box,s)
    d.text((x,y),s,font=f,fill=c,anchor='lt')
def box(im,rect,c,r=10,br=None,w=1):
    ImageDraw.Draw(im).rounded_rectangle(rect,r,fill=c,outline=br,width=w)
def ln(im,ps,c,w):
    ImageDraw.Draw(im).line(ps,fill=c,width=w,joint='curve')
def circle(im,x,y,r,c,edge=None,w=1):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=w)
def ramp(t,a,b):
    q=max(0,min(1,(t-a)/(b-a)));return q*q*(3-2*q)
def header(i,title,source):
    im=Image.new('RGB',(1920,1080),bg)
    tx(im,(64,58),'얌얌코딩    /    UNREAL ENGINE 5     +     6.1',26,yellow)
    tx(im,(1856,58),source,25,muted,'rm')
    tx(im,(64,131),title,48)
    return im
def pill(im,x,y,t,color):
    box(im,(x,y,x+font(30).getlength(t)+46,y+60),'#19252D',8,color,2)
    tx(im,(x+23,y+28),t,30,color)
cuts=[
[(0,'왼쪽 위에 문구가 한 번 떴다가 사라지죠.','문구'),(2.48,'그런데 공은 계속 움직입니다.','계속'),(4.20,'왜 그럴까요?','')],
[(0,'안녕하세요, 얌얌코딩입니다.','얌얌코딩'),(1.78,'오늘은 레벨을 시작할 때','레벨'),(3.09,'딱 한 번 안내 문구를 띄워 볼게요.','한 번'),(5.75,'그다음엔 실행을 잠깐 멈춰서,','멈춰서'),(7.83,'글자가 화면에 나오기 직전에','직전'),(9,'무슨 일이 생기는지도 살펴보겠습니다.','')],
[(0,'엘리베이터가 도착하면','도착'),(1.46,'띵 하고 한 번 울리죠.','한 번'),(2.91,'문이 열려 있는 내내 울리면 곤란할 겁니다.','내내'),(5.73,'게임에서도 먼저,',''),(6.8,'딱 한 번 일어나는 순간과','순간'),(8.48,'매번 확인할 일을 구분해야 해요.','매번')],
[(0,'왼쪽은 레벨이 시작됐다는 신호고,','신호'),(2.25,'오른쪽은 글자를 띄우는 명령입니다.','명령'),(4.58,'이런 블록 하나를 노드라고 해요.','노드'),(6.47,'블루프린트에서는 노드를 선으로 연결해서','연결'),(9.05,'실행 순서를 정합니다.','실행 순서')]]
def sub(im,i,t):
    _,s,h=next(x for x in reversed(cuts[i]) if t>=x[0])
    d=ImageDraw.Draw(im); ff=font(48); w=round(ff.getlength(s))
    assert w<1570
    x=960-w//2
    box(im,(x-8,942,x+w+36,1026),'#073C32',0)
    box(im,(x-22,928,x+w+22,1012),'white',0,'#161B18',3)
    tx(im,(x,968),s,48,'#080b09')
    if h:
        a=s.index(h); offset=round(ff.getlength(s[:a])); z=round(ff.getlength(s[:a+len(h)]))
        d.rectangle((x+offset-1,936,x+z+1,1004),fill='white')
        tx(im,(x+offset,968),h,48,'#09624F')
def prepare_audio():
    allx=[];timing=[];measure=[]
    for i,(s,p) in enumerate(plan('6.1')[:4]):
        x,sr=sf.read(p,dtype='float32'); assert sr==SR
        levels=20*np.log10(np.std(x[:len(x)//960*960].reshape(-1,960),axis=1)+1e-7)
        act=levels[levels>max(-50,np.percentile(levels,90)-26)]
        db=np.median(act);gain=float(np.clip(-22-db,-12,12))
        x=x*10**(gain/20);x[:144]*=np.linspace(0,1,144);x[-144:]*=np.linspace(1,0,144)
        lead=2400 if i==0 else 0
        frames=math.ceil((len(x)+lead+(5760 if i!=3 else 10560))/400)
        allx.append(np.pad(x,(lead,frames*400-len(x)-lead)))
        timing.append((frames,len(x)/sr,lead/sr));measure.append(dict(scene=i+1,activeMedian=float(db),gainDb=gain,src=p.name,frames=frames))
    wav=np.concatenate(allx);sf.write(W/'op.wav',wav,SR,subtype='FLOAT')
    (W/'op-levels.json').write_text(json.dumps(measure,indent=2))
    sp.run(['ffmpeg','-loglevel','error','-y','-i',W/'op.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',W/'op-master.wav'],check=True)
    return timing
heads=[header(1,'문구가 사라지면 게임도 멈출까?','실습 비교   /   UE 5.8  ·  C++ 재현'),
       header(2,'한 번만 실행되는 안내 문구 만들기','Level Blueprint   /   레벨 블루프린트'),
       header(3,'도착한 순간과 문이 열려 있는 동안','Event   /   이벤트'),
       header(4,'흰 선을 따라가면 실행 순서가 보입니다','Blueprint   /   블루프린트')]
@lru_cache(6)
def snap(n):
    return Image.open(C/('6.1-%02d.png'%n)).convert('RGB')
def openframe(im,t,clip):
    im.paste(clip,(64,182));box(im,(1378,182,1856,902),card,15)
    tx(im,(1410,240),'왼쪽 위 확대',31,yellow)
    patch=clip.crop((30,84,202,118)).resize((430,85),Image.Resampling.LANCZOS)
    im.paste(patch,(1402,301))
    box(im,(94,266,266,300),None,4,yellow,3)
    tx(im,(1410,464),'문구 표시 시간',26,muted)
    ln(im,[(1410,534),(1820,534)],'#364654',9)
    q=min(1,t/1.9);x=1412+int(405*q)
    ln(im,[(1410,534),(x,534)],yellow,9);circle(im,x,534,11,yellow)
    tx(im,(1410,579),'0초',25,muted);tx(im,(1820,579),'2초',25,yellow,'rm')
    tx(im,(1410,684),'표시 중' if t<1.9 else '표시 종료',43,yellow)
    tx(im,(1410,753),'구는 계속 이동' if t>=2 else '구의 움직임도 보세요',32,mint)
    tx(im,(1410,850),'6.2 이동 실습과 비교',24,muted)
def lab(im,t):
    x=74;y=267
    a=snap(19 if t<5.79 else 34)
    im.paste(a.resize((a.width*2,a.height*2),Image.Resampling.LANCZOS),(x,y))
    tx(im,(1515,321),'01',30,yellow)
    tx(im,(1515,396),'문구 띄우기',40,yellow if t<5.79 else ivory)
    tx(im,(1515,457),'레벨 시작 시 한 번',28,muted)
    ln(im,[(1515,523),(1835,523)],'#364654',3)
    tx(im,(1515,594),'02',30,mint)
    tx(im,(1515,666),'실행 멈추기',40,mint if t>=5.79 else ivory)
    tx(im,(1515,731),'출력 직전 확인',28,muted)
    if t<5.79:
        xx=x+360+int(358*ramp(t,1.75,3.18));ln(im,[(x+360,y+176),(xx,y+176)],yellow,6);circle(im,xx,y+176,13,yellow,ink,3)
        if t>=3.18:pill(im,756,711,'Print String  ·  문구 출력',yellow)
    else:
        circle(im,x+706,y+100,50+int(math.sin(t*5)*3),None,mint,5)
        pill(im,713,710,'Breakpoint  ·  중단점',mint)
def elevator(im,t):
    box(im,(78,192,790,862),'#1A2732',18)
    box(im,(204,302,665,830),'#435261',8);box(im,(229,328,640,830),'#13232A',2)
    door=int(183*ramp(t,1.86,3.14));tx(im,(435,257),'1  F' if t<.86 else '2  F',43,yellow,'mm')
    for i in range(4):
        ln(im,[(249+119*i,820),(352+45*i,669)],'#385162',3)
    ln(im,[(230,668),(639,668)],'#497080',4)
    box(im,(230,329,432-door,830),'#8A9BA9',1);box(im,(436+door,329,640,830),'#748797',1)
    if 1.38<t<2.6:
        for n in range(3):
            r=int(21+(t-1.38)*44+n*22)
            ImageDraw.Draw(im).arc((510-r,253-r,510+r,253+r),-35,35,fill=yellow,width=5)
    tx(im,(904,255),'도착 알림',37,yellow)
    tx(im,(1800,255),'한 번',33,yellow,'rm')
    ln(im,[(905,401),(1798,401)],'#415360',6)
    if t>1.4:
        ln(im,[(1026,401),(1026,322)],yellow,6);circle(im,1026,322,11,yellow)
    tx(im,(904,493),'문이 열린 상태',37,mint)
    tx(im,(1800,493),'열려 있는 동안',33,mint,'rm')
    ln(im,[(905,624),(1798,624)],'#415360',6)
    if t>3.14:
        x=905+int(893*min(1,t/10.32));ln(im,[(1177,624),(x,624)],mint,11)
        for i in range(1177,x,48):ln(im,[(i,624),(i,576)],mint,4)
    x=905+int(893*min(1,t/10.32))
    for y in range(299,674,21):ln(im,[(x,y),(x,y+8)],ivory,2)
    if t>5.70:tx(im,(905,756),'시작은 한 번, 상태는 계속 확인합니다.',36)
def node(im,t):
    # Each pin and wire has a separate semantic role. Fill targets only when introduced.
    for x,y,w,c,label,lab,k in [(192,342,573,'#87352E','Event BeginPlay','레벨 시작',0),(1130,342,580,'#235B80','Print String','문구 출력',2.19)]:
        hot=t>=k
        box(im,(x,y,x+w,y+253),'#172331',18,'#617D85' if hot else '#27353E',3)
        box(im,(x+3,y+3,x+w-3,y+81),c if hot else '#23313B',15)
        tx(im,(x+34,y+41),label,40,ivory if hot else '#9AABB2')
        tx(im,(x+(94 if k else 34),y+154),lab,40,yellow if hot else muted)
        if t>4.58:
            tx(im,(x+w//2,y-59),'Node  ·  노드',31,mint,'mm')
    for x in (719,1166):
        ImageDraw.Draw(im).polygon([(x-9,478),(x+8,478),(x+22,495),(x+8,512),(x-9,512)],fill=ivory)
    if t>=6.47:
        end=738+int(419*ramp(t,6.47,8.75));ln(im,[(738,495),(end,495)],ivory,8);circle(im,end,495,14,yellow,ink,2)
        if t>8.45:
            tx(im,(945,677),'실행선',31,yellow,'mm');ln(im,[(945,635),(945,518)],yellow,4)
    if t>8.8:
        tx(im,(960,802),'시작 신호가 오면 안내 문구를 한 번 출력합니다.',36,ivory,'mm')
def make(i,t,clip=None):
    im=heads[i].copy()
    if i==0:openframe(im,t,clip)
    elif i==1:lab(im,t)
    elif i==2:elevator(im,t)
    else:node(im,t)
    sub(im,i,t);return im
if __name__ == '__main__':
    timeline=prepare_audio()
    clip=sp.Popen(['ffmpeg','-loglevel','error','-i',C/'6.1-24.mp4','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    if '--proof' in sys.argv:
        sheet=Image.new('RGB',(1280,1080))
        for h,(i,t) in enumerate([(0,0),(1,3.4),(1,6.5),(2,5.4),(3,1),(3,9.1)]):
            im=make(i,t,Image.frombytes('RGB',(1280,720),clip.stdout.read(1280*720*3)) if i==0 else None)
            sheet.paste(im.resize((640,360)),(640*(h%2),360*(h//2)))
        sheet.save(V/'sample-check.png');clip.communicate();sys.exit()
    tmp=W/'6.1-opening.partial.mp4'
    enc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','60','-i','-','-i',W/'op-master.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-threads','4','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],stdin=sp.PIPE)
    for i,(frames,length,lead) in enumerate(timeline):
        last=None
        for j in range(frames):
            if i==0 and j%2==0:last=Image.frombytes('RGB',(1280,720),clip.stdout.read(1280*720*3))
            im=make(i,max(0,j/F-lead),last)
            enc.stdin.write(im.tobytes())
        print(i,frames,flush=True)
        if i==0:clip.communicate()
    enc.stdin.close()
    if enc.wait():raise RuntimeError('Encoder failed')
    sp.run(['ffmpeg','-v','error','-xerror','-i',tmp,'-f','null','-'],check=True)
    tmp.replace(V/'6.1-opening.mp4')
