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

# The intervals describe only the supplied local edit. Keep anchors in source order.
a=(24,260,696,638)
shots={
'marsh':(1,0,1.42,(0,50,720,455),'습지의 불빛'),
'night':(1,6.1,9.54,(0,50,720,455),'노을과 저녁'),
'bal':(7,0,1.4,(1,0,719,403),'비행선과 난간'),
'clock':(6,1.08,3.9,a,'톱니바퀴와 시계탑'),
'village':(6,3.96,5.94,a,'수면을 지나는 배'),
'station':(2,.22,7.31,a,'기차역의 빛과 움직임'),
'title':(4,.03,1.84,(194,142,526,328),'픽셀코어 타이틀'),
'guide':(4,1.94,3.25,(199,161,521,460),'안내 문서'),
'git':(5,.66,6.72,a,'도구 설치와 공개 문서'),
'gallery':(5,10.1,15.89,a,'예시 모음'),
'yards':(3,0,2.39,a,'Emberwick · Mosswake Yards'),
'up':(3,6.3,10.78,a,'위쪽 발판'),
'lamp':(3,12.92,16.76,a,'램프'),
'hollows':(3,18.83,22.14,a,'Rootway Hollows'),
'jump':(3,30.83,33.4,a,'발판 도착'),
'vine':(3,26.79,30.36,a,'The Rootmother · 덩굴 공격'),
'bridge':(3,41.5,45.22,a,'구조물 사이 이동')}
@lru_cache(maxsize=2)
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
