from pathlib import Path
import hashlib,os,subprocess,json,math
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache

H=Path(__file__).resolve().parent
P=H.parent
R=H.parents[2]
B=Path(os.environ['TEMP']).parent
assert B.parent.name==P.name and B.name=='v1' and B.drive in ('D:', 'E:'),B
A,W,O,Q=[B/s for s in ('audio','work','output','review')]
def load(p):
    return json.loads(p.read_bytes())
def save(p,data):
    p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-threads','2',*map(str,args)],check=True)
def loud(p):
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(p),'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,check=True)
    return json.loads(r.stderr[r.stderr.rfind(b'{'):r.stderr.rfind(b'}')+1])
script=load(H/'script.json')['cues']
files=[next(Path('D:/Github/WildmarkLibrary').glob('SaveClip.App_'+prefix+'*.mp4')) for prefix in ['AQPuv','AQNQU','AQOLs','AQOqh','AQOQi','AQPaB','AQPFa']]
# Frames retained in the magazine windows at or below native size, one-based input order.
# Clip / first second / end (exclusive) / region and its actual role in the film.
shots={'marsh':(1,0,1.69,(0,0,720,589),'습지의 등불'),
       'balloon':(7,0,1.93,(0,0,720,406),'비행선 선착장'), 'clock':(6,1.04,3.91,(24,259,696,638),'시계탑의 빛'),
       'house':(2,1.93,7.32,(24,259,696,638),'유리 지붕 아래의 빛'),
       'jumper':(3,30.83,33.4,(24,259,696,638),'숲속 발판을 오르는 플레이어'),
       'vine':(3,26.79,30.26,(24,259,696,638),'발광하는 보스의 덩굴'),
       'title':(4,.04,1.84,(191,125,529,449),'Pixelcore 타이틀'),
       'git':(5,0,3.64,(24,259,696,638),'픽셀코어 공개 저장소'),
       'samples':(5,11.9,15.91,(24,259,696,638),'공개 저장소의 예제 목록')}
@lru_cache(maxsize=3)
def decode(name):
    import av
    i,a,b,box,_=shots[name]
    frames=[]
    with av.open(str(files[i-1])) as c:
        v=c.streams.video[0];v.thread_count=2
        assert (v.width,v.height,v.average_rate)==(720,960,30) and not c.streams.audio
        c.seek(int(a/v.time_base),stream=v)
        for f in c.decode(v):
            if f.time>=b:break
            if f.time+.0001<a:continue
            pic=f.to_image()
            frames.append((f.pts, pic.crop(box)))
    assert len(frames)>=math.floor(30*(b-a))-1
    return frames
def excerpt(name,u):
    items=decode(name)
    return items[max(0,min(len(items)-1,int(len(items)*u)))][1]
@lru_cache(None)
def brand(i):
    import av
    with av.open(str(files[i-1])) as c:
        pic=next(c.decode(video=0)).to_image()
        # Retain the source's graphic signature without the unrelated comment solicitation.
        return pic.crop((300,814,420,851)) if i==1 else pic.crop((291,807,429,860))
@lru_cache(None)
def cat(pose):
    meta=load(R/'shared/assets/branding/cat-reactions-v1/provenance.json')
    item=next(x for x in meta['assets'] if x['pose']==pose)
    f=R/item['path']
    assert sha(f)==item['sha256']
    return Image.open(f).convert('RGBA').resize((210,210),Image.Resampling.LANCZOS)
@lru_cache(None)
def font(n,weight='Black'):
    if weight=='code':return ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',n)
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',n)
    f.set_variation_by_name(weight)
    return f
white='#fffdf5';gold='#ffda75';mint='#83e6d3';dark='#07111a';coral='#ff9672'
def text(im,x,y,s,n,color=white,weight='Black',stroke=0,limit=970):
    d=ImageDraw.Draw(im)
    f=font(n,weight);l,t,r,b=d.textbbox((0,0),s,font=f,stroke_width=stroke)
    assert r-l<=limit,(s,r-l)
    d.text((round(x-(l+r)/2),round(y-(b+t)/2)),s,font=f,fill=color,stroke_width=stroke,stroke_fill=dark)
    return r-l
def put(im,pic,y,x=540):
    im.paste(pic,(round(x-pic.width/2),round(y-pic.height/2)),pic if pic.mode=='RGBA' else None)
def sublines(s):
    words=s.split()
    if font(48,'Medium').getlength(s)<797:return [s]
    options=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
    return min(options,key=lambda pair:abs(len(pair[0])-len(pair[1]))-(3 if pair[0].endswith(',') else 0))
@lru_cache(None)
def caption(s):
    out=Image.new('RGB',(1080,240));d=ImageDraw.Draw(out)
    lines=sublines(s);size=48
    while max(font(size,'Medium').getlength(a) for a in lines)>802:size-=1
    assert size>=42,(s,size)
    w=math.ceil(max(font(size,'Medium').getlength(a) for a in lines)/2)+24
    h=31*len(lines)+12
    d.rectangle((554-w,134-h,554+w,134+h),'#073c32')
    d.rectangle((540-w,120-h,540+w,120+h),'#fffefb','#161b18',3)
    for j,line in enumerate(lines):
        text(out,540,120+(2*j-len(lines)+1)*31,line,size,'#080b09','Medium',limit=810)
    return out
