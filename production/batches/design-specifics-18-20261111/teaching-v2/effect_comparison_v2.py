"""DS01: controlled, synchronized impact-effects demonstration.

This original explanatory model is not captured gameplay or measured telemetry.
Logical contact occurs at frame 90 in every treatment. Only time presentation and
camera displacement vary; the single collision never restarts automatically.
"""
import argparse
from functools import lru_cache
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont
from config import ROOT, paths, save, load, sha

W, H, FPS, FRAMES = 1920, 1080, 60, 360
CONTACT, FREEZE, SLOW_RATE, SLOW_REAL = 1.5, .30, .35, 1.50
BG, PANEL, LINE = '#0a110d', '#142019', '#496056'
WHITE, GOLD, TEAL, CORAL, MUTED = '#f5f4ec', '#f2d786', '#79d2ca', '#f08a75', '#b7c9bf'
TREATMENTS = {
    'base': ('기본', 0, False, False, MUTED),
    'freeze': ('접촉 정지', FREEZE, False, False, TEAL),
    'shake': ('정지 + 흔들림', FREEZE, True, False, CORAL),
    'slow': ('정지 + 흔들림 + 슬로', FREEZE, True, True, GOLD),
}
SCENES = {
    '09': ('같은 충돌, 네 가지 표현', ['base', 'freeze', 'shake', 'slow'],
           '접촉은 동시에 일어납니다 · 그 뒤를 보여 주는 방식만 비교합니다'),
    '10': ('정지: 접촉한 위치를 남기기', ['base', 'freeze'],
           '탄과 기체가 만난 위치 → 잠깐 정지 → 폭발로 이어집니다'),
    '11': ('흔들림: 충격을 화면 전체로 전달하기', ['freeze', 'shake'],
           '접촉 위치와 정지 시간은 동일 · 화면만 흔들리고 빠르게 가라앉습니다'),
    '12': ('슬로모션: 접촉 뒤의 변화를 더 오래 보기', ['shake', 'slow'],
           '같은 접촉 정지 뒤 → 폭발과 파편이 퍼지는 속도를 비교합니다'),
}
_, WORK, _ = paths('DS01')
OUT = WORK / 'effect-comparison-v2'


@lru_cache(maxsize=24)
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', size)


def txt(d, text, xy, size=36, color=WHITE, anchor='lt'):
    bounds = d.textbbox(xy, text, font=font(size), anchor=anchor)
    assert bounds[0] >= 0 and bounds[1] >= 0 and bounds[2] <= W and bounds[3] <= 920, (text, bounds)
    d.text(xy, text, font=font(size), fill=color, anchor=anchor)


def progress(t, key):
    """Common source animation clock, re-timed only after shared contact."""
    _, pause, _, slow, _ = TREATMENTS[key]
    if t < CONTACT:
        return t - CONTACT
    elapsed = max(0., t - CONTACT - pause)
    if slow:
        return min(elapsed, SLOW_REAL) * SLOW_RATE + max(0., elapsed - SLOW_REAL)
    return elapsed


def shake_offset(t, key):
    if not TREATMENTS[key][2] or not CONTACT <= t < CONTACT + .8:
        return 0, 0
    age = t - CONTACT
    envelope = (1 - age / .8) ** 2
    # Translate the entire world layer; the collision coordinates never move.
    return round(30 * envelope * math.sin(age * 58)), round(18 * envelope * math.sin(age * 77 + .8))


def phase(t, key):
    p = progress(t, key)
    if t < CONTACT:
        return 'approach', '접근', MUTED
    if t < CONTACT + TREATMENTS[key][1]:
        return 'contact-hold', '접촉한 순간 정지', TEAL
    if p < 1.1:
        return 'explosion', '폭발 · 파편 확산' + ('  0.35배' if key == 'slow' and t < CONTACT + FREEZE + SLOW_REAL else ''), CORAL
    return 'resume', '충돌 연출 완료 · 이동 계속', MUTED


def ship(d, x, y):
    # A broad silhouette remains legible even in the four-panel comparison.
    d.polygon([(x-86,y),(x-18,y-42),(x+56,y-30),(x+89,y-67),
               (x+69,y-8),(x+91,y+11),(x+64,y+22),(x+84,y+67),
               (x+28,y+38),(x-18,y+42)], fill=TEAL, outline=WHITE, width=3)
    d.polygon([(x-53,y),(x-5,y-17),(x+29,y),(x-5,y+17)], fill='#203e40', outline=WHITE, width=2)
    d.line((x+4,y-26,x+57,y-20), fill=WHITE, width=5)
    d.line((x+4,y+26,x+57,y+20), fill=WHITE, width=5)
    d.line((x+68,y-9,x+95,y-9), fill=GOLD, width=7)
    d.line((x+68,y+10,x+95,y+10), fill=GOLD, width=7)


def world(width, height, t, key):
    pad = 28
    im = Image.new('RGB', (width+2*pad, height+2*pad), '#19251f')
    d = ImageDraw.Draw(im)
    p = progress(t, key)
    # Grid and beacon all share the same source clock, so freeze/slow are visible
    # in the environment as well as the fragments. Camera shake moves all of it.
    source_clock = CONTACT + p
    scroll = (source_clock * 42) % 86
    for x in range(-86, width + 114, 86):
        xx = x + pad - scroll
        d.line((xx,0,xx,height+56), fill='#2e4136', width=2)
    for y in range(0, height+56, 64):
        d.line((0,y,width+56,y), fill='#2e4136', width=2)
    for i in range(11):
        sx = ((i*137+47-source_clock*42) % (width+100)) + pad - 50
        sy = (i*53+21) % max(1,height-20) + pad
        d.ellipse((sx-3,sy-3,sx+3,sy+3), fill='#b7c9bf')
    x, y = round(width*.64)+pad, height//2+pad
    contact_x, start_x, radius = x-86, pad+76, 15
    # Logical center reaches contact_x-radius on frame 90 for every treatment.
    bullet_x = start_x + (contact_x-radius-start_x) * min(1.,t/CONTACT)
    hold_ship = t < CONTACT + TREATMENTS[key][1]
    if t < CONTACT or hold_ship:
        ship(d,x,y)
        d.line((bullet_x-66,y,bullet_x-18,y),fill=GOLD,width=9)
        d.ellipse((bullet_x-radius,y-radius,bullet_x+radius,y+radius),fill=GOLD,outline=WHITE,width=3)
    if t >= CONTACT:
        # A slim contact cross stays in world-space, not screen-space.
        # It is a labelled explanatory annotation, not a fabricated game effect.
        d.line((contact_x-12,y,contact_x+12,y), fill='#dbe9de', width=2)
        d.line((contact_x,y-12,contact_x,y+12), fill='#dbe9de', width=2)
    if t >= CONTACT and not hold_ship and p < 1.1:
        r = 13 + 116 * min(1., p/1.1)
        if p < .7:
            d.ellipse((contact_x-r,y-r,contact_x+r,y+r),outline=CORAL,width=max(2,round(13*(1-p/.8))))
        if p < .22:
            rays=[]
            for j in range(20):
                theta=j*math.pi/10
                rr=(48 if j%2==0 else 21)*(1+p*2)
                rays.append((contact_x+rr*math.cos(theta),y+rr*math.sin(theta)))
            d.polygon(rays,fill=GOLD)
        # Flying pieces replace the destroyed ship and clarify post-impact motion.
        for j,(theta,speed) in enumerate([(-1.15,119),(-.6,161),(.15,201),(.65,156),(1.25,119)]):
            xx=contact_x+math.cos(theta)*speed*p+27
            yy=y+math.sin(theta)*speed*p+17*p*p
            s=max(4,15-6*p)
            pts=[(xx-s,yy-s*.7),(xx+s,yy-s*.3),(xx+s*.4,yy+s),(xx-s*.7,yy+s*.5)]
            d.polygon(pts,fill=TEAL,outline=WHITE)
    # A common background beacon makes resumed scrolling easy to perceive.
    bx = (width*.90-source_clock*42) % (width+120) + pad
    by = pad + height*.76
    d.line((bx,by-13,bx,by+13),fill=MUTED,width=4)
    d.line((bx-10,by,bx+10,by),fill=MUTED,width=4)
    ox,oy=shake_offset(t,key)
    return im.crop((pad-ox,pad-oy,pad-ox+width,pad-oy+height))


def frame(scene, index, hold_label=None):
    t=index/FPS
    title, keys, note = SCENES[scene]
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    txt(d,title,(70,42),58,GOLD)
    txt(d,'자체 원리 시연 · 같은 기체 / 같은 탄 / 같은 접촉 시각',(73,132),30,MUTED)
    d.line((70,184,1850,184),fill=LINE,width=2)
    four=len(keys)==4
    for i,key in enumerate(keys):
        x=70+(i%2)*920
        y=(263+(i//2)*328) if four else 309
        width,height=860,(208 if four else 374)
        color=TREATMENTS[key][4]
        txt(d,TREATMENTS[key][0],(x,y-48),36 if four else 43,color)
        im.paste(world(width,height,t,key),(x,y))
        d=ImageDraw.Draw(im)
        d.rectangle((x,y,x+width,y+height),outline=LINE,width=3)
        _,label,phase_color=phase(t,key)
        txt(d,label,(x+width/2,y+height+17),30 if four else 36,phase_color,'mt')
        if not four:
            timeline_y=785
            d.line((x+8,timeline_y,x+width-8,timeline_y),fill=LINE,width=7)
            cx=x+8+(width-16)*CONTACT/6
            d.line((cx,timeline_y-13,cx,timeline_y+13),fill=TEAL,width=4)
            txt(d,'동일 접촉',(cx,timeline_y+22),27,TEAL,'mt')
            cur=x+8+(width-16)*t/6
            d.ellipse((cur-8,timeline_y-8,cur+8,timeline_y+8),fill=color)
    if hold_label:
        # Deliberately describes the static editorial hold, not ongoing motion.
        txt(d,'정지 화면 · '+hold_label,(1850,143),27,GOLD,'rt')
    else:
        txt(d,f'{t:04.1f}초 / 6.0초',(1850,143),27,MUTED,'rt')
    txt(d,note,(960,891),29,WHITE,'mm')
    return im


def render(scene):
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/f'{scene}.mp4'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264',
         '-preset','fast','-crf','18','-pix_fmt','yuv420p','-threads','2',
         '-filter_threads','1','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            for i in range(FRAMES):
                proc.stdin.write(frame(scene,i).tobytes())
            proc.stdin.close()
            if proc.wait()!=0: raise RuntimeError('ffmpeg failed '+scene)
        except BaseException:
            proc.kill(); raise
    print('Rendered',scene,flush=True)
    return path


HOLD = {'09':(105,'접촉 정지의 유무'), '10':(105,'접촉 위치를 남기는 정지'),
        '11':(91,'같은 세계 · 화면 위치만 이동'), '12':(156,'같은 순간의 폭발 진행 비교')}


def write_stills(scene):
    entries=[]
    for name,idx in [('before',89),('contact',90),('hold',HOLD[scene][0]),('explosion',126),('slow',156),('complete',359)]:
        path=OUT/f'{scene}-{name}.png'
        frame(scene,idx,HOLD[scene][1] if name=='hold' else None).save(path)
        entries.append({'name':name,'frame':idx,'seconds':idx/FPS,'path':str(path),'sha256':sha(path)})
    return entries


def integration():
    source,_,_=paths('DS01')
    narration=source/'narration.json'; locked=sha(narration)
    plan=load(source/'teaching-plan.json')
    assert locked==plan['narrationLock']['sha256'], 'Narration lock mismatch'
    for scene in SCENES:
        path=OUT/f'{scene}.mp4';assert path.exists()
        hold=OUT/f'{scene}-hold.png';assert hold.exists()
        row=plan['scenes'][scene]
        row['diagramAsset']={'path':path.relative_to(ROOT).as_posix(),'startFrame':0,'endFrame':FRAMES,
                             'holdImagePath':hold.relative_to(ROOT).as_posix(),'holdFrame':HOLD[scene][0],
                             'completionImagePath':(OUT/f'{scene}-complete.png').relative_to(ROOT).as_posix(),
                             'assetVersion':'synchronized-effects-v2','sha256':sha(path)}
        row['diagramPlayback']={'nativeFirst':True,'nativeDurationSeconds':6,
          'stretchWholeAnimationToSpeech':False,'blindLoop':False,
          'afterNativeRun':'Use the labelled comparison hold image while naming its visible distinction. Re-observe only the relevant contact/explosion once if the narration explicitly calls for it; never loop to fill speech.',
          'recommendedHoldFrame':HOLD[scene][0], 'holdImagePath':str(hold),
          'collisionTimeSeconds':CONTACT,'contactFrame':90,
          'speechCue':'Align the first native demonstration with the corresponding causal sentence; the full final voice timeline remains to be checked.',
          'sourceIsOriginalExplanatoryModel':True}
    save(source/'teaching-plan.json',plan)
    assert sha(narration)==locked
    return locked


def main():
    ap=argparse.ArgumentParser();ap.add_argument('scenes',nargs='*',default=list(SCENES))
    ap.add_argument('--stills-only',action='store_true');ap.add_argument('--integrate',action='store_true')
    args=ap.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    results=[]
    for scene in args.scenes:
        assert scene in SCENES
        if not args.stills_only: render(scene)
        results.append({'scene':scene,'stills':write_stills(scene)})
    if args.integrate: integration()
    save(OUT/'manifest.json',{
      'episode':'DS01','renderer':str(Path(__file__)),'rendererSha256':sha(__file__),
      'format':{'width':W,'height':H,'fps':FPS,'frames':FRAMES,'seconds':6},
      'model':'Independent original illustrative model; not game capture or a retail implementation measurement.',
      'controls':{'sameLogicalGeometry':True,'sameInitialVelocity':True,'sameLogicalContact':True,
        'contactSeconds':CONTACT,'contactFrame':90,'freezeSeconds':FREEZE,'slowRate':SLOW_RATE,
        'slowRealSeconds':SLOW_REAL,'shakeScope':'Whole world including grid, target, projectile and fragments; fixed UI stays put.',
        'lowerCaptionAreaStartsAt':920,'automaticRepeat':False},
      'videos':[{ 'scene':s,'path':str(OUT/f'{s}.mp4'),'sha256':sha(OUT/f'{s}.mp4')} for s in SCENES if (OUT/f'{s}.mp4').exists()],
      'artifacts':results,'review':{'staticReview':False,'motionReview':False,'finalNarratedEditReview':False,'humanReviewed':False}})


if __name__=='__main__': main()
