"""Selective, non-destructive repairs on the current 60 fps D timeline."""
from inspect_design import *
import av, shutil, os, contextlib, time
from PIL import Image, ImageDraw
from functools import lru_cache
import soundfile as sf
sys.path.insert(0,str(TEACH/'evidence_v3'))
import render as r
import dodge
BASE=Path('D:/YamyamProduction/sakurai-258/quality-20261220')
OUTPUT=BASE/'output'
TEMP=BASE/'work'
TAGS=('clean','captioned')
def edits():
    allcuts=dodge.cuts()
    for name in ('early','late'):
        if Path(__file__).with_name(name+'.py').is_file():
            for i,items in __import__(name).cuts().items():
                allcuts.setdefault(i,[]).extend(items)
    for n,items in allcuts.items():
        items.sort(key=lambda t:t[0])
        prev=120
        for a,b,fn in items:
            assert prev<=a<b<=round(RECEIPTS[n-1]['duration']*60)-600,(n,prev,a,b)
            prev=b
    return allcuts

def key(fn):
    return getattr(fn,'__name__',type(fn).__name__)
def regions(cuts):
    return [[a,b,key(fn)] for a,b,fn in cuts]

class Reader:
    def __init__(self,path):
        self.file=av.open(str(path));self.v=self.file.streams.video[0]
        self.v.thread_count=2
        self.pos=-10000
    def get(self,i):
        if not self.pos<i<=self.pos+70:
            self.file.seek(round(i/60/self.v.time_base),stream=self.v)
            self.stream=self.file.decode(self.v)
            self.pos=-1
        while self.pos<i:
            f=next(self.stream);self.pos=round(f.time*60)
        assert self.pos==i,(self.pos,i)
        return f.to_image()

@contextlib.contextmanager
def images(path):
    readers=[Reader(path),Reader(path)]
    @lru_cache(10)
    def get(i):
        ahead=[rd for rd in readers if rd.pos<i<=rd.pos+70]
        rd=max(ahead,key=lambda rd:rd.pos) if ahead else max(readers,key=lambda rd:abs(rd.pos-i))
        return rd.get(i)
    try:yield lambda s:get(round(s*60))
    finally:
        get.cache_clear()
        for rd in readers:rd.file.close()

def sample(n,cuts):
    e=f'DS{n:02}';work=TEMP/e;work.mkdir(parents=True,exist_ok=True)
    with images(folder(e)/(e+'.clean.mp4')) as grab:
        sheet=Image.new('RGB',(1600,252*len(cuts)),'#0a1212');draw=ImageDraw.Draw(sheet)
        for j,(a,b,fn) in enumerate(cuts):
            for p,u in enumerate((.01,.34,.69,.985)):
                i=min(b-1,a+int((b-a)*u))
                frame=fn(i,grab)
                assert frame.size==(1920,1080) and frame.mode=='RGB',(e,key(fn),frame.size)
                sheet.paste(frame.resize((400,225)),(400*p,j*252+25))
                draw.text((400*p+6,j*252+2),f'{e} {i/60:.2f} {key(fn)}',fill='white',font=dodge.font(15))
        sheet.save(work/'preview.jpg',quality=91)
        print('sample',e,regions(cuts),flush=True)
def windows(keys,cuts):
    spans=[]
    for a,b,fn in cuts:
        l=max(j for j in keys if j<=a);h=min(j for j in keys if j>=b)
        if spans and l<=spans[-1][1]:
            spans[-1][1]=h
        else:spans.append([l,h])
    return spans

def encode(e,src,work,spans,cuts,ass):
    cpu=e in ('DS01','DS02','DS05')
    enc=r.sequence.VENC+['-color_primaries','unknown','-color_trc','unknown'] if cpu else r.cm.VENC
    with images(src) as grab:
        for (ca,cb),(sa,sb) in zip(spans['clean'],spans['captioned'],strict=True):
            a=min(ca,sa);b=max(cb,sb)
            print('patch',e,a,b,flush=True)
            assfile=ass.as_posix().replace(':','\\:')
            graph=(f"[0:v]setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,split=2[base][s];"
                   f"[base]trim=start_frame={ca-a}:end_frame={cb-a},setpts=PTS-STARTPTS[c];"
                   f"[s]trim=start_frame={sa-a}:end_frame={sb-a},settb=1/60000,setpts=(N+{sa})*1000,ass='{assfile}',setpts=N*1000[t]")
            args=['ffmpeg','-y','-nostdin','-loglevel','error','-filter_complex_threads',2,'-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-filter_complex',graph]
            for tag,plane in zip(TAGS,('c','t')):
                args+=['-map',f'[{plane}]','-an',*enc,work/f'{ca if tag=="clean" else sa}-{tag}.mp4']
            proc=r.spawn(args,stdin=subprocess.PIPE)
            try:
                for i in range(a,b):
                    fn=next((fn for x,y,fn in cuts if x<=i<y),None)
                    frame=fn(i,grab) if fn else grab(i/60)
                    if frame.size!=(1920,1080) or frame.mode!='RGB':raise ValueError((frame.mode,frame.size))
                    proc.stdin.write(frame.tobytes())
                proc.stdin.close()
                if proc.wait(): raise ValueError('ffmpeg encode')
            finally:
                if proc.poll() is None:proc.kill();proc.wait()
            for tag,(a,b) in zip(TAGS,((ca,cb),(sa,sb))):
                patch=work/f'{a}-{tag}.mp4'
                if r.params(patch)['extradata_hash']!=r.params(src)['extradata_hash']:
                    revised=work/'vui.mp4'
                    r.ff('-i',patch,'-c:v','copy','-bsf:v','h264_metadata=colour_primaries=2:transfer_characteristics=2',revised)
                    revised.replace(patch)
                assert r.packet(patch)[0]==b-a
                assert r.params(patch)['extradata_hash']==r.params(src)['extradata_hash'],(e,r.params(patch),r.params(src))

def combine_audio(e,work,cuts,total):
    # Remove only the game audio that lost its picture. Voice and bed use their original clocks.
    if (V3/e/'game.wav').is_file():
        track,sr=sf.read(V3/e/'game.wav',dtype='int16')
    else:
        lst=OLD/e/'audio/ambient-list.txt'
        if e=='DS05':lst=LOCAL/e/'assembly/ambient-list.txt'
        chunks=[]
        lines=lst.read_text('utf8').splitlines()
        # Some old game WAVs stop up to six frames before their cut.
        # Keep each next cue at its edit timestamp instead of accumulating drift.
        segments=[None]*len(lines)
        if e in {'DS15','DS16','DS17','DS18'}:
            segments=r.load(OLD/e/'edit.json')['segments'][1:-1]
        for line,seg in zip(lines,segments,strict=True):
            part,sr=sf.read(line[6:-1],dtype='int16')
            assert sr==48000
            if seg is not None:
                gap=800*seg['frames']-len(part)
                if gap:
                    assert seg['kind']=='game' and 0<gap<=4800,(e,seg,gap)
                    fade=min(len(part),480)
                    part[-fade:]=(part[-fade:]*np.linspace(1,0,fade)[:,None]).astype('int16')
                    part=np.pad(part,((0,gap),(0,0)))
            chunks.append(part)
        track=np.concatenate(chunks);del chunks
    assert sr==48000 and len(track)==(total-720)*800,(len(track),total)
    for a,b,fn in cuts:
        start=(a-120)*800;end=(b-120)*800
        fade=min(start,len(track)-end,3840)
        if fade:
            track[start-fade:start]=(track[start-fade:start]*np.linspace(1,0,fade)[:,None]).astype('int16')
            track[end:end+fade]=(track[end:end+fade]*np.linspace(0,1,fade)[:,None]).astype('int16')
        track[start:end]=0
        if e=='DS11' and a==dodge.START:
            # Only the full-speed passage has synchronous sound.
            prior,_=sf.read(V3/e/'game.wav',start=(9120-120)*800,frames=288*800,dtype='int16')
            at=(9710+58-120)*800
            part=prior[:175*800].astype('float32')*.50
            part[:3000]*=np.linspace(0,1,3000)[:,None]
            part[-4200:]*=np.linspace(1,0,4200)[:,None]
            track[at:at+len(part)]=part.astype('int16')
    wav=work/'ambient.wav';sf.write(wav,track,48000,subtype='PCM_16');del track
    lst=work/'ambient.txt';lst.write_text(f"file '{wav.as_posix()}'\n",'utf8')
    mix=work/'mix.m4a'
    r.cm.render_episode.mix_prepared_audio(stem(e),ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3',lst,total-720,mix)
    return mix

def mux(src,tag,work,target,total,spans,mix):
    pieces=[]
    def original(a,b):
        if a==b:return
        path=work/f'copy-{a}-{tag}.mp4'
        r.ff('-ss',f'{a/60+.001:.8f}','-i',src,'-an','-map','0:v:0','-c:v','copy','-frames:v',b-a,'-avoid_negative_ts','make_zero','-video_track_timescale','60000',path)
        assert r.packet(path)[0]==b-a
        pieces.append((path,b-a))
    start=0
    for a,b in spans:
        original(start,a)
        pieces.append((work/f'{a}-{tag}.mp4',b-a))
        start=b
    original(start,total)
    lst=work/f'concat-{tag}.txt'
    lst.write_text(''.join(f"file '{p.as_posix()}'\nduration {frames/60:.9f}\n" for p,frames in pieces),'utf8')
    r.ff('-f','concat','-safe',0,'-i',lst,'-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale',60000,'-movflags','+faststart',target)
    assert r.packet(target)[0]==total and r.params(target)==r.params(src)
    for file,_ in pieces:
        if file.name.startswith('copy-') and file.parent==work:file.unlink()

def check_pictures(e,path,work,cuts,total):
    moments=sorted(set(x for a,b,fn in cuts for x in [a-3,a+4,(a+b)//2,b-5,b+3]))
    full=Image.new('RGB',(5*368,235*((len(moments)+4)//5)),'#0b1512')
    draw=ImageDraw.Draw(full)
    with images(path) as grab:
        for j,i in enumerate(moments):
            image=grab(i/60).resize((368,207))
            assert np.asarray(image)[:170].std()>8,(e,i)
            x,y=368*(j%5),235*(j//5)
            full.paste(image,(x,y+25))
            draw.text((x+5,y+3),f'{e}  {i//3600:02}:{i//60%60:02}.{i%60:02}f',font=dodge.font(16),fill='#e8f7ed')
    (work/'qa').mkdir(exist_ok=True);full.save(work/'qa/shots.jpg',quality=93)
    return moments

def build(n,cuts):
    e=f'DS{n:02}';work=TEMP/e;dst=OUTPUT/e
    src=folder(e);master=src/(e+'.clean.mp4')
    work.mkdir(parents=True,exist_ok=True);dst.mkdir(parents=True,exist_ok=True)
    report=dst/'checks.json'
    if report.is_file():
        prior=json.loads(report.read_text('utf8'))
        if prior['cuts']==regions(cuts) and all(sha(dst/k)==v for k,v in prior['hashes'].items()):
            print('previously verified',e,flush=True);return
        raise RuntimeError('Existing reviewed version is different. Use a separate version folder.')
    assert shutil.disk_usage(work).free>4_000_000_000+master.stat().st_size*5
    total,keys=r.packet(master)
    other,subkeys=r.packet(src/(e+'.captioned.mp4'))
    assert total==other
    # Separate keyframe clocks, shared source decode and render.
    pairs=[]
    for x,y,fn in cuts:
        box=[windows(v,[(x,y,fn)])[0] for v in (keys,subkeys)]
        if pairs and any(box[j][0]<=pairs[-1][j][1] for j in (0,1)):
            for j in (0,1):pairs[-1][j][1]=box[j][1]
        else:pairs.append(box)
    spans={tag:[p[j] for p in pairs] for j,tag in enumerate(TAGS)}
    ass=V3/e/'update.ass'
    if not ass.is_file():ass=(LOCAL if n==5 else OLD)/e/'captions/captions.ko.ass'
    assert ass.is_file()
    encode(e,master,work,spans,cuts,ass)
    mix=combine_audio(e,work,cuts,total)
    for tag in TAGS:
        name=f'{e}.{tag}.mp4'
        mux(src/name,tag,work,dst/name,total,spans[tag],mix)
    for lang in ['ko','en']:
        name=f'{e}.{lang}.srt';shutil.copyfile(src/name,dst/name)
    base=RECEIPTS[n-1]
    hashes={k:sha(dst/k) for k in base['hashes']}
    measured=check(dict(base,hashes=hashes),dst)
    assert measured['maxOffsetMs']<=40 and measured['minimumCorrelation']>.63
    shots=check_pictures(e,dst/(e+'.captioned.mp4'),work,cuts,total)
    for tag in TAGS:
        for a,b in spans[tag]:
            r.ff('-threads',3,'-ss',max(0,a/60-.25),'-i',dst/f'{e}.{tag}.mp4','-an','-t',(b-a)/60+.55,'-f','null','-')
    r.save(report,dict(episode=e,hashes=hashes,duration=total/60,frames=total,cuts=regions(cuts),encodedRanges=spans,
                  source=base['hashes'],audio=measured,shots=shots,humanApproved=False,uploaded=False))
    print('validated',e,measured['minimumCorrelation'],len(shots),flush=True)

if __name__=='__main__':
    action=sys.argv[1];plan=edits()
    assert action in ('sample','build')
    for n in [int(i) for i in sys.argv[2:]] or sorted(plan):
        if n in plan:(sample if action=='sample' else build)(n,plan[n])
