"""Model railway notes. Only the phone guide gets annotations."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import score122 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, WHITE, GOLD, MINT, CORAL = '#091929','#f3fbff','#ffe068','#75f3da','#ff927d'


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    q = score.expected(row)
    v,i,k = row['view'],row['id'],row['index']
    def tr(ko,en):
        return ko if lang=='ko' else en
    if v<=2:
        return (tr('모형 철도  ·  선로를 따라가면','Model railway  ·  Follow the track') if v==1 else
                tr('필요한 구역부터 준비하기','Prepare the nearby sections first'),
                tr(f"지금 {q['zone']}  ·  다음은 "+('숲' if q['zone']=='A' else '마을'),
                   f"Now in {q['zone']}  ·  Next up is the "+('forest' if q['zone']=='A' else 'village')))
    if v==3:
        return (tr('예시  ·  숲에 들어갈 때 한 번 멈칫','Example  ·  A hitch at the woods'),
                tr('흰 선은 일정하게  ·  노란색은 기차','White is steady  ·  Yellow is the train'))
    if v<=9:
        top = {4:('예시  ·  1초에 60장','Example  ·  60 frames in a second'),
               5:('예시  ·  한 그루에 2 ms','Example  ·  2 ms per tree'),
               6:('예시  ·  매번 두 그루씩','Example  ·  Two trees per frame'),
               7:('예시  ·  첫 장에서 또 멈칫','Example  ·  A hitch on the first frame'),
               8:('예시  ·  나무의 모양을 준비하는 7 ms','Example  ·  7 ms to prepare the mesh'),
               9:('예시  ·  같은 7 ms를 앞당기면','Example  ·  Move the same 7 ms earlier')}[v]
        b,p,m,t = (q[n] for n in ('base','placed','mesh','total'))
        expr = f'{b}'+(f' + {p*2}' if p else '')+(f' + {m}' if m else '')+f' = {t} ms'
        if v==4:
            line=tr('한 장에 약 16.7 ms','About 16.7 ms per frame') if i<16 else tr('평소 쓰는 시간  12 ms','Usual work  12 ms')
        elif v==8:
            line=tr('나무의 삼각망','Tree mesh')+'    '+expr
        else:
            line=tr(f"나무 {q['trees']} / 6",f"Trees {q['trees']} / 6")+'     '+expr
        return tr(*top),line
    if v<=12:
        count = q['changes']
        active = tr('켜짐','on') if q['active'] else tr('꺼짐','off')
        return (tr('10 m 안에서 켜고  ·  12 m 밖에서 끄기','On at 10 m  ·  Off beyond 12 m') if v==12 else
                tr('10 m 안에서만 숲 켜기','Show the forest within 10 m'),
                tr(f"숲까지 {-q['front']} m    {active}    전환 {count}회",f"{-q['front']} m away    Forest {active}    Changes {count}"))
    if v<=14:
        created,reused=q['created'],q['reused']
        mode=tr('매번 만들기','New trees') if v==13 else tr('다시 쓰기','Reuse')
        return (tr(f'{k+1}번째 방문  ·  {mode}',f'Visit {k+1}  ·  {mode}'),
                tr(f'누적 생성 {created}    재사용 {reused}',f'Created {created}    Reused {reused}'))
    done,need=q['completed'],q['missing']
    if v==15:
        return (tr('운전석에서 본 선로','View from the cab') if i==56 else
                tr('모형 터널  ·  출구 가림막','Model tunnel  ·  Exit screen'),
                tr('위에서 본 선로  ·  마을 자리','Overhead view  ·  Village site'))
    speed='1×' if v==16 else '2×'
    if need:
        top=tr(f'출구  ·  {need}박자 부족',f'Exit  ·  {need} beats short')
    elif q['showNext']:
        top=tr('출구  ·  마을 전체 공개','Exit  ·  Entire village in view')
    else:
        top=tr('운전석  ·  속도 ','Cab  ·  Speed ')+speed
    beat=max(0,min(row['hidden'],k))
    early=max(0,min(row['early'],k+row['early']))
    label=tr(f'미리 {early}    ',f'Early {early}    ') if v==18 else ''
    return (top,label+tr(f"터널 {beat}/{row['hidden']}    마을 {done}/6",f"Inside {beat}/{row['hidden']}    Village {done}/6"))


def text(d,x,y,s,color=WHITE,size=36,room=845,chip=True):
    face = font(size)
    box = d.textbbox((x,y),s,font=face,anchor='mm')
    if box[2]-box[0]>room or min(box[0],box[1])<6 or max(box[2],box[3])>978:
        raise ValueError(('Clipped phone text',s,box))
    if chip:
        d.rounded_rectangle((box[0]-9,box[1]-6,box[2]+9,box[3]+6),8,fill=INK)
    d.text((x,y),s,font=face,anchor='mm',fill=color)


def panel(rgb,row,logs,lang='ko'):
    if rgb.size!=(1080,1080) or len(logs)!=2:
        raise ValueError('Wrong railway panels')
    v,k = row['view'],row['index']
    out = Image.new('RGB',(984,984),INK)
    d = ImageDraw.Draw(out)
    for j,head in enumerate(titles(row,lang)):
        log = logs[j]
        if (log['panel'],log['id'],log['tick'])!=(j,row['id'],row['tick']):
            raise ValueError('Wrong panel timing')
        y = 60+j*492
        out.paste(rgb.crop((0,j*540,1080,j*540+540)).resize((864,432),Image.Resampling.LANCZOS),(60,y))
        text(d,492,y-32,head,WHITE,36,845,False)
    def tr(ko,en):
        return ko if lang=='ko' else en
    def vertical(x,y1,y2,c):
        d.line((x,y1,x,y2),INK,width=9)
        d.line((x,y1,x,y2),c,width=4)
    q=logs[1]['state']
    if v!=8:
        nose,ref,center,near,far,ab,bc,exit_x,early = (60+.8*x for x in logs[1]['marks'])
    if v<=2:
        for x in (ab,bc):
            vertical(x,588,952,WHITE)
        for x,s in ((2*ab-center,'A'),(center,'B'),(2*bc-center,'C')):
            text(d,x,916,s,GOLD if s==q['zone'] else WHITE,40)
        text(d,492,598,tr('기차 앞','Nose')+f"   {q['front']:g} m",GOLD)
    elif v==3:
        vertical(ref,610,872,WHITE)
        text(d,492,925,tr('예시  ·  기준선과 차이 ','Example  ·  Lag ')+f"{q['lateMs']:.1f} ms",CORAL if q['lateMs'] else WHITE)
    elif v<=9:
        # One common 24 ms axis, so a late frame never changes the scale.
        d.rounded_rectangle((78,857,906,971),15,fill=INK)
        if v==4:
            for j in range(60):
                height=37 if j==0 else 22 if j%10==0 else 14
                d.rectangle((102+13*j,646-height,110+13*j,646),GOLD if j==0 else WHITE)
        bar=100
        for length,color in [(q['base'],'#65aff2')]+[(2,MINT)]*q['placed']+[(q['mesh'],GOLD)]:
            if length:
                end=bar+length*32.5
                d.rectangle((bar,920,end-4,952),color)
                bar=end
        deadline=100+32.5*1000/60
        vertical(deadline,911,962,WHITE)
        text(d,deadline,885,'16.7 ms',WHITE,33,180,False)
        if v in (6,7,9):
            prices=score.RUNS[row['mode']]
            for j,c in enumerate(prices):
                x=492+(j-(len(prices)-1)*.5)*182
                text(d,x,595,f"{c['ms']} ms",CORAL if c['late'] else MINT,33,151)
                if j==k:
                    d.line((x-60,624,x+60,624),WHITE,width=4)
        if q['late']:
            text(d,239,888,tr('시간 초과','Over budget'),CORAL,33,250)
    elif v<=12:
        vertical(near,622,908,MINT)
        text(d,near+34,598,'10 m',MINT,33)
        if v==12:
            vertical(far,622,908,CORAL)
            text(d,far-34,598,'12 m',CORAL,33)
        vertical(center,751,890,WHITE)
        d.line((nose,869,center,869),INK,width=10)
        d.line((nose,869,center,869),GOLD,width=5)
        text(d,(nose+center)/2,924,f"{-q['front']:g} m",GOLD)
        if v>=11:
            text(d,758,923,tr('전환 ','Changes ')+('6 → 2' if v==12 and k==7 else str(q['changes'])),MINT,33,262)
    elif v<=14:
        wait=q['stored']>0
        text(d,492,604,tr('대기 공간  ·  6개 보관','Storage  ·  6 retained') if wait else
             tr('나무 번호','Tree numbers'),GOLD if wait else MINT)
        d.rounded_rectangle((144,866,840,962),17,fill=INK,outline=GOLD if wait else MINT,width=5)
        for j,n in enumerate(q['ids']):
            text(d,222+j*108,913,str(n+1),GOLD if wait else MINT,40,82,False)
    else:
        if row['id']>=57:
            vertical(center,638,842,GOLD)
            vertical(exit_x,638,842,WHITE)
        if v>=16:
            for j in range(row['hidden']):
                x=center+j*(exit_x-center)/row['hidden']
                d.rectangle((x+2,614,x+(exit_x-center)/row['hidden']-2,640),GOLD if j<k else INK,outline=INK,width=3)
            if v==18 or (v==17 and q['missing']):
                vertical(early,679,854,MINT)
                text(d,201,602,tr('2박자 먼저','2 beats early'),MINT,32,240)
            for j in range(6):
                x=318+j*70
                color=MINT if j<q['completed'] else CORAL if q['missing'] else '#697783'
                d.rounded_rectangle((x-30,891,x+30,947),9,fill=color,outline=INK,width=4)
    if v<=3 or 10<=v<=12 or v>=15:
        d.polygon([(nose,752),(nose-16,723),(nose+16,723)],fill=GOLD,outline=INK,width=3)
    return out


def contact_sheet(images,cols=4):
    frames = list(images)
    if not frames or cols<1 or any(f.size!=(984,984) for f in frames):
        raise ValueError('Expected 984 px inserts')
    result = Image.new('RGB',(375*cols,375*((len(frames)+cols-1)//cols)),INK)
    for i,f in enumerate(frames):
        result.paste(f.resize((375,375),Image.Resampling.LANCZOS),(i%cols*375,i//cols*375))
    return result
