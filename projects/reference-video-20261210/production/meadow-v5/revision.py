"""Keep the V4 timing and individual shots, changing only environment-dependent imagery."""
from pathlib import Path
import sys,shutil,json,subprocess as sp,hashlib,math
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
HERE=Path(__file__).resolve().parent
V3=HERE.parent/'visual-v3'
sys.path.insert(0,str(V3))
import film,render,assemble,qa,joins
from film import BG,TEAL,GOLD,PAPER,CORAL,MUTED,DIM,mid,txt,dot,line,rect,arrow,read,save,sha
W=film.BASE/'meadow-v5'
D=W/'delivery'
PREV=film.BASE/'garden-v4'
V2=film.OLD
LEDGER=read(HERE.parents[1]/'planning/garden-v4-edit-plan.json')['cuts']
for mod in (film,render,assemble,qa,joins):
    mod.OUT=W;mod.DEST=D;mod.SUB=D/'shader-journey.captioned.mp4';mod.CLEAN=D/'shader-journey.clean.mp4'
oldgrab=film.grab
oldgraphic=film.graphic
@lru_cache(24)
def neon_grab(name,frame=240):
    if name=='postprocess':name='overview'
    if name in {'overview','order_near','water_render','occlusion','depth','interior'}:
        return Image.open(W/f'captures/{name}/{frame:06}.png').convert('RGB')
    return oldgrab(name,frame)
film.grab=neon_grab
base_crop=film.crop
@lru_cache(55)
def neon_crop(name,box,w,h,frame=240):
    # The V3 alley needed a brightness boost. Preserve neon highlight detail at native exposure.
    # Move the paired views and the detail crop together. The old wall was taller.
    if name in ('order_near','occlusion','depth') and box in ((510,150,1410,750),(898,525,960,570)):
        x,y,r,b=box
        box=(x,y+86,r,b+86)
    if name in ('overview','postprocess','order_near','occlusion','water_render','depth'):
        return neon_grab(name,frame).crop(box).resize((w,h),Image.Resampling.LANCZOS)
    return base_crop(name,box,w,h,frame)
film.crop=neon_crop
@lru_cache(6)
def graphic(name):
    if name!='depth-reuse':return oldgraphic(name)
    rgb=neon_grab('order_near');depth=neon_grab('depth')
    plane=np.array(depth,dtype='float32').mean(axis=2)
    focus=float(np.median(plane[365:392,941:970]))
    weight=np.clip((abs(plane-focus)-4)/45,0,1)
    assert 10<focus<240,(focus,plane.min(),plane.max())
    mask=Image.fromarray(np.uint8(weight*255))
    photo=Image.composite(rgb.filter(ImageFilter.GaussianBlur(15)),rgb,mask)
    out=Image.new('RGB',(1920,1080),BG)
    for i,pic in enumerate((rgb,depth,photo)):out.paste(pic.resize((560,315),Image.Resampling.LANCZOS),(50+i*630,315))
    return out
film.graphic=graphic
NATIVE={'R02-scene':'overview','R13-interior':'interior','R14-before':'overview','R14-bad-depth':'occlusion','R20-water':'water_render','R21-impulse':'water_render','R23-result':'water_render','R24-scene':'overview','R33-answer':'overview'}
VIEWS={'overview','occlusion','depth','buffer','early','compute','wave','post','bloom','focus','hardware','compiler','stutter','cache'}
FONT='C\\:/Windows/Fonts/malgunbd.ttf'
def native(row):
    s=NATIVE[row['key']];dest=target(row)
    for t in ['title','detail']:
        k=f'{s}-{t}.txt';shutil.copyfile(V2/'edit'/k,W/k)
        if s=='water_render' and t=='detail':
            (W/k).write_text('물웅덩이와 같은 원리  ·  네온을 반사하는 수면에 GPU가 계산한 높이표를 적용합니다.','utf8')
    header=f"drawbox=x=0:y=0:w=1920:h=148:color=black@0.76:t=fill,drawtext=fontfile='{FONT}':textfile='{s}-title.txt':x=64:y=36:fontsize=42:fontcolor=0xe8cf83,drawtext=fontfile='{FONT}':textfile='{s}-detail.txt':x=66:y=99:fontsize=25:fontcolor=0xb9cac4"
    assemble.run(['-filter_threads','2','-threads','3','-i',W/f'captures/{s}.mp4','-vf',header,'-frames:v',row['frames'],'-an','-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-g','120','-bf','0','-r','60','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',dest])
    print('native',row['key'],flush=True)
def target(row):
    return W/(str(row['startFrame'])+'-'+row['key']+'.mp4')
def make(row):
    if row['key'] in NATIVE:return native(row)
    render.make((row['startFrame'],row['endFrame'],row['key']))
def draw_order(t):
    # A controlled three-fragment comparison. Do not label the explanatory counter as a GPU measurement.
    front=t<19958/60
    im=film.page('같은 칸을 반대 순서로 그려 보면?','그리기 순서  /  Early-Z','언리얼 밤 숲의 깊이 검사 모형  ·  불투명한 세 표면의 같은 지점만 비교합니다.')
    film.alley(im,'order_near','두 경우 모두 같은 벽이 남습니다.')
    seq=[('건물',.8,film.BLUE),('사람',.4,TEAL),('벽',.2,GOLD)]
    if front:seq.reverse()
    step=t-(19526 if front else 19958)/60
    winner=1.;passes=0
    mid(im,1444,260,'가까운 것부터' if front else '먼 것부터',38,GOLD)
    for i,(obj,z,col) in enumerate(seq):
        y=365+108*i;on=step>i*1.55;accepted=z<winner
        if on and accepted:passes+=1;winner=z
        rect(im,1060,y-39,754,78,None,col if on else DIM)
        txt(im,1098,y,f'{obj}   {z}',33,col if on else MUTED)
        if on:txt(im,1410,y,'통과   ·   색 계산' if accepted else '가려짐   ·   건너뜀',31,PAPER if accepted else CORAL)
    mid(im,1437,720,f'현재 깊이   {winner:.1f}      색 계산   {passes}회',37,GOLD)
    mid(im,1437,811,'이 한 칸에 대한 설명용 계산 횟수',29,MUTED)
    return im
for key in ['R19-far','R19-near']:setattr(film,key,draw_order)
REPLACE=set(NATIVE)|VIEWS|{'R19-far','R19-near'}
def select(keys):
    return [row for row in LEDGER if row['key'] in (set(keys) or REPLACE)]
from assemble import probe,TOTAL
def timeline(p):
    v,a=probe(p)
    assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==(TOTAL,1920,1080,'60/1','yuv420p')
    assert abs(float(a['duration'])-TOTAL/60)<.05
    def packets(name,stream):
        return sp.check_output(['ffprobe','-v','error','-select_streams',stream,'-show_entries','packet=pts_time','-of','csv=p=0',str(name)]).splitlines()
    times=[float(x) for x in packets(p,'v:0') if x]
    assert len(times)==TOTAL and max(abs(t-i/60) for i,t in enumerate(times))<.00002
    assert packets(p,'a:0')==packets(W/'audio/mix.m4a','a:0')
    au=sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
    assert au==read(W/'audio/levels.json')['aacHash']
    print('timestamps and audio verified',p.name,flush=True)
    return dict(name=p.name,frames=TOTAL,bytes=p.stat().st_size,sha256=sha(p),aacHash=au,ptsPassed=True)
qa.timeline=timeline

def assemble_all():
    new=[];paths=[]
    for row in LEDGER:
        change=row['key'] in REPLACE
        p=target(row) if change else Path(row['file'])
        h=sha(p)
        if not change:assert row['sha256']==h
        stream=assemble.probe(p)[0];assert int(stream['nb_frames'])==row['frames'],p
        new.append(dict(row,file=p.as_posix(),source=p.as_posix(),sha256=h,replaced=change))
        paths.append("file '"+p.as_posix()+"'\n")
    assert sum(x['frames'] for x in new)==36077
    save(W/'plan.json',dict(revision='meadow-v5',previous='planning/garden-v4-edit-plan.json',cuts=new,frames=36077,seconds=36077/60))
    (W/'concat.txt').write_text(''.join(paths),'utf8')
    D.mkdir(exist_ok=True)
    for n in ['shader-journey.'+e for e in ['ko.srt','en.srt','ko.vtt','en.vtt']]+['script.html','sources.json','fact-checks.json','rules.html','correspondence.html','unity-assets.json','scene-plan.json']:
        shutil.copyfile(PREV/'delivery'/n,D/n)
    shutil.copyfile(PREV/'captions.ko.ass',W/'captions.ko.ass')
    assemble.run(['-f','concat','-safe','0','-i','concat.txt','-i',W/'audio/mix.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',assemble.CLEAN])
    assert int(assemble.probe(assemble.CLEAN)[0]['nb_frames'])==36077
    print('clean ready',flush=True)
    assemble.run(['-threads','3','-i',assemble.CLEAN,'-filter_threads','2','-vf','ass=filename=captions.ko.ass','-c:v','libx264','-preset','veryfast','-threads','10','-crf','17','-g','120','-bf','0','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart',assemble.SUB])
    print('captioned ready',flush=True)


from film import page,panel
grab=neon_grab
@lru_cache(1)
def bloom_pics():
    s=grab('postprocess').crop((22,219,382,579))
    a=np.asarray(s,dtype='float32')
    hi=np.clip((a-183)*3.1,0,255)
    lit=Image.fromarray(hi.astype('uint8'));blur=lit.filter(ImageFilter.GaussianBlur(15))
    result=Image.fromarray(np.clip(a+np.asarray(blur)*1.35,0,255).astype('uint8'))
    return [p.resize((404,404)) for p in (s,lit,blur,result)]
def post(t):
    im=page('완성된 화면을 다시 읽으면?','후처리  /  Post-processing','앞서 그린 밤 숲을 한 장의 이미지로 두고 네온 주변을 확대합니다.')
    im.paste(grab('postprocess').resize((985,554),Image.Resampling.LANCZOS),(70,245))
    rect(im,81,357,185,185,None,GOLD,5)
    arrow(im,(1085,485),(1224,485),GOLD)
    im.paste(bloom_pics()[0],(1315,243))
    rect(im,1315,243,404,404,None,GOLD)
    if t>=424:
        for i in range(3):
            for j in range(3):
                rect(im,1485+i*22,410+j*22,22,22,None,TEAL if (i,j)!=(1,1) else GOLD,3)
    mid(im,1520,707,'주변 픽셀도 함께 읽기' if t>=424 else '완성된 화면의 일부',33,GOLD)
    mid(im,1520,797,'픽셀 셰이더 또는 컴퓨트 셰이더' if t>=421.5 else '색상 버퍼',31,TEAL)
    return im
def bloom(t):
    im=page('네온 주변의 빛은 어디에서 왔을까?','블룸  /  Bloom','언리얼 숲의 같은 부분 확대  ·  번짐을 강조한 설명용 합성')
    idx=int(t>=435.3)+int(t>=437.1)+int(t>=440.2)
    for i,s in enumerate(['원래 화면','밝은 부분 추출','주변으로 퍼뜨리기','원본에 더하기']):
        x=58+467*i
        im.paste(bloom_pics()[i],(x,309))
        rect(im,x,309,404,404,None,GOLD if i==idx else DIM,5)
        mid(im,x+202,250,s,33,GOLD if i==idx else PAPER)
        if i<3:arrow(im,(x+411,508),(x+460,508),TEAL)
    mid(im,960,811,'새 조명을 놓지 않아도 기존 빛이 주변 픽셀까지 번집니다.',37,TEAL)
    return im
film.post=post
film.bloom=bloom

if __name__=='__main__':
    cmd=sys.argv[1]
    rows=select(sys.argv[2:])
    if cmd=='sample':
        render.sample([(r['startFrame'],r['endFrame'],r['key']) for r in rows if r['key'] not in NATIVE], 'sample',step=720)
    elif cmd=='render':
        with ThreadPoolExecutor(2) as pool:list(pool.map(make,rows))
    elif cmd=='finish':
        assemble_all()
        with ThreadPoolExecutor(3) as pool:
            a=pool.submit(qa.audit,assemble.CLEAN)
            b=pool.submit(joins.joins)
            qa.audit(assemble.SUB)
            a.result();b.result()
    else:raise ValueError(cmd)
