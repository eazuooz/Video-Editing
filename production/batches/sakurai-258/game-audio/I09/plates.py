"""I09. Show the very same hit under each sound. Plot PCM samples, including the frozen frames."""
from functools import lru_cache
from pathlib import Path
import importlib.util
import numpy as np
import soundfile as sf
from inventory import load
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

spec=importlib.util.spec_from_file_location('au09_hammer',Path(__file__).with_name('hammer.py'))
bank=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bank)
CUTS=bank.CUTS
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [23,17,19,23,17,18,24,24,20,18,24,18,24,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
TITLES=["어느 망치가 제때 맞았나요?","맞는 순간과 울림을 따로 보기","혼자 듣던 소리가 전투에 들어가면","소리를 늦게 튼 걸까요?","어택이 짧으면 손에 붙는 이유","첫 점은 어디서 출발할까요?","한 번만 들으면 더 멋진 소리","눈을 감고 몇 번인지 세어 보기","짧은 연타에서 지켜야 할 틈","강한 한 방은 화면도 잠깐 멈춰요","다시 움직일 때 귀에 남은 것은","멈춘 시간 안에 무엇을 담을까?","같은 소리라도 어디에 쓸까요?","맞은 순간부터 다음 행동까지"]
COMPARE={1:('긴 울림','또렷한 시작'),4:('천천히 커짐','빠르게 커짐'),
         7:('큰 잔향','작은 잔향'),11:('남은 쇳소리','빠르게 잦아듦')}


def audio_windows(scene):
    pos=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('hammer',0,length/round(60*REFERENCE_SECONDS[scene]),pos/60,(pos+length)/60),)
        pos+=length
    return ()


@lru_cache(6)
def pcm(sid):
    key=load(Path(__file__).with_name('source-review.json'))['media']['hammer']['file']
    [(_,_,_,x,y)]=audio_windows(sid)
    wave,sr=sf.read(key,start=round(x*48000),frames=round((y-x)*48000))
    assert sr==48000 and len(wave)==CUTS[sid]*800
    return wave[:,0].reshape(2,-1)


@lru_cache(32)
def shape(sid,j,start,span,width):
    pair=pcm(sid)[:,start:start+span]
    x=pair[j]/np.abs(pair).max()
    steps=np.linspace(0,len(x),width//3+1,dtype=int)[:-1]
    return list(zip(np.rint(89*np.minimum.reduceat(x,steps)).astype(int).tolist(),
                    np.rint(89*np.maximum.reduceat(x,steps)).astype(int).tolist()))


def wave(f,sid,j,left,y,start,span,width,c):
    f.line(left,y,left+width,y,GRID,3)
    for i,(lo,hi) in enumerate(shape(sid,j,start,span,width)):
        x=left+3*i
        f.line(x,y-hi,x,y-lo,c,3)


def forge(f,n,t,k,grab):
    sid=f'{n:02}'
    half=CUTS.get(sid,300)//2
    leading=CUTS.get(sid,0)
    live=t<leading
    pos=t%half if live else min(half-1,max(0,t-(leading+18 if leading else 0))//2%(half+16))
    held=min(bank.HOLD,max(0,pos-48)) if n in (10,11) else 0
    img=grab('quake',(36+pos-held)/60)
    if live:
        f.pic(408,165,1104,621,img,FULL)
        j=t//half
        f.text(960,842,('첫 번째','두 번째')[j]+'   ·   같은 망치',37,(G,Y)[j])
        return
    if n==10:
        f.pic(308,157,1024,576,img,FULL)
        f.text(1550,296,'히트 스톱',40,Y)
        f.text(1550,453,('접촉 전' if pos<48 else '정지' if pos<=58 else '움직임 재개'),39)
        f.text(1550,573,'추가한 시간',31,M)
        f.text(1550,657,f'{held} / 10 프레임',37,Y)
        f.text(960,833,'시연을 절반 속도로 보면 멈춘 구간이 더 잘 보입니다',36)
        return
    f.pic(68,227,928,522,img,FULL)
    for j in range(2):
        color=(G,Y)[j]
        y=357+299*j
        f.text(1102,y-131,COMPARE[n][j],37,color,'l')
        wave(f,sid,j,1102,y,40*800,64*800,696,color)
        xx=1102+round(696*(pos-40)/64)
        f.line(1189,y-89,1189,y+89,WHITE,2)
        if n==11:f.line(1298,y-89,1298,y+89,R,4)
        if 40<=pos<104:f.line(xx,y-96,xx,y+96,color,6)
    f.text(960,835,'절반 속도  ·  흰 기준선은 망치가 닿은 순간'+('  ·  빨간 선은 멈춤의 끝' if n==11 else ''),33)


def waveform(f,n,k):
    sid,start,span,labels={2:('01',43*800,80*800,('첫 번째','두 번째')),
        5:('04',48*800,9600,('천천히','빠르게')),
        6:('04',48*800,576,('처음 12밀리초','처음 12밀리초')),
        12:('11',48*800,32*800,('긴 쇳소리','짧은 쇳소리'))}[n]
    left=454
    if n==6:
        f.text(960,220,'두 번째 소리의 시작을 확대했습니다',39)
        samples=pcm(sid)[1,start:start+span]
        pts=[(244+round(1440*i/(len(samples)-1)),524-round(v))
             for i,v in enumerate(samples*(145/np.abs(samples).max()))]
        f.line(244,524,1684,524,GRID,4)
        f.d.line(pts,fill=Y,width=4,joint='curve')
        f.dot(244,524,WHITE,14,ring=True)
        f.text(244,682,'시작  ·  0',32)
        f.text(1684,682,'0.012초',32)
        f.text(960,811,'0에서 시작해 빠르게 힘이 붙습니다',36)
        return
    for j,c in enumerate((G,Y)):
        y=347+j*295
        f.text(237,y,labels[j],40,c)
        wave(f,sid,j,left,y,start,span,1280,c)
        if n==5 and k>=j+1:
            peak=np.argmax(np.abs(pcm(sid)[j,start:start+span]))
            xx=left+round(1280*peak/span)
            f.line(xx,y-97,xx,y+97,WHITE,4)
            f.text(xx+132,y-111,f'약 {peak/48000:.2f}초',31)
        if n==12:
            xx=left+400
            f.line(xx,y-94,xx,y+94,R,5)
    if n==12:
        f.text(654,202,'10프레임',32,R)
        f.text(1294,202,'동작 재개',32)
    f.text(960,831,{2:'같은 구간  ·  왼쪽에서 오른쪽으로 시간이 흐릅니다',
                    5:'망치가 닿고 0.2초 동안  ·  세로선은 가장 큰 진폭',
                    12:'빨간 선을 지날 때 얼마나 큰 소리가 남아 있나요?'}[n],35)


def count_hits(f,n,t,k):
    sid=f'{n:02}'
    end=CUTS[sid]
    half=end//2
    if t<end:
        j=t//half
        f.text(960,321,('첫 번째','두 번째')[j],50,(G,Y)[j])
        f.text(960,486,'몇 번인지 들어 보세요' if n==8 else '연타에 어울리는 소리를 골라 보세요',56)
        f.line(540,675,1380,675,GRID,8)
        f.line(540,675,540+5*(t%half),675,(G,Y)[j],8)
        return
    tick=(max(0,t-end-18)//3)%110
    for j,c in enumerate((G,Y)):
        y=375+j*290
        f.text(227,y,('첫 번째','두 번째')[j],38,c)
        wave(f,sid,j,410,y,0,110*800,1320,c)
        for mark in bank.RAPID:
            x=410+12*mark
            f.dot(x,y-112,WHITE if mark<=tick<mark+6 else c,17,ring=not mark<=tick<mark+6)
        f.line(410+12*tick,y-85,410+12*tick,y+85,WHITE,4)
    f.text(960,831,'다섯 번의 타격  ·  다음 소리가 시작되기 직전을 살펴보세요' if n==8
           else '위쪽은 짧은 잔향  ·  아래쪽은 긴 잔향',36)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    lead=CUTS[scene]+18 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(span-lead)/(2 if n==14 else 4)) for i in range(4)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  타격음 실험'
    if n in (3,9):tag='슈퍼 스매시브라더스 얼티밋'
    if n in (1,4,7,10,11):tag='얌얌코딩  ·  유니티 대장간'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,7,10,11):forge(f,n,t,k,grab)
    elif n in (2,5,6,12):waveform(f,n,k)
    elif n in (8,13):count_hits(f,n,t,k)
    elif n in (3,9):
        key,first,length=('smash',2820,270) if n==3 else ('peach',840,360)
        # Normal speed first. Slow down on the second pass.
        pos=t if t<length else ((t-length)//2)%length
        f.pic(410,165,1100,619,grab(key,(first+pos)/60),FULL)
        f.text(960,840,('기본 속도' if t<length else '절반 속도')+'   ·   '+
            ('다음 공격이 얼마나 빨리 들어오나요?' if n==3 else '공격 사이에 다른 동작이 끼어드는 순간을 보세요'),34)
    else:
        for j,(tag,note) in enumerate((('어택','닿은 순간'),('잔향','다음 타격'),('히트 스톱','동작이 돌아올 때'))):
            x=405+j*555
            f.text(x,304,tag,51,(G,Y,R)[j])
            f.dot(x,466,(G,Y,R)[j],24)
            if j<2:f.arrow(x+46,466,x+502,466,GRID,6)
            f.text(x,624,note,40)
    return f.im
