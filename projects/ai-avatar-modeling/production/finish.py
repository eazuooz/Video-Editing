"""Reproducible assembly, using the channel encoder, brand inserts and soundtrack."""
from record import *
from plates import film, measurements
import math,subprocess
import edit as e
import proof
import subtitles

E=work/'edit'
E.mkdir(parents=True,exist_ok=True)
e.E=proof.E=E
common=hh/'local/tutorial/edit'
ids={a['line']:a for a in e.read(common/'cuts.json') if a['line'] in (4,99)}
def caption(s):
    for a,b in [('트리포','Tripo'),('깃허브','GitHub'),('캐러쿠루라는','Charakuru라는'),('코덱스','Codex'),('35도','35°')]:
        s=s.replace(a,b)
    return s

def wrap(value,font):
    base=e.cp.wrap(value,font)
    if not base or len(base)==1:return base
    variants=[]
    for i,c in enumerate(value):
        if c!=' ':continue
        a,b=value[:i],value[i+1:]
        if a.endswith(('.',',','?','!')):rank=0
        elif a.endswith(('먼저','때는','where','단계에서','만들었죠.','만들고','선택하고','합니다.','다음','그림을','위치에','보관하고','비춰','outlines','the shape','picture','kit','reference','the same','proportions','model','an eye','from the front','the camera','blink','the picture','skin','even halfway','the kit','and then')):rank=1
        else:continue
        w,h=font.getlength(a),font.getlength(b)
        if max(w,h)<=e.cp.MAX_WIDTH and min(w,h)>.385*max(w,h):
            variants.append((rank*100+abs(i-len(base[0])),[a,b]))
    return min(variants)[1] if variants else base

def timing(require=False):
    t=0;out=[]
    for i,(key,ko,en) in enumerate(script(),1):
        v=voicefile(key);lead=12 if i==1 else 0
        if not v.exists() and require:raise FileNotFoundError(v)
        length=math.ceil(e.sf.info(v).frames/800) if v.exists() else 333
        gap=31 if key in ['promise','input','base','kitfile','switch','clayturn','mid','explode','half','number','ortho','save','swing','fix','final'] else 15
        if key=='recap':gap=max(59,600-length)
        if key=='04':gap=ids[4]['n']-length
        assert gap>=0
        n=length+lead+gap
        out.append(dict(i=i,key=key,ko=caption(ko),en=en,first=t,start=(t+lead)/60,end=(t+lead+length)/60,count=n))
        t+=n
    return out

def validate():
    regular=e.cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
    bold=e.cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
    for r in timing():
        for lang in ('ko','en'):
            lines=wrap(r[lang],regular)
            assert lines and ' '.join(lines)==r[lang],(r['i'],r[lang])
            geometry=e.cp.geometry('\n'.join(lines),regular,bold)
    e.save(work/'measurements.json',measurements())
    subtitles.emit(timing(),None,e.cp,wrap)
    print('Caption fit checked and measurements verified.')

room=root/'projects/ai-3d-lofi-gaming-room/production/local/living-room-v11/walk-source/unity-native-clean.mp4'
def walking_clip(n):
    stream=e.probe(room)[0]
    assert (stream['width'],stream['height'],stream['r_frame_rate'])==(1920,1080,'60/1')
    command=['ffmpeg','-nostdin','-loglevel','error','-threads','1','-ss','4.4','-i',str(room),'-vf','crop=862:612:280:310','-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    with subprocess.Popen(command,stdout=subprocess.PIPE) as decoder:
        for _ in range(n):
            yield e.Image.frombytes('RGB',(862,612),decoder.stdout.read(862*612*3))
        assert decoder.wait()==0

def render(key,n,file):
    ff=e.encoder()
    ff[ff.index('-threads')+1]='2'
    command=['ffmpeg','-nostdin','-loglevel','error','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-frames:v',str(n),*ff,str(file)]
    with subprocess.Popen(command,stdin=subprocess.PIPE,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0)) as proc:
        walk_end=241
        if key=='input':
            from plates import Board
            walk=walking_clip(walk_end)
            plate=Board(film(key,0))
            plate.rect(959,146,903,99,e.D)
            plate.txt(1414,199,'로파이 방에서 걷는 모습',41,e.M,800,'c')
        for i in range(n):
            if key=='input' and i<walk_end:
                frame=plate.im
                frame.paste(next(walk),(983,252))
                if i==walk_end-1:assert next(walk,None) is None
            else:
                phase=i/(n-1) if key!='input' else (i-walk_end)/(n-walk_end-1)
                frame=film(key,phase)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError(key)

def assemble(finish,selected=(),redo=False):
    rows=timing(finish)
    cuts=[]
    for r in rows+[dict(i=99,key='99',count=600,first=rows[-1]['first']+rows[-1]['count'])]:
        i,key,n=r['i'],r['key'],r['count']
        if selected and key not in selected:continue
        if key.isdigit():
            file=common/ids[i]['file']
            assert file.exists() and ids[i]['n']==n
        else:
            if not voicefile(key).exists():continue
            if math.ceil(e.sf.info(voicefile(key)).frames/800)!=round((r['end']-r['start'])*60):continue
            file=E/f'shot-{key}-{n}.mp4'
            if not file.is_file() or redo:
                scratch=file.with_suffix('.part.mp4')
                print(time.strftime('%H:%M:%S'),i,key,n,flush=True)
                render(key,n,scratch)
                stream=e.probe(scratch)[0]
                assert stream['r_frame_rate']=='60/1' and int(stream['nb_frames'])==n
                scratch.replace(file)
        cuts.append(dict(file=os.path.relpath(file,E).replace('\\','/'),frame=r['first'],n=n,source=key,line=i))
    if not finish:return
    t=sum(c['n'] for c in cuts)
    assert len(cuts)==len(rows)+1 and t==rows[-1]['first']+rows[-1]['count']+600
    e.save(E/'cuts.json',cuts)
    (E/'sequence.txt').write_text(''.join("file '"+c['file']+"'\nduration %.9f\n"%(c['n']/60) for c in cuts),encoding='utf8')
    e.save(work/'lines.json',[dict(id=i,text=spoken(ko)) for i,(key,ko,en) in enumerate(script(),1)])
    assert t==e.timing(rows,voicefile,wrap)
    cues=subtitles.emit(rows,E,e.cp,wrap)
    e.save(E/'captions.json',cues)
    e.save(E/'timing.json',dict(rows=rows,frames=t))
    e.save(src/'script.json',dict(source='lesson.txt',fps=60,scenes=rows,cues=cues))
    print(t,'frames',t/60,'seconds',flush=True)
    return t
if __name__=='__main__':
    command=sys.argv[1]
    if command=='asr':proof.check_words(work/'lines.json')
    if command=='verify':e.verify();proof.levels(voicefile);proof.sheets()
    if command in ('test','ready','redo','deliver','track','wait'):
        validate()
        if command=='wait':
            last=None
            while not (work/'hold').is_file():
                assemble(False)
                missing=[k for k,_,_ in script() if not voicefile(k).exists()]
                if not missing:break
                if last!=missing[0]:
                    print('waiting for',missing[0],flush=True)
                    last=missing[0]
                time.sleep(5)
        if command in ('ready','redo'):assemble(False,sys.argv[2:],command=='redo')
        if command in ('deliver','track','wait') and not (work/'hold').is_file():
            t=assemble(True)
            e.mix(t,bed_lufs=-34)
            if command!='track':
                e.master(t)
                e.verify()
                proof.levels(voicefile)
                proof.sheets()
