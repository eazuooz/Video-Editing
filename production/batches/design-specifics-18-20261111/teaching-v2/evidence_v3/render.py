"""Build changed intervals, replace at independently checked IDR boundaries.
No write operations on the source masters. Retain audio clock and members' ending.
"""
from scenes import *
import re,shutil,traceback,time
from hashlib import sha256
sys.path.insert(0,str(BASE))
import collection_movie as cm
import sequence
from config import load,save,sha
import numpy as np
import soundfile as sf
OUT=WORK/'output'
TEMP=WORK/'temp';TEMP.mkdir(exist_ok=True,parents=True)
os.environ.update(TEMP=str(TEMP),TMP=str(TEMP))
def spawn(args,**opts):
    return subprocess.Popen(list(map(str,args)),creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS,**opts)
def ff(*args):cm.ff('-filter_threads',3,'-filter_complex_threads',3,*args)
def probe(f,*keys):
    return subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',*keys,str(f)],creationflags=subprocess.CREATE_NO_WINDOW)
def packet(f):
    b=probe(f,'-show_packets','-show_entries','packet=pts,flags','-of','csv=p=0')
    l=b.decode().splitlines()
    assert all(int(row.split(',')[0])==j*1000 for j,row in enumerate(l)),f
    return len(l),[j for j,row in enumerate(l) if 'K' in row]
def params(f):
    return json.loads(probe(f,'-show_entries','stream=codec_name,profile,avg_frame_rate,time_base,width,height,nb_frames,extradata_hash','-show_data_hash','SHA256','-of','json'))['streams'][0]
def directory(n):
    z=WORK/f'DS{n:02}';z.mkdir(exist_ok=True);return z
def render(n):
    path=directory(n)/'insert.mp4'
    a,b=RANGES[n]
    if path.exists() and path.stat().st_mtime >= Path(__file__).with_name('scenes.py').stat().st_mtime and params(path)['nb_frames']==str(b-a):return
    print('drawing',n,flush=True)
    dst=path.with_name('draft.mp4')
    # Full 60 fps motion, with the camera and original frame clock preserved.
    args=['ffmpeg','-y','-loglevel','error','-filter_threads',2,'-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',*cm.VENC,dst]
    win=live_window(n);reader=None
    if win:
        start,s,dur,w,h,crop=win
        reader=spawn(['ffmpeg','-v','error','-threads',2,'-filter_threads',2,'-ss',s,'-i',source(n),'-an','-frames:v',round(dur*60),'-vf',crop+f',scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
    p=spawn(args,stdin=subprocess.PIPE)
    try:
        for frame in range(a,b):
            live=None
            if win and start<=frame<start+round(60*dur):
                buf=reader.stdout.read(w*h*3)
                assert len(buf)==w*h*3,(frame,n)
                live=Image.frombytes('RGB',(w,h),buf)
            p.stdin.write(scene(n,(frame-a)/60,live).tobytes())
        p.stdin.close()
        assert p.wait()==0
        if reader:assert reader.wait()==0
        assert packet(dst)[0]==b-a
        dst.replace(path)
    finally:
        for proc in (reader,p):
            if proc and proc.poll() is None:proc.kill()
    print('drawn',n,flush=True)
def run(fn,ns):
    failures=[]
    for n in ns:
        try:fn(n)
        except Exception:
            traceback.print_exc()
            print('ERROR',n,flush=True)
            failures.append(n)
    if failures:raise RuntimeError(f'Failed episodes: {failures}')
if __name__=='__main__' and sys.argv[1]=='draw':run(render,[int(i) for i in sys.argv[2:]] or list(RANGES))


def cueclock(x):
    h,m,s,ms=map(int,re.split(r'[:,]',x))
    return h*3600+m*60+s+ms/1000
def stamp(s,ass=False):
    v=round(s*(100 if ass else 1000));a=100 if ass else 1000
    return (f'{v//a//3600}:{v//a//60%60:02}:{v//a%60:02}.{v%a:02}' if ass else f'{v//a//3600:02}:{v//a//60%60:02}:{v//a%60:02},{v%a:03}')
def cues(path):
    return [a.splitlines() for a in re.split(r'\n\s*\n',path.read_text('utf-8-sig').strip())]
def timestamps(c):return [cueclock(a)for a in c[1].split(' --> ')]
def work(n):
    e=f'DS{n:02}';return (BASE/'local' if n<=2 else OLD)/e
def rms(u):return np.sqrt(np.mean(u*u))
def speech(n):
    w=directory(n);e=w.name
    out=OUT/e;out.mkdir(parents=True,exist_ok=True)
    prior=source(n).parent
    a,b=RANGES[n];window=live_window(n)
    before=work(n);audio=before/('assembly' if n<=2 else 'audio')
    orig=audio/'narration-balanced.wav'
    f=w/'narration.wav'
    text={l:cues(prior/f'{e}.{l}.srt') for l in ('ko','en')}
    ass=(before/'captions/captions.ko.ass').read_text('utf-8-sig')
    edits=[]
    if n in (7,9,12):
        signal,rate=sf.read(orig,dtype='float32')
        for i,((ep,k),pair) in enumerate(lines.items(),1):
            if n!=ep:continue
            t0,t1=timestamps(text['ko'][k-1])
            raw,sr=sf.read(WORK/f'takes/chunks/{i:02}-scene.wav',dtype='float32')
            assert sr==rate==24000
            left=round((t0-2-(.00 if n==9 else .035))*sr)
            right=round((t1-2+.03)*sr)
            gain=min(0.91/max(abs(raw)),float(rms(signal[left:right])/rms(raw)))
            ramp=round(.009*sr)
            raw[:ramp]*=np.linspace(0,1,ramp);raw[-ramp:]*=np.linspace(1,0,ramp)
            place=t0+[.21,.03,.51,.15][i-1]
            start=round((place-2)*sr)
            assert left<=start and start+len(raw)<right
            signal[left-ramp:left]*=np.linspace(1,0,ramp)
            signal[left:right]=0;signal[right:right+ramp]*=np.linspace(0,1,ramp)
            signal[start:start+len(raw)]=raw*gain
            stop=place+len(raw)/rate+.18
            old=f',{stamp(t0,True)},{stamp(t1,True)},'
            assert old in ass,old
            ass='\n'.join(v for v in ass.splitlines() if old not in v)+'\n'
            kr,en=pair
            if n==7:
                kr=kr.replace('이백오십육','256').replace('육십','60').replace('사 점 이칠','4.27')
            for lang,s in [('ko',kr),('en',en)]:
                text[lang][k-1]=[str(k),stamp(place)+' --> '+stamp(stop),*s.splitlines()]
            assert len(kr.splitlines())==2
            head=f',{stamp(place,True)},{stamp(stop,True)},Default,,0,0,0,,'
            width=2*math.ceil((max(font(48).getlength(x) for x in kr.splitlines())+124)/2)
            assert width<=1700
            for j in range(2):
                fg=r'\bord0\shad0\1c&H323C07&' if j==0 else r'\bord3\shad0\1c&HFFFFFF&\3c&H181B16&'
                ass+=f'Dialogue: {j}'+head+rf'{{\an7\pos({960-width//2+(14 if not j else 0)},{897+(14 if not j else 0)})\p1{fg}}}m 0 0 l {width} 0 {width} 146 0 146'+'\n'
            for j,s in enumerate(kr.splitlines()):ass+='Dialogue: 2'+head+rf'{{\an5\pos(960,{939+j*62})\bord0\shad0\b500}}'+s+'\n'
            edits.append(dict(cue=k,original=[t0,t1],new=[place,stop],ko=kr,en=en,levelGain=gain))
        sf.write(f,signal,rate,subtype='FLOAT')
    else:f=orig
    save(w/'speech.json',dict(edits=edits,stem=str(f),hash=sha(f)))
    (w/'update.ass').write_text(ass,'utf8')
    for lang,values in text.items():
        file=out/f'{e}.{lang}.srt'
        if not edits:shutil.copyfile(prior/file.name,file)
        else:file.write_text('\n\n'.join('\n'.join(l)for l in values)+'\n','utf8')
    assert [timestamps(q)for q in text['ko']]==[timestamps(q) for q in text['en']]
    # Rebuild the game bed only where gameplay was replaced. The voice and
    # music retain their original sample positions and ducking.
    left=(a-120)*800;right=(b-120)*800
    lst=audio/'ambient-list.txt'
    wav=w/'game.wav';tmp=w/'all.wav'
    info=load(prior/'checks.json')
    blocks=load(before/('render-plan.json' if n<=2 else 'edit.json'))['segments'][1:-1]
    data=np.zeros((info['bodyFrames']*800,2),dtype=np.int16)
    pos=0
    for blk,file in zip(blocks,lst.read_text('utf8').splitlines(),strict=True):
        size=blk['frames']*800
        samples,sr=sf.read(file[6:-1],dtype='int16')
        assert sr==48000 and samples.shape[1]==2
        use=min(size,len(samples))
        data[pos:pos+use]=samples[:use]
        pos+=size
    assert pos==len(data)
    u=np.zeros_like(data[left:right])
    if window and n in (6,9):
        loc,fromsec,dur,*_=window
        m=(loc-a)*800;count=round(dur*60)*800
        start=round((fromsec-2)*48000)
        u[m:m+count]=data[start:start+count]
        u[m:m+2400]=u[m:m+2400]*np.linspace(0,1,2400)[:,None]
        u[m+count-2400:m+count]=u[m+count-2400:m+count]*np.linspace(1,0,2400)[:,None]
    data[left:right]=u
    data[left-2400:left]=data[left-2400:left]*np.linspace(1,0,2400)[:,None]
    data[right:right+2400]=data[right:right+2400]*np.linspace(0,1,2400)[:,None]
    sf.write(tmp,data,48000,subtype='PCM_16')
    with sf.SoundFile(tmp) as check:
        assert len(check)==pos and all(np.array_equal(data[j:j+96000],check.read(96000,dtype='int16')) for j in range(0,pos,96000))
    del data
    tmp.replace(wav)
    l=w/'ambient.txt';l.write_text(f"file '{wav.as_posix()}'\n",'utf8')
    info=load(prior/'checks.json')
    cm.render_episode.mix_prepared_audio(f,ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3',l,info['bodyFrames'],w/'mix.m4a')
    print('sound',n,flush=True)
if __name__=='__main__' and sys.argv[1]=='sound':run(speech,[int(i) for i in sys.argv[2:]] or list(RANGES))


def splice(n,tag):
    w=directory(n);e=w.name;out=OUT/e
    src=source(n).parent/(e+'.'+tag+'.mp4')
    target=out/src.name
    mix=w/'mix.m4a'
    assert mix.exists()
    total,keys=packet(src);lo,hi=RANGES[n]
    a=max(x for x in keys if x<=lo);b=min(x for x in keys if x>=hi)
    pieces=[];length=0
    def cut(path,index,start,frames):
        if not frames:return
        f=w/(tag+index+'.mp4')
        # Seek slightly after IDR, then copy exactly the remaining frame count.
        ff('-ss',f'{start/60+.001:.6f}','-i',path,'-an','-map','0:v:0','-c:v','copy','-frames:v',frames,'-avoid_negative_ts','make_zero','-video_track_timescale','60000',f)
        assert packet(f)[0]==frames,(f,frames)
        pieces.append(f)
    cut(src,'-intro',0,a)
    # Only re-encode the GOPs intersected by the insert.
    old=source(n)
    args=['-threads',2,'-ss',f'{a/60:.8f}','-i',old,'-i',w/'insert.mp4']
    filters=[];streams=[]
    for i,(idx,begin,end) in enumerate([(0,0,lo-a),(1,0,hi-lo),(0,hi-a,b-a)]):
        if begin==end:continue
        filters.append(f'[{idx}:v]trim=start_frame={begin}:end_frame={end},setpts=PTS-STARTPTS,setsar=1[v{i}]')
        streams.append(f'[v{i}]')
    post=''.join(streams)+f'concat=n={len(streams)}:v=1:a=0,settb=1/60000,setpts=N*1000'
    if tag=='captioned':
        ass=(w/'update.ass').as_posix().replace(':','\\:')
        post+=f",setpts=PTS+{a*1000},ass='{ass}',setpts=PTS-{a*1000}"
    middle=w/(tag+'-interval.mp4')
    ff(*args,'-filter_complex',';'.join(filters+[post+'[cut]']),'-map','[cut]','-an','-frames:v',b-a,*(sequence.VENC+["-color_primaries","unknown","-color_trc","unknown"] if n<=2 else cm.VENC),middle)
    assert packet(middle)[0]==b-a
    if params(src)['extradata_hash']!=params(middle)['extradata_hash']:
        # Preserve the VUI declarations in the master when the insert starts at an IDR.
        fixed=w/(tag+'-vui.mp4')
        ff('-i',middle,'-c:v','copy','-bsf:v','h264_metadata=colour_primaries=2:transfer_characteristics=2',fixed)
        fixed.replace(middle)
    assert params(src)['extradata_hash']==params(middle)['extradata_hash'],(params(src),params(middle))
    pieces.append(middle)
    cut(src,'-end',b,total-b)
    assert len(pieces)==3
    lst=w/(tag+'.txt')
    lst.write_text(''.join("file '"+f.as_posix()+"'\nduration "+f'{length/60:.9f}'+'\n'for f,length in zip(pieces,(a,b-a,total-b))),'utf8')
    ff('-f','concat','-safe',0,'-i',lst,'-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale','60000','-movflags','+faststart',target)
    assert packet(target)[0]==total and params(src)==params(target),(params(src),params(target))
    return (a,b)
def assemble(n):
    w=directory(n);e=w.name
    if not (w/'mix.m4a').exists() or not (w/'insert.mp4').exists():raise RuntimeError('Awaiting renders')
    print('mux',n,flush=True)
    save(w/'splice.json',{tag:splice(n,tag) for tag in ['clean','captioned']})
    print('assembled',n,flush=True)
if __name__=='__main__' and sys.argv[1]=='mux':run(assemble,[int(i) for i in sys.argv[2:]] or list(RANGES))


def final_audio(n):
    w=directory(n);e=w.name
    speech(n)
    if not (w/'splice.json').is_file() or (w/'splice.json').stat().st_mtime < (w/'insert.mp4').stat().st_mtime:
        assemble(n)
    else:
        for tag in ('clean','captioned'):
            film=OUT/e/(e+'.'+tag+'.mp4')
            revised=w/('with-sound-'+tag+'.mp4')
            ff('-i',film,'-i',w/'mix.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale','60000','-movflags','+faststart',revised)
            assert params(film)==params(revised)
            revised.replace(film)
    (w/'mix-ok.txt').write_text(sha(w/'mix.m4a'))
    print('rechecked mix',n,flush=True)
if __name__=='__main__' and sys.argv[1]=='final':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda n:run(final_audio,[n]),[int(i) for i in sys.argv[2:]] or [7,9,12,3,1,8,14,13,11,10,2,6,4]))
