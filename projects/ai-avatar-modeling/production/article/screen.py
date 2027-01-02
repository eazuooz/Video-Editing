"""Only serve the approved set of local files and the playhead chapter index."""
from pathlib import Path
import sys,os,io,json,base64,html,time,subprocess,re,hashlib
from PIL import Image
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import review as host
from http.server import ThreadingHTTPServer
w=here.parent/'local/studio/edition2'
slug=host.part
movie=slug+'.captioned.mp4'
output=w/'delivery/output'/slug
title='AI로 그림 한 장을 3D 캐릭터로 만드는 법 | 라비가 달라진 아홉 가지 작업'
def read(f):return json.loads(f.read_text(encoding='utf8'))
def clock(seconds):
    seconds=round(seconds)
    return f'{seconds//60:02d}:{seconds%60:02d}'
def frame(source,at,poster):
    b=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(at),'-i',str(source),'-frames:v','1','-f','image2pipe','-vcodec','png','pipe:1'])
    im=Image.open(io.BytesIO(b)).convert('RGB')
    if poster:im=im.resize((1472,828),Image.Resampling.LANCZOS)
    else:im=im.crop((251,95,1669,893)).resize((208,117),Image.Resampling.LANCZOS)
    out=io.BytesIO()
    im.save(out,'JPEG',quality=91)
    return 'data:image/jpeg;base64,'+base64.b64encode(out.getvalue()).decode()
def make(sample=False):
    from timeline import sections
    folder=w/'opening' if sample else w/'edit'
    path=folder if sample else output
    meta=read(folder/'timing.json')
    starts={r['key']:r['first']/60 for r in meta['rows']}
    chapters=[(name,starts[k]) for k,name in sections if k in starts]
    checks=read(folder/'checks.json')
    name='captioned.mp4' if sample else movie
    source=path/name
    for f in ('clean','captioned'):
        with (path/(('' if sample else slug+'.')+f+'.mp4')).open('rb') as stream:
            assert hashlib.file_digest(stream,'sha256').hexdigest()==checks[f]['sha256']
    if not sample:
        for f in ('en','ko'):assert (path/(slug+'.'+f+'.srt')).read_bytes()==(folder/f'captions.{f}.srt').read_bytes()
    poster=path/('clean.mp4' if sample else slug+'.clean.mp4')
    val=dict(TITLE='라비를 3D로 만들기 · 도입부' if sample else title,
             VIDEO=name,META=f'{clock(meta["frames"]/60)}　·　1080p　·　60 fps',POSTER=frame(poster,1.71,True),
             COUNT=f'{len(chapters)}개 구간',FILES='',BUTTONS='')
    if not sample:
        val['FILES']=''.join(f'<a download href="{slug}.{f}">{label}</a>' for f,label in [
         ('captioned.mp4','자막 영상'),('clean.mp4','무자막 영상'),('ko.srt','한국어 자막'),('en.srt','영어 자막')])
    for k,(label,at) in enumerate(chapters):
        text=html.escape(label,quote=True)
        t=at+(9.6 if k==0 else .9)
        image=frame(source,t,False)
        val['BUTTONS']+=f'<button data-name="{text}" data-at="{at:.5f}"><img alt="" src="{image}"><span>{text}<time>{clock(at)}</time></span></button>\n'
    data=(here/'screen.html').read_text(encoding='utf8')
    for k,v in val.items():data=data.replace('@@'+k+'@@',v)
    assert '@@' not in data
    (path/'practice.html').write_text(data,encoding='utf8')
    print(path/'practice.html',flush=True)
def handler(sample=False):
    host.output=w/'opening' if sample else output
    if sample:host.deliverables={'practice.html':'text/html; charset=utf-8','captioned.mp4':'video/mp4'}
    return host.Review
if __name__=='__main__':
    sample='opening' in sys.argv
    if 'serve' in sys.argv:
        assert not sample
        with ThreadingHTTPServer(('127.0.0.1',9389),handler()) as server:
            print('http://127.0.0.1:9389/',flush=True)
            server.serve_forever()
    else:make(sample)
