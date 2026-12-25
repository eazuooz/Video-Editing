"""UE5 full lesson assembly. Cache only complete source/script-specific scene pairs."""
from course_scope import *
import av, itertools, importlib, functools, bisect, math
from fractions import Fraction
from PIL import Image, ImageDraw
import numpy as np
from course_sound import build
from opening import font,tx,box
import edit61
import timeline61 as timing

KINDS=('clean','captioned')
def module(key):return 'visuals6' if key.startswith('6') else 'visuals7' if key.startswith('7') else 'visuals_gap'
def supported(key):
    return all((CLIPS/(s+'.json')).is_file() for s in TAKES.get(key,())) and (HERE/(module(key)+'.py')).exists()
@functools.lru_cache(None)
def sources():return read(HERE/'sources.json')
def source(key,scene):
    stem=f"{key}-{scene['asset']:02d}"
    name=stem+'.png'; path=BASE/'captures'/name
    if name in sources():
        proof=sources()[name];assert sha(path)==proof['sha256']
        return path,0,proof['sha256']
    if key=='5.4':
        assert stem=='5.4-56'
        path=BASE/'captures'/(stem+'.mp4')
        assert sha(path)==sources()[path.name]['sha256']
        # A native-size labeled wiki reference inside a 1080p state diagram.
        return path,462,sha(path)
    assert stem in TAKES[key],(key,stem)
    path=CLIPS/(stem+'.mp4');proof=read(path.with_suffix('.json'))
    assert proof['requestedFPS']==60 and proof['encoded']['fullPtsVerified'] and proof['nativeSize']==[1920,1080]
    assert proof['sha256']==sha(path) and proof['encoded']['decodedFrames']==proof['sourceFrames']
    return path,proof['sourceFrames'],proof['sha256']
class Motion:
    def __init__(self,path,total):
        self.total=total;self.path=path;self.last=-1;self.image=None
        self.video=av.open(str(path))
        v=self.video.streams.video[0]
        assert not self.video.streams.audio and (v.width,v.height)==((1280,720) if path.stem=='5.4-56' else (1920,1080))
        v.thread_count=2
        self.it=self.video.decode(video=0)
        self.peek=next(self.it)
    def get(self,i):
        if i<self.last:
            self.video.close();self.__init__(self.path,self.total)
        self.last=i
        while self.peek is not None and (self.image is None or self.peek.time<=i/60+.0002):
            self.image=self.peek.to_image()
            self.peek=next(self.it,None)
        return self.image
class Pair:
    def __init__(self,root):
        self.root=root;root.mkdir(parents=True,exist_ok=True)
        self.writers=[]
        for kind in KINDS:
            mux=av.open(str(root/(kind+'.mp4')),'w')
            stream=mux.add_stream('libx264',rate=60)
            stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p'
            stream.time_base=Fraction(1,60);stream.codec_context.time_base=Fraction(1,60)
            stream.codec_context.thread_count=2
            stream.options={'crf':'16','preset':'veryfast','x264-params':'keyint=120:bframes=0:colorprim=bt709:transfer=bt709:colormatrix=bt709'}
            self.writers.append((mux,stream))
    def push(self,pair,first,last):
        for im,(mux,stream) in zip(pair,self.writers):
            assert im.mode=='RGB' and im.size==(1920,1080)
            f=av.VideoFrame.from_image(im).reformat(format='yuv420p',dst_colorspace='ITU709')
            f.time_base=Fraction(1,60)
            for i in range(first,last):
                f.pts=i
                for pkt in stream.encode(f):mux.mux(pkt)
    def close(self):
        for mux,stream in self.writers:
            for pkt in stream.encode():mux.mux(pkt)
            mux.close()
def captions(im,s):
    im=im.copy();w=round(font(48).getlength(s));assert 0<w<1595
    left=960-w//2
    box(im,(left-8,942,left+w+36,1026),'#073C32',0)
    box(im,(left-22,928,left+w+22,1012),'white',0,'#161B18',3)
    tx(im,(left,968),s,48,'#080b09')
    hit=re.search(r'[0-9]+[A-Za-z][A-Za-z0-9_.]*(?: [A-Z][A-Za-z0-9_]+){0,3}|[A-Za-z][A-Za-z0-9_.]*(?: [A-Z][A-Za-z0-9_]+){0,3}|[0-9]+(?:[.][0-9]+)?(?:초|개|도)?|(?<![가-힣])(?:카메라|캐릭터|블루프린트|트리거|입력값|포즈|충돌|이벤트|거리|점프|위젯|겹침|회전|액터|아이템|시간|속도|중력|패키지|상태|전환|에셋|플레이어|방향|실행|플레이|텍스처|저장소|저장|공이|머티리얼|게임 모드|애니메이션|얌얌코딩)',s)
    if hit:
        a,b=hit.span()
        # Redraw the same complete text under a mask, preserving kerning.
        start=left+int(font(48).getlength(s[:a]));end=left+round(font(48).getlength(s[:b]))
        text=Image.new('RGB',(w+10,80),'white');tx(text,(1,40),s,48,'#09624F')
        # Stay inside the plate. The top four rows belong to its outline.
        im.paste(text.crop((start-left+1,4,end-left+1,80)),(start,932))
    return im
def inspect_piece(path,count):
    with av.open(str(path)) as m:
        v=m.streams.video[0];assert v.average_rate==60 and v.frames==count and (v.width,v.height)==(1920,1080)
        pts=sorted(float(pkt.pts*v.time_base) for pkt in m.demux(v) if pkt.pts is not None)
        assert len(pts)==count and all(abs(x-i/60)<.0001 for i,x in enumerate(pts))
    return sha(path)
def piece(key,row,scene,mod,code,folder):
    n=row['scene'];count=row['frames']
    path,total,digest=source(key,scene)
    if (key,n)==('7.2',19) and hasattr(mod,'fall_frames'):
        # A linked/unlinked comparison in the graph uses the pre-chase take.
        code=code+[source(key,dict(asset=18))[2]]
    fingerprint=hashlib.sha256(json.dumps([row,scene,digest,code],sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:16]
    root=folder/'reels'/(f'{n:02}-'+fingerprint)
    if (root/'receipt.json').exists():
        record=read(root/'receipt.json')
        if all(sha(root/(k+'.mp4'))==record[k] for k in KINDS):return root
    work=root.with_name(root.name+'-'+str(time.time_ns()))
    w=Pair(work)
    steps=int(mod.steps(key,n,scene));assert 1<=steps<=60,(key,n,steps)
    motion=Motion(path,total) if total else None
    if not motion:
        with Image.open(path) as original:still=original.convert('RGB')
    when=[item[0] for item in row['cues']]
    fps=60 if motion else steps
    updates={int(i*60/fps) for i in range(math.ceil(count*fps/60))}
    if not motion and hasattr(mod,'times'):updates=mod.times(key,n,scene,row)
    cuts=sorted(set(when)|updates|{count})
    seen=set();sample=False
    try:
        for a,b in zip(cuts,cuts[1:]):
            i=bisect.bisect_right(when,a)-1
            u=a/max(1,count-1)
            if a in updates or a in when:
                if motion:
                    frame=mod.frame_index(key,n,scene,u,total) if hasattr(mod,'frame_index') else round(u*(total-1))
                    frame=int(frame);assert 0<=frame<total,(key,n,frame,total)
                    seen.add(frame);im=motion.get(frame)
                else:frame=0;im=still
                data={**scene,'_total':total,'_frame':frame,'_cue':i,'_cues':row['cues'],'_duration':count/60}
                image=mod.render(key,n,data,u,im,None)
                assert image.size==(1920,1080) and image.mode=='RGB'
            cap=captions(image,row['cues'][i][1])
            if not sample and b>count*.54:
                cap.resize((480,270),Image.Resampling.LANCZOS).save(work/'sample.jpg',quality=91)
                sample=True
            w.push((image,cap),a,b)
    finally:
        if motion:motion.video.close()
        w.close()
    if hasattr(mod,'end'):mod.end(work)
    if motion:assert len(seen)>25,(key,n,'insufficient motion')
    evidence={k:inspect_piece(work/(k+'.mp4'),count) for k in KINDS}
    evidence.update(scene=n,frames=count,source=path.name,sha256=digest,
        sourceFrames=total,uniqueSourceTimes=len(seen),type='UE5.8 C++' if total and key!='5.4' else 'wiki reference in diagram' if total else 'wiki screen with instruction overlay')
    save(work/'receipt.json',evidence)
    if root.exists():root.rename(root.with_name(root.name+'.invalid-'+str(time.time_ns())))
    work.rename(root)
    return root
def mux(key,rows,parts,work,out):
    frames=sum(r['frames'] for r in rows)
    files={};out.mkdir(parents=True,exist_ok=True)
    sheet=Image.new('RGB',(1920,math.ceil(len(rows)/4)*270),'#102027')
    for i,f in enumerate(parts):
        with Image.open(f/'sample.jpg') as sample:sheet.paste(sample,((i%4)*480,(i//4)*270))
    sheet.save(out/'sample.jpg',quality=92)
    for kind in KINDS:
        destfile=out/f'{key}.{kind}.mp4'
        manifest=work/(kind+'.ffconcat')
        save(manifest,'ffconcat version 1.0\n'+''.join("file '"+(p/(kind+'.mp4')).as_posix()+"'\nduration %.10f\n"%(row['frames']/60) for row,p in zip(rows,parts)))
        edit61.run(['ffmpeg','-v','error','-nostdin','-n','-copyts','-f','concat','-safe','0','-i',manifest,
          '-i',work/'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',destfile])
        assert inspect_piece(destfile,frames)
        data=edit61.inspect(destfile,frames)
        data['meter']=timing._meter(destfile)
        assert abs(data['meter']['lufs']+16)<.5 and data['meter']['truePeakDbtp']<=-1,(key,data['meter'])
        files[destfile.name]=data
    for k in [key+'.ko.srt',key+'.en.srt','timeline.json','audio-qa.json']:
        shutil.copyfile(work/k,out/k)
        if k.endswith('.srt'):files[k]=dict(sha256=sha(out/k))
    save(out/'verification.json',dict(episode=key,files=files,frames=frames,allTimestamps=True,scenes=[read(p/'receipt.json') for p in parts],
        policy='No added music. Silent source captures, teaching overlays and narration.',pending='decoded-qa, ASR and human review'))
def produce(key):
    assert key in NEW and supported(key)
    result=dest(key)
    if result.exists():
        assert (result/'verification.json').exists()
        return
    mod=importlib.import_module(module(key))
    script=lesson(key);job=WORK/key
    code=[sha(HERE/(x+'.py')) for x in (module(key),'course_render','opening','course_sound')]
    code+=[sha(f) for f in sorted((HERE/'episodes').glob(key+'-*.json'))]
    note(key,'edit','working','내레이션 음량과 자막 시각 맞추는 중')
    rows=build(key,job);pieces=[]
    for row,s in zip(rows,script['scenes'],strict=True):
        n=row['scene'];note(key,'edit','working',f"영상 편집 {n} / {len(rows)} · {s['label']}")
        print(now(),key,n,s['label'],flush=True)
        pieces.append(piece(key,row,s,mod,code,job))
    note(key,'edit','working','두 영상 연결 및 전체 디코딩 검사')
    staged=job/('publish-local-'+str(time.time_ns()))
    mux(key,rows,pieces,job,staged);staged.rename(result)
if __name__=='__main__':
    rootcheck();key=sys.argv[1]
    with hold('render-'+key):
        if (WORK/'continuous'/'enable.json').exists() and key in NEW[1:]:
            from walk_cut import produce_walk
            produce_walk(key)
        else:produce(key)
