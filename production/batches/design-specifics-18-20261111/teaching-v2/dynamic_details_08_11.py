"""Two missing causal movements for locked DS08/DS11 narration.

One Python drawing thread plus one FFmpeg encoder thread; no GPU or speech work.
Write new assets and a separate audit manifest only. Blueprint binding is explicit.
"""
import argparse
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from config import paths, save, sha, load
from detail_plates_07_12 import (BG, PANEL, LINE, WHITE, GOLD, TEAL, CORAL,
                                MUTED, text, dot, arrow, dashed, actor, base,
                                box, font)

FPS=60
DURATION=9

def clamp(x):return min(1,max(0,x))
def smooth(x):
    x=clamp(x);return x*x*(3-2*x)

def ledge_state(t):
    setup=smooth((t-1.0)/1.5)
    progress=clamp((t-3.0)/4.0)
    # All geometric distances are unnumbered authored model units, not game data.
    near_distance=180;far_distance=180+150*setup;travel=400*progress
    return setup,progress,near_distance,far_distance,travel

def ledge_frame(t):
    im,d=base('시작 위치를 바꾸면 도착하는 단계도 바뀝니다',
              '같은 경계 · 같은 기술 진행 · 시작 위치만 변경')
    setup,p,near,far,travel=ledge_state(t)
    for x,label,distance,c in [(72,'가까운 시작',near,CORAL),
                              (1000,'멀어진 시작' if setup>.02 else '같은 시작 위치',far,TEAL)]:
        box(d,(x,325,x+848,810))
        text(d,(x+36,345),label,46,c)
        platform=x+43;edge=platform+570;limit=edge-28;ground=650
        start=limit-distance
        # Time/phase bar advances identically on both sides.
        tx=x+53;tw=710;phase_cut=.62
        d.rectangle((tx,430,tx+tw*phase_cut,450),fill=CORAL)
        d.rectangle((tx+tw*phase_cut,430,tx+tw,450),fill=TEAL)
        text(d,(tx,468),'전진',40,CORAL)
        text(d,(tx+tw*phase_cut+12,468),'마무리',40,TEAL)
        cursor=tx+tw*p
        d.polygon([(cursor,454),(cursor-12,474),(cursor+12,474)],fill=GOLD)
        d.rectangle((platform,ground,edge,ground+22),fill=LINE)
        dashed(d,(edge,520),(edge,714),GOLD)
        # Shared motion law, different starting position. Edge protection applies
        # only when the common action timeline has entered its ending phase.
        contact=distance/400
        crossed=p>=contact and t>=3
        permitted=contact<phase_cut
        xx=start+travel
        yy=ground
        if crossed and permitted:
            yy+=min(90,500*(p-contact)**2)
        elif crossed:xx=limit
        actor(d,xx,yy,c,.8)
        if t<3:
            dot(d,start,ground+58,7,c)
            arrow(d,(start,ground+58),(limit,ground+58),c,5)
            if x==1000 and setup>.02:
                old=limit-near
                d.ellipse((old-15,ground-107,old+15,ground-77),outline=MUTED,width=3)
                dashed(d,(old,ground-60),(start,ground-60),GOLD)
                arrow(d,(old,ground-60),(start,ground-60),GOLD,4)
        else:
            dot(d,start,ground+58,7,MUTED)
            if crossed:
                mark=tx+tw*contact
                d.line((mark,411,mark,462),fill=GOLD,width=4)
        if crossed:
            result='전진 중 도착 → 경계 밖으로' if permitted else '마무리에 도착 → 경계에서 멈춤'
        elif t<3:result='시작 위치 확인' if x==72 else '시작 위치만 뒤로 옮김'
        else:result='같은 기술이 진행 중'
        text(d,(x+424,770),result,40,c,'mm')
    if t<3:caption='오른쪽의 시작 위치만 뒤로 옮기고, 같은 기술을 동시에 시작합니다.'
    else:caption='같은 기술도 경계에 닿은 단계에 따라 이동을 허용하거나 멈출 수 있습니다.'
    text(d,(960,858),caption,42,MUTED,'mm')
    d.rectangle((0,920,1919,1079),fill=BG)
    return im

def magnitude(t):
    if t<1:return 0.0
    if t<3:return .3*smooth((t-1)/2)
    if t<4:return .3
    if t<6:return .3+.55*smooth((t-4)/2)
    return .85

def integrated_magnitude(t):
    # Closed-form integral of smoothstep, with the same motion law for all frames.
    def integral(u):u=clamp(u);return u**3-.5*u**4
    if t<=1:return 0
    first=.6*integral((t-1)/2)
    if t<=3:return first
    if t<=4:return .3+.3*(t-3)
    if t<=6:return .6+.3*(t-4)+1.1*integral((t-4)/2)
    return 1.75+.85*(t-6)

def stick_frame(t):
    im,d=base('방향은 그대로 · 기울기 크기만 바꾸기',
              '스틱을 천천히 더 기울이면, 같은 방향의 이동량이 커집니다.')
    a=magnitude(t)
    box(d,(72,325,920,810));box(d,(1000,325,1848,810))
    text(d,(110,345),'아날로그 스틱',46,TEAL)
    text(d,(1040,345),'기울기 크기와 이동',46,TEAL)
    cx,cy,r=440,575,160
    for rr in [r*.3,r*.6,r]:d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=LINE,width=4)
    vx,vy=1.0,0.0
    end=(cx+vx*r,cy+vy*r)
    dashed(d,(cx,cy),end,MUTED,3)
    if a>0:
        current=(cx+vx*r*a,cy+vy*r*a)
        arrow(d,(cx,cy),current,TEAL,9)
        dot(d,*current,20,TEAL)
    else:dot(d,cx,cy,20,TEAL)
    if t>=4:
        small=(cx+vx*r*.3,cy+vy*r*.3)
        d.ellipse((small[0]-12,small[1]-12,small[0]+12,small[1]+12),outline=GOLD,width=4)
    arrow(d,(690,510),(800,510),GOLD,6)
    text(d,(745,580),'방향은 같음',40,GOLD,'mm')
    text(d,(440,765),'중심에서 얼마나 멀어졌나',40,TEAL,'mm')
    d.rectangle((1100,435,1750,470),fill=LINE)
    if a>0:d.rectangle((1100,435,1100+650*a,470),fill=TEAL)
    text(d,(1100,490),'작게',40,MUTED);text(d,(1750,490),'크게',40,MUTED,'rt')
    d.line((1100,690,1750,690),fill=LINE,width=6)
    for tick in range(1,math.floor(t*2)+1):
        tt=tick*.5
        xx=1100+integrated_magnitude(tt)*140
        dot(d,xx,690,5,MUTED)
    xx=1100+integrated_magnitude(t)*140
    dot(d,xx,690,23,TEAL)
    if a>.03:arrow(d,(xx,635),(xx+75*a,635),TEAL,6)
    label='중심 · 이동 없음' if a<.03 else ('작은 기울기 · 천천히' if a<=.31 else '큰 기울기 · 더 빠르게')
    text(d,(1425,765),label,40,TEAL,'mm')
    text(d,(960,858),'방향 화살표는 진행 방향을, 중심에서 떨어진 거리는 기울기 크기를 나타냅니다.',42,MUTED,'mm')
    d.rectangle((0,920,1919,1079),fill=BG)
    return im

SPECS={
 'DS08':{'scene':'06','filename':'06-start-distance.mp4','render':ledge_frame,'samples':[0,1.8,2.8,4.0,4.9,6.4,7.4,8.8],
         'purpose':'같은 경계와 기술 진행에서 시작 위치만 옮겨 도착 단계와 결과가 달라짐을 보임',
         'limitations':['자체 경계 규칙 설명 모형. 특정 기술의 실제 프레임 길이·이동 거리·판정값을 재현한 영상이 아님.']},
 'DS11':{'scene':'02','filename':'02-stick-vector.mp4','render':stick_frame,'samples':[0,1.7,2.8,3.7,4.7,5.8,7.0,8.8],
         'purpose':'방향을 고정한 채 스틱 점을 중심에서 바깥으로 옮기고 기울기 크기에 연결된 이동량을 함께 보임',
         'limitations':['자체 아날로그 입력 모형. 실제 게임의 스틱 로그·민감도·속력·플릭 임계값을 측정한 화면이 아님.']},
}

def make(ep):
    source,work,_=paths(ep);spec=SPECS[ep];folder=work/'details';folder.mkdir(parents=True,exist_ok=True)
    target=folder/spec['filename'];narration_hash=sha(source/'narration.json')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','pipe:0',
         '-an','-filter_threads','1','-filter_complex_threads','1','-c:v','libx264',
         '-preset','veryfast','-crf','18','-threads','1','-pix_fmt','yuv420p',
         '-movflags','+faststart',str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for frame in range(DURATION*FPS):proc.stdin.write(spec['render'](frame/FPS).tobytes())
    finally:proc.stdin.close()
    assert proc.wait()==0,target
    # Decode the encoded video for inspection, not merely the input drawings.
    qa=folder/(target.stem+'-audit');qa.mkdir(exist_ok=True)
    decoded=[]
    for i,t in enumerate(spec['samples']):
        p=qa/f'{i:02}-{t:.1f}s.png'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1','-ss',str(t),'-i',str(target),'-frames:v','1','-filter_threads','1',str(p)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        decoded.append({'timeSeconds':t,'path':str(p),'sha256':sha(p)})
    for page in range(2):
        sheet=Image.new('RGB',(1920,1080),BG)
        for i,item in enumerate(decoded[page*4:page*4+4]):
            image=Image.open(item['path']).resize((960,540),Image.Resampling.LANCZOS)
            ImageDraw.Draw(image).text((36,480),f'{ep} / {item["timeSeconds"]:.1f}s encoded',font=font(28),fill=WHITE)
            sheet.paste(image,((i%2)*960,(i//2)*540))
        sheet.save(qa/f'contact-{page+1:02}.jpg',quality=92)
    raw=subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)],creationflags=subprocess.CREATE_NO_WINDOW)
    info=__import__('json').loads(raw);v=info['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'60/1')
    assert int(v['nb_frames'])==540
    subprocess.run(['ffmpeg','-v','error','-threads','1','-i',str(target),'-f','null','-'],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    save(qa/'manifest.json',{'episode':ep,'scene':spec['scene'],'stage':'encoded-dynamic-diagram-awaiting-visual-review',
         'path':str(target),'sha256':sha(target),'durationSeconds':DURATION,'fps':FPS,'frameCount':540,
         'width':1920,'height':1080,'purpose':spec['purpose'],'limitations':spec['limitations'],
         'narrationSha256':narration_hash,'decodedFrames':decoded,'fullDecodePassed':True,
         'visualReviewed':False,'finalEpisodeComposed':False,'humanReviewed':False,
         'resourcePolicy':'one Python drawing thread + one encoder thread; CPU only; no speech; D output'})
    assert sha(source/'narration.json')==narration_hash
    print(ep,target,'540 encoded frames; awaiting visual QA',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episodes',nargs='+',choices=SPECS)
    for episode in parser.parse_args().episodes:make(episode)
