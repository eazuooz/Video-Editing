"""Re-cut each archive excerpt at the sentence and on-screen cue, keeping everything outside it."""
from plates import *
from spoken import scripts,LINES

def bag(reveal):
    pic=Image.new('RGB',(1920,1080),'#fffdfe');d=ImageDraw.Draw(pic)
    text(d,960,124,'가방을 사려면 얼마나 더 모아야 할까?',68)
    text(d,960,235,'스타듀밸리   /   설명용 비교',39,blue)
    for j,(lab,number) in enumerate([('가방 가격','2,000'),('지금 가진 돈','1,700'),('더 모을 돈','300' if reveal else '?')]):
        x=372+j*590
        color=blue if j==2 else ink
        if j<2:text(d,x+295,554,['−','='][j],92,'#97a2a6')
        d.line((x-195,388,x+195,388),fill=color,width=7)
        text(d,x,470,lab,48,color)
        text(d,x,600,number,104,color)
        text(d,x,721,'골드',44,color)
    if reveal:text(d,960,892,'무엇을 팔아 300골드를 채울까?',51,blue)
    return pic

def cold(visible):
    # Both halves use precisely the same instant. The gauges are explanatory overlays.
    still=snap('C10',306.9)
    crop=still.crop((280,249,1640,1014)).resize((844,475),Image.Resampling.LANCZOS)
    pic=Image.new('RGB',(1920,1080),paper);d=ImageDraw.Draw(pic)
    text(d,78,96,'같은 추위, 다른 단서',63,ink,anchor='lm')
    text(d,1840,103,'야생의 숨결   /   설명용 비교',33,blue,anchor='rm')
    for j,(label,foot) in enumerate([('체력만 보이면','무엇 때문에 줄었을까?'),('추위까지 보이면','따뜻한 옷을 찾아보자')]):
        x=76+926*j
        text(d,x,243,label,48,blue,anchor='lm')
        pic.paste(crop,(x,306))
        d.rectangle((x+21,325,x+368,404),fill=dark)
        text(d,x+50,362,'체력',31,paper,anchor='lm')
        for p in range(6):
            y=x+141+34*p
            d.rectangle((y,350,y+26,378),fill='#ff7663' if p<3 else '#665350')
        if j==1 and visible:
            d.rectangle((x+21,405,x+368,485),fill='#12314B')
            text(d,x+50,441,'기온',31,paper,anchor='lm')
            d.line((x+151,445,x+314,445),fill='#eaab75',width=14)
            d.line((x+151,445,x+244,445),fill='#6cd3ff',width=14)
            d.ellipse((x+151,427,x+187,463),fill='#32adf2',outline=paper,width=5)
            text(d,x+422,870,foot,44,blue)
        elif j==0:text(d,x+422,870,foot,44)
    return pic
def gesture():
    pic=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(pic)
    d.rectangle((1250,81,1900,145),fill='#070c0a')
    text(d,1861,114,'Half-Life: Alyx',30,paper,anchor='rm',weight=500)
    d.rectangle((42,163,1045,232),fill='#070c0a')
    text(d,55,196,'가까이에서 본 그립',39,mint,anchor='lm')
    still=snap('G15',2.85).crop((285,105,1644,860))
    pic.paste(still.resize((980,554),Image.Resampling.LANCZOS),(55,243))
    return pic

def traps():
    image=Image.new('RGB',(1920,886),paper);d=ImageDraw.Draw(image)
    text(d,93,92,'함정을 옮기면 어느 길을 직접 지켜야 할까?',62,anchor='lm')
    text(d,96,198,'같은 통로의 두 설치 위치',39,blue,anchor='lm')
    for j,(t,label) in enumerate([(531.05,'벽면 패널'),(533.41,'바닥 장치')]):
        frame=snap('C19',t).crop((80,85,1200,607)).resize((830,387),Image.Resampling.LANCZOS)
        x=90+904*j
        image.paste(frame,(x,300))
        text(d,x+415,770,label,48,blue)
    return image

def render(k):
    changed=scripts(k)
    page=Paint(k);prefix='[0:v]setsar=1'
    m=STAGE/(k+'-mix.wav')
    assert m.is_file()
    page.inputs.append(m)
    if k in ('C08','C19'):
        prefix='[0:v]scale=1920:1080:flags=lanczos,fps=60,setsar=1'
    if k in ('C03','C10'):
        if k=='C03':
            page.add(bag(False),268.92,272.73);page.add(bag(True),272.73,276.12)
            notes(k,(268.92,'가방 가격과 가진 돈을 함께 놓고 남은 300골드를 직접 찾게 했다. 중복 설명을 걷어냈다.'))
        else:
            page.add(cold(False),316.59,321.8);page.add(cold(True),321.8,326.31)
            notes(k,(316.59,'첫 실패 뒤의 질문부터 들려준다. 같은 눈밭 장면에 체력과 기온 단서를 나누어 비교했다.'))
    else:
        if k=='C05':
            for j,(a,b,txt,_) in enumerate(LINES[k]):
                page.add(cap(txt,1040,174,976),[131.40,134.90,137.92][j],[134.90,137.92,140.71][j])
            notes(k,(131.44,'전투 거리와 배경색이 다음 동작을 읽는 데 미치는 효과를 한 번에 설명하고 가까운 팔로 시선을 이끌었다.'))
        elif k=='C08':
            for j,(a,b,txt,_) in enumerate(LINES[k]):
                page.add(cap(txt,1100,176,976),432.08 if not j else 435.91,435.91 if not j else 440.07)
            notes(k,(432.11,'길 선택, 나무 배달로 달라진 다리, 돌아오며 발견한 것을 실제 플레이 질문으로 바꿨다.'))
        elif k=='C11':
            for j,(a,b,txt,_) in enumerate(LINES[k]):
                page.add(cap(txt,1136,174,976),503.69 if not j else 507.31,507.31 if not j else 510.14)
            notes(k,(417.087,'실패한 판에서 칭찬할 작은 성과를 묻는 영문을 두 부분으로 나눴다.'),(503.74,'실제 방어 성공 표시가 언제 뜨고 다음 공격을 가리는지 짚었다.'))
        elif k=='C19':
            assert len(changed)==13
            stamps=[]
            for a,b,s in changed:stamps.append((a,b,s))
            for j,(_,_,txt,_) in enumerate(LINES[k]):
                stamps.append(([520.58,523.80,527.36,545.56][j],[523.80,527.36,529.51,549.79][j],txt))
            # One ASS pass replaces the tiny remnants in the burned-in subtitle strip.
            source=Path(rows[k]['ko']).with_name('captions.ko.ass')
            header=source.read_text(encoding='utf-8-sig').split('Dialogue:')[0]
            def when(t):return tc(t)[1:-1].replace(',','.')
            for a,b,txt in sorted(stamps):
                lines=wrap(txt,16).split('\n')
                def ass(layer,text):
                    return f'Dialogue: {layer},{when(a)},{when(b)},Default,,0,0,0,,{text}\n'
                header+=ass(0,r'{\an7\pos(533,903)\p1\bord0\shad0\1c&H323C07&}m 0 0 l 880 0 880 166 0 166')
                header+=ass(1,r'{\an7\pos(520,890)\p1\bord3\shad0\1c&HFFFFFF&\3c&H181B16&}m 0 0 l 880 0 880 166 0 166')
                for i,line in enumerate(lines):
                    header+=ass(2,r'{\an5\pos(960,'+str(int(972+(i-(len(lines)-1)/2)*62))+r')\bord0\shad0}'+line)
            sub=STAGE/'C19.ass';sub.write_text(header,encoding='utf-8-sig')
            prefix+=",ass=filename='"+sub.as_posix().replace(':',r'\:')+"'"
            page.add(traps(),520.6,529.51)
            notes(k,(21.2,'0.6초 미만의 한국어 자막 13개를 앞 문장에 붙이고 영어의 짧은 말끝도 정리했다.'),(58.48,'“보세요”까지 한 번에 읽게 했다.'),(520.64,'벽면과 바닥에 놓은 실제 두 장면을 비교하고 직접 지킬 길을 묻는다.'),(545.59,'배치의 효과를 다음 전투의 조준 방향과 연결했다.'),(558.65,'준비와 전투의 선택만 짧게 비교하도록 영문을 바꿨다.'))
        elif k in ('G05','G15'):
            starts=[2.04] if k=='G05' else [143.52,147.00,151.17,156.75]
            ends=starts[1:]+([5.76] if k=='G05' else [162.59])
            if k=='G15':
                page.add(gesture(),143.52,151.17)
                # Keep the selected grip illuminated while the voice refers to it.
                page.add(snap('G15',144).crop((1090,270,1830,693)),151.17,156.75,1090,270)
            for j,(_,_,txt,_) in enumerate(LINES[k]):
                page.add(cap(txt,1350,168,962,back=(0,855,1919,1079,dark)),starts[j],ends[j])
            if k=='G05':
                notes(k,(2.06,'차이가 주인공 이름이라는 점부터 밝히고 기타를 드는 동작과 연결했다.'),(76.28,'자세 크기 비교 직전의 영문 연결 표현을 줄였다.'))
            else:notes(k,(143.54,'병목을 잡은 손을 앞당겨 가까운 손과 미리 준비한 그립을 대조했다.'),(156.77,'작게 보이는 손에서 먼저 읽히는 정보를 설명했다.'))
    page.finish(prefix,'1:a:0')
if __name__=='__main__':
    for k in sys.argv[1:] or LINES:render(k)
