"""Keep the 3D race and the live score separate. A beat is 30 frames."""
from grid032 import points, sample, caption, Image, ImageDraw, white, gold, mint, navy, pink
from functools import lru_cache
from score037 import slots

slate='#253c56'
quiet='#afc0d4'
violet='#c9b2ff'
@lru_cache(280)
def panel(i,tick,layers):
    im=Image.new('RGB',(902,302),navy)
    d=ImageDraw.Draw(im)
    def text(x,y,s,col=white,size=40,width=868):
        caption(d,x,y,s,col,size,width,False)
    def bar(box,col):
        d.rounded_rectangle(box,13,fill=col)
    if i<12:
        for j,(name,ink) in enumerate([('멜로디',mint),('낮은 소리',gold),('북소리',pink)]):
            top=9+97*j
            on=layers>j
            bar((9,top,248,top+85),ink if on else slate)
            text(128,top+41,name,navy if on else quiet,39,221)
            for k in range(4):
                left=266+157*k
                bar((left,top,left+144,top+85),slate)
                if not on:continue
                now=tick>=0 and tick//30%4==k
                color=ink if now else quiet
                if now:bar((left,top,left+144,top+85),'#39536d')
                for a,b,y in ([[(12,129,47)],[(9,63,18),(76,132,32)],[(9,63,41),(76,132,60)],[(12,129,47)]],
                              [[(12,129,y)] for y in [54,22,47,22]],
                              [[(14,39,y)] for y in [54,26,54,26]])[j][k]:
                    d.rounded_rectangle((left+a,top+y-6,left+b,top+y+9),7,fill=color)
        return im
    limit=180 if i>=28 else 60
    start=limit-60
    cut=i in (17,18)
    linked=i>=23
    bridge=start+120
    next_song=limit if cut else bridge+60 if linked else bridge
    demo=i in slots and tick>=0
    crossed=tick>=limit
    phase='다음 곡' if tick>=next_song else '연결' if linked and tick>=bridge else '주행'
    if i in (14,15,16):
        label={14:'도착할 때 몇 박째일까요?',15:'한 마디에 네 박',16:'한 칸씩 따라가 보세요'}[i]
    elif tick<0:label='곧 시작합니다' if i in slots else '주행 음악'
    elif not demo:label={18:'세 번째 박부터 다음 곡',21:'네 박을 채운 뒤 다음 곡',22:'두 곡을 잇는 방법은?',25:'올라가는 네 음과 첫 화음',30:'도착이 늦으면 한 번 더',32:'박자를 채우고 다음 곡으로'}[i]
    elif phase=='연결':label='올라가는 네 음'
    elif phase=='다음 곡':label='바로 다음 곡' if cut else '다음 곡의 첫 화음'
    elif crossed:label='남은 두 박도 연주'
    else:label=('주행 한 번 더' if tick>=120 else '첫 마디') if i==29 else '주행 음악'
    text(451,47,label,gold,45)
    if phase=='연결':
        cursor=min(3,(tick-bridge)//15)
        for k in range(4):
            x=18+218*k;y=193-k*29
            bar((x,y,x+199,y+49),violet if k<=cursor else slate)
        text(451,271,'연결 구간',violet,37)
    else:
        beat=(tick%120)//30
        if tick<0:beat=-1
        if crossed:beat=min(3,(tick-start)//30)
        for k in range(4):
            x=18+218*k
            fill=slate
            if k<=beat:
                fill=gold if cut and k>=2 else mint
                if k!=beat:fill='#477a77' if fill==mint else '#96632d'
            bar((x,104,x+199,223),fill)
            text(x+99,161,str(k+1),navy if k==beat else white,55)
        if tick<0 or i==16:hint='한 마디' if i in (15,16) else '한 칸에 한 박'
        elif cut and crossed:hint='주행 두 박  +  다음 곡'
        elif crossed and phase=='주행':hint='도착 신호는 지금'
        elif not crossed:hint='주행 중'
        else:hint='네 박을 다 채웠어요'
        text(451,265,hint,white,37)
    return im

def grid(c,t,engine):
    shot,local,index=c['views'][t]
    assert t==local and c['shot']==shot
    row=points(engine['folder'],engine['trace'])[index]
    assert int(row['view'])==int(shot[1:])
    name=f'{index:05}.png'
    source=sample(engine['folder'],name,engine['hashes'][name])
    top=55 if shot=='D1' else 132
    im=Image.new('RGB',(902,902),navy)
    im.paste(source.crop((0,top,1080,top+718)).resize((902,600),Image.Resampling.LANCZOS))
    i=c['id'];tick=int(row['tick'])
    if int(row['passed']):
        caption(ImageDraw.Draw(im),451,46,'도착',gold,43)
    im.paste(panel(i,min(t,119) if i==16 else tick,int(row['layers'])),(0,600))
    return im
