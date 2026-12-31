"""Inputs are the reviewed copies, never the publishing destinations."""
import sys,json, subprocess as sp
from pathlib import Path
from changes import BASE, EN
HERE=Path(__file__).resolve().parents[2]
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE/'audit-20261230'))
from inspect_three import srt
AUDIT=BASE.parent/'sakurai-audit-20261230'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,data):p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
source={'C19pub':'C19','C10b':'C10','C19':'C19local'}
rows={source.get(r['code'],r['code']):r for nm in ['core','archive1','archive2','new'] for r in read(AUDIT/(nm+'.json'))}
db={r['id']:r for r in read(AUDIT/'summary.json')['rows'] if r['rank']<4}
STAGE=BASE/'archive-edit'
STAGE.mkdir(parents=True,exist_ok=True)
def out(k):
    p=BASE/k;p.mkdir(exist_ok=True)
    return p
def input_file(k,clean=False):return Path(rows[k]['file'].replace('.captioned.mp4','.clean.mp4') if clean else rows[k]['file'])
def cues(k,l='ko'):
    return [(a,b,EN.get(k,{}).get(i,t) if l=='en' else t,i) for a,b,t,i in srt(rows[k],l)[0]]
def tc(v):
    sec,ms=divmod(round(v*1000),1000)
    return f'{sec//3600:02}:{sec//60%60:02}:{sec%60:02},{ms:03}'
def wrap(s,limit):
    if len(s)<=limit:return s
    words=s.split()
    candidates=[(' '.join(words[:i]),' '.join(words[i:]))for i in range(1,len(words))]
    if not candidates:return s
    return '\n'.join(min(candidates,key=lambda p:abs(len(p[0])-len(p[1]))))
def subfile(k,lang,lines):
    s='';prev=0
    for j,(a,b,t,*_) in enumerate(lines,1):
        assert a>=prev-.0001 and a<b and t.strip(),(k,j,a,b,t,prev)
        t=wrap(t,26 if lang=='ko' else 47)
        s+=f'{j}\n{tc(a)} --> {tc(b)}\n{t}\n\n';prev=b
    p=out(k)/(k+'.'+lang+'.srt')
    p.write_text(s,encoding='utf8')
    return p
def run(cmd,**kw):
    return sp.run(['ffmpeg','-nostdin','-y','-v','error','-threads','4','-filter_threads','3','-filter_complex_threads','3',*map(str,cmd)],check=True,**kw)
def notes(k,*changes):
    write(out(k)/'changes.json',[dict(at=a,change=txt) for a,txt in changes])
def deliver(k,inputs,graph='',audio='0:a:0',audio_filter='',frames=0):
    dest=out(k)/(k+'.captioned.mp4')
    temp=STAGE/dest.name
    args=[]
    for src in inputs:args+=['-threads',4,'-i',src]
    if graph:args+=['-filter_complex',graph]
    args+=['-i',out(k)/(k+'.en.srt'),'-map','[result]' if graph else '0:v:0','-map',audio,'-map',f'{len(inputs)}:s']
    if graph:
        args+=['-c:v','h264_nvenc','-preset','p3','-tune','hq','-rc','vbr','-cq','16','-b:v','0','-g',120,'-pix_fmt','yuv420p','-fps_mode','cfr','-r','60']
    else:args+=['-c:v','copy']
    if frames:args+=['-t',str(frames/60)]
    if audio_filter:args+=['-af',audio_filter]
    if audio=='0:a:0' and not audio_filter:args+=['-c:a','copy']
    else:args+=['-c:a','aac','-ar','48000','-b:a','256k']
    args+=['-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:a:0','language=kor','-disposition:s:0','0','-movflags','+faststart','-map_metadata','-1',temp]
    print('encode',k,flush=True)
    run(args)
    sys.path.insert(0,str(HERE/'revision49'))
    from mp4_tracks import optional_subtitles
    optional_subtitles(temp)
    temp.replace(dest)
    print('ready',k,dest.stat().st_size,flush=True)
