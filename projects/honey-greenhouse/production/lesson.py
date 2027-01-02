"""Build the expanded lesson beside the first cut. Reuse only matching voice and picture takes."""
import os
import math
import subprocess
import sys
from lesson_voice import voicefile, original, work, script, spoken
import lesson_art as art
import edit as e
import proof

folder=work/'edit'
folder.mkdir(exist_ok=True)
e.E=proof.E=folder
oldcuts=e.read(original/'edit/cuts.json')
voices=list(script())
rows_v1=e.read(original/'edit/timing.json')['rows']

def text(ko):
    for a,b in [('깃허브','GitHub'),('클로드 코드','Claude Code'),('노드 제이에스 이십사 버전과 깃','Node.js 24와 Git'),
                ('열아홉 개','19개'),('마흔일곱 개','47개'),('영 점 삼이 초','0.32초'),('이십사 버전','24 버전'),
                ('삼 번','3번'),('숫자 3번','숫자 3'),('열아홉 장','19장'),('초당 예순 장','초당 60장'),
                ('닉시 에프엑스','NixieFX'),('백삼십일','131'),('백사십팔','148'),('백십삼','113'),
                ('버스트라고','Burst라고'),('허니 그린하우스','Honey Greenhouse'),
                ('한번 더','한 번 더'),('로컬이라고','Local이라고'),('이 값을 영으로','이 값을 0으로')]:
        ko=ko.replace(a,b)
    return ko

def wrap_clause(value,font):
    """Prefer a complete clause when both lines still fit at the delivery size."""
    default=e.cp.wrap(value,font)
    if not default or len(default)==1:return default
    boundary=len(default[0])
    choices=[]
    for end in range(1,len(value)-1):
        if value[end]!=' ':continue
        left,right=value[:end],value[end+1:]
        if left.endswith(('.',',','?','!')):priority=0
        elif left.endswith(('게임에서','다시 쓰기까지','각도에서 비교하고','또렷하게 움직입니다.',
                            'game code','foot position','60 frames per second','each elbow',
                            'a helmet','this drawing','open it','the four steps','both views')):priority=80
        else:continue
        if abs(boundary-end)>17:continue
        a,b=font.getlength(left),font.getlength(right)
        if max(a,b)<=e.cp.MAX_WIDTH and min(a,b)>.38*max(a,b):
            choices.append((priority+abs(a-b)*.15,[left,right]))
    lines=min(choices)[1] if choices else default
    assert ' '.join(lines)==value
    return lines

def timing(preview=False):
    out=[]; t=0
    for i,(key,ko,en) in enumerate(voices,1):
        wav=voicefile(key)
        if key.isdigit():
            old=rows_v1[int(key)-1]
            frames=old['count']
            dur=round(60*(old['end']-old['start']))
            assert math.ceil(e.sf.info(wav).frames/800)==dur,(key,wav)
        else:
            dur=math.ceil(e.sf.info(wav).frames/800) if wav.exists() or not preview else 310
            frames=dur+(31 if key in ['target','route','doc','result','lock','ik','bridge','server','retry','restore','apply'] else 15)
        lead=12 if i==1 else 0
        out.append(dict(i=i,key=key,ko=text(ko),en=en,first=t,start=(t+lead)/60,end=(t+lead+dur)/60,count=frames+lead))
        t+=frames+lead
    return out

def prep():
    for idx in [1220,1330]:
        path=work/f'arm-{idx}.jpg'
        if not path.is_file():
            e.ff(['-threads',2,'-ss',idx/60,'-i',e.S,'-vf','crop=760:680:846:80','-frames:v',1,'-q:v',1,path])
    for key,n in [('instant',18),('original',37)]:
        visible=[int(line.split()[0]) for line in (original/key/'time.txt').read_text().splitlines() if 'v=true' in line]
        assert min(visible)==n

def concept(k,p):
    return art.frame(k,p)

# Keyed changes that have distinct visual states. No time-warping of game assets.
steps={'numbers':[0,.15,.42,.65], 'skin':[0,.08,.33], 'readvat':[0,.29,.39,.52,.62], '34':[0,.58], 'logic':[0,.44]}
moving={'method','mesh','result','normal','slide','ik','count','apply'}
# Source, first/end frame, crop area, scaled width/height and destination.
windows={
 'goal':('X',3161,3476,(172,120,1576,820),(1088,566,748,272)),
 'target':('original',5,105,(260,146,1400,750),(1072,574,765,270)),
 'tools':('X',611,729,(674,126,1244,660),(820,435,1015,272)),
 'transfer':('X',1317,1599,(812,0,1034,1080),(602,628,1098,253)),
 'base':('original',0,129,(396,118,1128,599),(1066,566,748,253)),
 'retry':('instant',0,129,(396,118,1128,599),(1066,566,748,253)),
 'restore':('original',0,145,(273,101,1374,730),(1066,566,748,253)),
}

def show_game(key,n,out):
    path=folder/f'page-{key}.png'
    concept(key,.6).save(path)
    src,start,stop,(x,y,w,h),(u,v,a,b)=windows[key]
    media=['-ss',start/60,'-i',e.S] if src=='X' else ['-framerate',60,'-start_number',start,'-i',original/src/'%03d.jpg']
    duration=stop-start
    speed=n/duration if key!='restore' else 1
    repeat=f',loop=loop=-1:size={duration}:start=0' if key=='restore' else ''
    filt=f'[0:v]trim=end_frame={duration},crop={w}:{h}:{x}:{y},scale={u}:{v}:flags=lanczos,setsar=1,settb=1/60000,setpts=N*{speed*1000},fps=60{repeat},tpad=stop_mode=clone:stop_duration=1[v];[1:v][v]overlay={a}:{b}'
    e.ff(['-threads',2,*media,'-loop',1,'-framerate',60,'-i',path,'-filter_complex',filt,'-frames:v',n,*encoder(),out])

def encoder():
    args=e.encoder()
    args[args.index('-threads')+1]='2'
    return args

def paper(key,n,out):
    marks=steps.get(key,[0])
    if key in moving:
        # Geometry changes on a 60 Hz clock, with the same display cadence as the game.
        command=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-frames:v',str(n),*encoder(),str(out)]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
            for i in range(n):
                ff.stdin.write(concept(key,i/max(n-1,1)).tobytes())
            ff.stdin.close()
            if ff.wait():raise RuntimeError(key)
        return
    inputs=[]; chain=''; head='0:v'
    for i,pos in enumerate(marks):
        path=folder/f'page-{key}-{i}.png'
        concept(key, [0,.40,.50,.60,.75][i] if key=='readvat' else pos+.02).save(path)
        inputs+=['-loop',1,'-framerate',60,'-i',path]
        if i:
            label=f'v{i}'
            chain+=f"[{head}][{i}:v]overlay=enable='gte(n,{round(pos*n)})'[{label}];"
            head=label
    chain=['-filter_complex',chain.rstrip(';'),'-map',f'[{head}]'] if chain else []
    e.ff([*inputs,*chain,'-frames:v',n,*encoder(),out])

def ready(rows,finish=False,keys=()):
    prep()
    cuts=[]; total=0
    def add(file,length,source,i):
        nonlocal total
        cuts.append(dict(file=os.path.relpath(file,folder).replace('\\','/'),frame=total,n=length,source=source,line=i))
        total+=length
    for row in rows+[dict(i=99,key='99',count=600)]:
        key=row['key'];n=row['count'];i=row['i']
        if keys and key not in keys:continue
        if key.isdigit() and key!='34':
            clips=[part for part in oldcuts if part['line']==int(key)]
            assert sum(c['n'] for c in clips)==n
            for c in clips:
                src=original/'edit'/c['file']
                assert src.exists()
                add(src,c['n'],c['source'],i)
            continue
        if not finish and not voicefile(key).exists():continue
        if not finish and not key.isdigit():
            # A take may have arrived after we estimated its duration.
            duration=math.ceil(e.sf.info(voicefile(key)).frames/800)
            if duration!=round(60*(row['end']-row['start'])):continue
        dst=folder/f'lesson-{key}-{n}.mp4'
        if not dst.exists() or 'redo' in sys.argv:
            print('Rendering',key,n,flush=True)
            tmp=dst.with_suffix('.working.mp4')
            (show_game if key in windows else paper)(key,n,tmp)
            stream=e.probe(tmp)[0]
            assert int(stream['nb_frames'])==n and stream['r_frame_rate']=='60/1',(key,stream['nb_frames'])
            tmp.replace(dst)
        add(dst,n,key,i)
    if not finish:return
    assert total==rows[-1]['first']+rows[-1]['count']+600
    e.save(folder/'cuts.json',cuts)
    (folder/'sequence.txt').write_text(''.join("file '"+c['file']+"'\nduration %.9f\n"%(c['n']/60) for c in cuts),encoding='utf8')
    print(len(cuts),'cuts',total,'frames',round(total/60,2),'seconds',flush=True)

def timelines(rows):
    e.save(work/'lines.json',[dict(id=i,text=spoken(ko)) for i,(key,ko,en) in enumerate(voices,1)])
    e.save(art.V.parents[1]/'script.json',dict(source='lesson.txt',fps=60,scenes=rows))
    return e.timing(rows,voicefile,wrap_clause)

def boards():
    prep()
    keys=[k for k,_,_ in voices if not k.isdigit() or k=='34']
    for j in range(0,len(keys),12):
        canvas=art.Image.new('RGB',(1440,290*4),'#192726')
        for i,k in enumerate(keys[j:j+12]):
            im=concept(k,.69)
            if k in windows:
                src,s,t,(x,y,w,h),(a,b,u,v)=windows[k]
                if src=='X':
                    still=work/f'ref-{k}.jpg'
                    if not still.exists():e.ff(['-ss',str((s+t)/120),'-i',e.S,'-frames:v',1,'-q:v',1,still])
                else:
                    still=art.crop_game(src,(s+t)//2)
                sample=art.Image.open(still).crop((x,y,x+w,y+h)).resize((a,b),art.Image.Resampling.LANCZOS)
                im.paste(sample,(u,v))
            im.thumbnail((480,270));x=i%3*480;y=i//3*290
            canvas.paste(im,(x,y+20));art.ImageDraw.Draw(canvas).text((x,y),k,fill=art.W)
        canvas.save(work/f'board{j//12}.jpg',quality=91)

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='boards':boards()
    elif stage in ('partial','redo'):ready(timing(True),keys=sys.argv[2:])
    elif stage=='check':e.verify()
    elif stage=='sheets':proof.sheets()
    elif stage=='levels':proof.levels(voicefile)
    elif stage=='asr':proof.check_words(work/'lines.json')
    elif stage=='test':
        prep()
        for k,_,_ in voices:
            if not k.isdigit() or k=='34':
                for p in (0,.18,.41,.59,.77,1):concept(k,p)
        print('graphics OK')
    elif stage in ('all','cuts','audio','render'):
        rows=timing()
        if stage in ('cuts','all'):ready(rows,True)
        if stage in ('audio','all'):
            total=timelines(rows)
            e.mix(total,bed_lufs=-34)
        if stage in ('render','all'):
            e.master(e.read(folder/'timing.json')['frames'])
            e.verify()
    else: raise SystemExit('unknown lesson operation')
