"""Extend the approved lesson without cutting into a spoken line. CPU encoding only."""
import math,os,sys,subprocess as sp,hashlib,time
import model_voice as speech,model_art as art
import lesson,proof,edit as e
from pathlib import Path

W=speech.W
P=speech.P
E=W/'edit'
E.mkdir(parents=True,exist_ok=True)
e.E=proof.E=E
V=speech.old/'edit'
prior={r['key']:r for r in e.read(V/'timing.json')['rows']}
cache=e.read(V/'cuts.json')
voices={k:f for k,_,_,f in speech.all_lines()}
new=[k for _,k,_,_ in speech.inserts()]
assert len(voices)==len(prior)+len(new)
endcard=999
narration={k:t for k,t,en,f in speech.all_lines()}
# Longer words precede the shorter ones that they contain.
written=[
 ('천육백삼십사','1,634'),('천삼백삼십칠','1,337'),('구백삼십구','939'),
 ('이백육십이','262'),('이백육십일','261'),('사십오 도','45도'),
 ('백오십오 픽셀','155픽셀'),('오십구','59'),('다섯 픽셀','5픽셀'),
 ('삼십팔 퍼센트','38%'),('삼 퍼센트','3%'),('가 백이라면','가 100이라면'),
 ('서른여덟','38'),('셋 정도','3 정도'),('일 센티미터','1cm'),
 ('칠백예순한 개','761개'),('구십이 점 사 퍼센트','92.4%'),
 ('삼십오예요','35예요'),('이십오 점 오','25.5'),('구 점 오만큼','9.5만큼'),
 ('허니 닷 빈','honey.bin')]
def doc_text(s):
    for word,number in written:s=s.replace(word,number)
    return lesson.text(s)
def rows(preview=False):
    timeline=[];pos=0
    for i,(key,ko,en,f) in enumerate(speech.all_lines(),1):
        lead=0
        if key in prior:
            row=prior[key]
            lead=round(row['start']*60)-row['first']
            n=row['count']
            duration=round((row['end']-row['start'])*60)
            assert math.ceil(e.sf.info(f).frames/800)==duration
            assert lesson.text(ko)==row['ko'] and en==row['en']
            ko=row['ko']
        else:
            if preview and not f.exists():duration=390
            else:
                info=e.sf.info(f)
                assert info.samplerate==48000 and info.channels==1
                duration=math.ceil(info.frames/800)
            pause=29 if key in ('split','rear','order','profile','visor','bend','tail') else 16
            n=duration+pause
            ko=doc_text(ko)
        timeline.append(dict(i=i,key=key,first=pos,count=n,start=(pos+lead)/60,end=(pos+lead+duration)/60,ko=ko,en=en))
        pos+=n
    return timeline

def picture(k):
    assert k in new
    d=e.sf.info(voices[k])
    n=math.ceil(d.frames/800)+(29 if k in ('split','rear','order','profile','visor','bend','tail') else 16)
    return E/f'model-{k}-{n}.mp4',n

# Motion is evaluated in exact frame time. A still changes only at the annotated cue.
motion={'rings','stack','offset','inset'}
cues={
 'split':[.22],'planes':[.16,.55],'rear':[.35],'anchor':[.30],'floor':[.22,.58],
 'sum':[.32],'round':[.34],'stitch':[.14,.31,.58,.60],'four':[.12,.24,.36],
 'overlay':[.07,.34],'lip':[.16,.60],'ratio':[.32],'smile':[.21],
 'resize':[.24,.48],'switch':[.18],'fit':[.61],'refit':[.20],'bend':[.24],
 'front':[.32],'stalk':[.28],'tail':[.55],
}
def movie(k):
    src,start,end,(x,y,right,bottom),(a,b,u,v),s,t=art.film[k]
    w,h=right-x,bottom-y
    assert abs(w/h-u/v)<.002,(k,w,h,u,v)
    opts=['-framerate','60','-start_number',str(start),'-i',str(e.V/'original'/'%03d.jpg')] if src=='game' else ['-ss',str(start/60),'-i',str(e.S)]
    proc=sp.Popen(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1',*opts,
            '-frames:v',str(end-start+1),'-an','-vf',f'crop={w}:{h}:{x}:{y}:exact=1,scale={u}:{v}:flags=lanczos',
            '-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    try:
        for j in range(start,end+1):
            data=proc.stdout.read(3*u*v)
            assert len(data)==3*u*v,(k,j)
            yield art.Image.frombytes('RGB',(u,v),data),(a,b)
    finally:
        proc.stdout.close()
        if proc.wait():raise RuntimeError(k)
def feed(key,n,write):
    if key in art.film:
        src,start,stop,crop,window,s,t=art.film[key]
        stream=movie(key)
        cur=-1
        for i in range(n):
            p=i/(n-1)
            index=round(min(1,max(0,(p-s)/(t-s)))*(stop-start))
            if index!=cur:
                assert index==cur+1
                patch,place=next(stream)
                slide=art.frame(key,p)
                slide.paste(patch,place)
                buf=slide.tobytes()
                cur=index
            write(buf)
        assert cur==stop-start and next(stream,None) is None
        return
    last=-1
    for i in range(n):
        p=i/(n-1)
        state=i if key in motion else sum(p>x for x in cues.get(key,()))
        if state!=last:
            buf=art.frame(key,max(.00001,p)).tobytes()
            last=state
        write(buf)
def render(k,force=False):
    out,n=picture(k)
    if out.exists() and not force:return
    staging=E/'pending'
    staging.mkdir(exist_ok=True)
    tmp=staging/f'{os.getpid()}-{out.name}'
    print('picture',k,n,flush=True)
    cmd=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1','-f','rawvideo',
        '-pixel_format','rgb24','-video_size','1920x1080','-framerate','60','-i','-','-frames:v',str(n),*lesson.encoder(),str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        feed(k,n,proc.stdin.write)
        proc.stdin.close()
        if proc.wait():raise RuntimeError(k)
    video=e.probe(tmp)[0]
    assert video['r_frame_rate']=='60/1' and int(video['nb_frames'])==n
    tmp.replace(out)
def prepare(watch=False):
    art.prepare()
    while True:
        wait=False
        for k in new:
            if not voices[k].exists():wait=True
            else:render(k)
        if not watch or not wait:break
        time.sleep(8)
def consistent_levels(source,n):
    """Normalize the range before concat. A full-range clip otherwise changes subtitle white."""
    probe=e.probe(source)[0]
    if probe.get('color_range')=='tv' and probe['pix_fmt']=='yuv420p':return source
    assert probe.get('color_range')=='pc' and probe['pix_fmt']=='yuvj420p',source
    name=E/'limited'/(source.stem+'-'+e.sha(source)[:12]+'.mp4')
    if not name.is_file():
        name.parent.mkdir(exist_ok=True)
        temp=name.with_suffix('.tmp.mp4')
        e.ff(['-threads',2,'-i',source,'-vf','scale=in_range=full:out_range=limited:flags=accurate_rnd,format=yuv420p,setparams=range=limited',
              *lesson.encoder(),'-color_range','tv',temp])
        info=e.probe(temp)[0]
        assert (info['pix_fmt'],info.get('color_range'),int(info['nb_frames']))==('yuv420p','tv',n)
        temp.replace(name)
        print('levels',source.name,n,flush=True)
    return name

def assemble(timeline):
    result=[];pos=0
    for row in timeline+[dict(key='credits',i=endcard,count=600)]:
        k=row['key']
        if k in new:
            f,n=picture(k)
            parts=[(f,n,k)]
        else:
            number=99 if k=='credits' else prior[k]['i']
            parts=[(V/c['file'],c['n'],c['source']) for c in cache if c['line']==number]
        assert sum(n for f,n,name in parts)==row['count']
        for f,n,name in parts:
            assert f.exists() and f.stat().st_size>512
            if k not in new:f=consistent_levels(f,n)
            result.append(dict(file=Path(os.path.relpath(f,E)).as_posix(),frame=pos,n=n,source=name,line=row['i']))
            pos+=n
    assert pos==timeline[-1]['first']+timeline[-1]['count']+600
    e.save(E/'cuts.json',result)
    (E/'sequence.txt').write_text(''.join(f"file '{part['file']}'\nduration {part['n']/60:.9f}\n" for part in result),encoding='utf8')
    print(len(result),'clips',pos,'frames',pos/60,flush=True)

def tracks(items):
    e.save(W/'lines.json',[dict(id=r['i'],text=speech.spoken(narration[r['key']])) for r in items])
    e.save(P/'script.json',dict(source='lesson.txt + modeling.txt',fps=60,scenes=items))
    return e.timing(items,voices.__getitem__,lesson.wrap_clause)

def music(t):
    path=e.R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert e.sha(path)=='06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
    voice=E/'narration.wav'
    v=e.db(voice);m=e.db(path)
    gain=-16-float(v['input_i']);mg=-34-float(m['input_i'])
    loops=max(1,math.ceil((t/60-5)/260))
    assert float(e.probe(path)[0]['duration'])>=265
    graph=''.join(f'[{j}:a]aresample=48000,atrim=end=265[m{j}];' for j in range(loops))
    end='m0'
    for j in range(1,loops):
        graph+=f'[{end}][m{j}]acrossfade=d=5:c1=qsin:c2=qsin[s{j}];'
        end=f's{j}'
    graph+=f'[{end}]atrim=end_sample={t*800},volume={mg}dB,afade=in:d=0.40,afade=out:st={t/60-1.6}:d=1.6'
    bed=E/'music.wav'
    e.ff(['-i',path]*loops+['-filter_complex',graph,'-c:a','pcm_s24le',bed])
    assert e.sf.info(bed).frames==t*800
    out=E/'final-mix.wav'
    e.ff(['-i',voice,'-i',bed,'-filter_complex',f'[0:a]pan=stereo|c0=c0|c1=c0,volume={gain-3.01}dB[x];[x][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.813:level=0:attack=5:release=70:latency=1','-ar','48000','-c:a','pcm_s24le',out])
    assert e.sf.info(out).frames==t*800
    result=e.db(out)
    e.save(E/'mix.json',dict(voice=v,music=m,gain=gain,bgmGain=mg,loops=loops,master=result))
    print('Master',result['input_i'],result['input_tp'],flush=True)

def test():
    timeline=rows(True)
    for row in timeline:
        for lang in ['ko','en']:
            f=e.cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
            lines=lesson.wrap_clause(row[lang],f)
            assert lines and len(lines)<=2,row
    assert all((V/c['file']).exists() for c in cache)
    print(len(timeline),'lines',len(new),'new. Estimated seconds',(timeline[-1]['first']+timeline[-1]['count']+600)/60)
if __name__=='__main__':
    job=sys.argv[1]
    if job=='test':test()
    elif job=='redo':
        art.prepare()
        for k in sys.argv[2:]:render(k,True)
    elif job in ('partial','watch','all'):
        prepare(job=='watch')
        if job!='all':sys.exit()
    if job in ('mux','all','audio'):
        items=rows();assemble(items)
        duration=tracks(items);music(duration)
        if job=='audio':sys.exit()
    if job in ('all','render','mux'):
        e.master(e.read(E/'timing.json')['frames'])
    if job in ('all','render','mux','check'):
        e.verify()
        proof.levels(voices.__getitem__)
    if job=='transcribe':proof.check_words(W/'lines.json')
