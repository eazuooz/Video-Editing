"""Decode the actual caption track, compare cue changes and keep article frames locally."""
from finish import *
import numpy as np
from PIL import Image, ImageDraw
import re
def srt_check(cues):
    for language in ('ko','en'):
        parts=(E/f'captions.{language}.srt').read_text(encoding='utf8').strip().split('\n\n')
        assert len(cues)==len(parts)
        prev=0
        for i,(c,entry) in enumerate(zip(cues,parts),1):
            index,dates,*lines=entry.splitlines()
            assert int(index)==i and 1<=len(lines)<=2
            assert dates==e.cp.srt_stamp(c['start'])+' --> '+e.cp.srt_stamp(c['end'])
            assert c['start']>=prev and c['end']>c['start']
            assert ' '.join(lines)==c[language]
            prev=c['end']
def plates(cues):
    # Decode selected video frames directly. The bottom band is reserved for words.
    # Measure the encoded bright box, contrast and actual per-cue changes at the start, middle and end.
    span={}
    for i,c in enumerate(cues):
        start=int(round(60*c['start']))
        end=int(round(60*c['end']))
        for f in (start+1,(start+end)//2,end-2):
            span[f]=i
    def selection(ns):
        if len(ns)<10:return '('+'+'.join('eq(n\\,'+str(i)+')' for i in ns)+')'
        j=len(ns)//2
        return '('+selection(ns[:j])+'+'+selection(ns[j:])+')'
    filt='select='+selection(sorted(span))+',crop=1920:194:0:886,format=gray'
    args=['ffmpeg','-nostdin','-loglevel','error','-threads','3','-i',str(E/'captioned.mp4'),'-an','-vf',filt,'-fps_mode','vfr','-pix_fmt','gray','-f','rawvideo','pipe:1']
    regular=e.cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
    heavy=e.cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
    pics=[]; warnings=[];boxerrs=[];dist=[]
    with subprocess.Popen(args,stdout=subprocess.PIPE) as v:
        for j,(n,i) in enumerate(sorted(span.items())):
            raw=v.stdout.read(1920*194)
            im=np.frombuffer(raw,dtype=np.uint8).reshape((194,1920))
            cue=cues[i]
            g=e.cp.geometry('\n'.join(cue['lines_ko']),regular,heavy,(cue.get('emphasis') or {}).get('ko'))
            # Stay within the connected white caption rectangle. The intro logo
            # plate is itself white, separated from this box by its dark outline.
            def interval(a,i):
                stops=np.flatnonzero(a<225)
                assert a[i]>225 and (stops<i).any() and (stops>i).any(),(n,i)
                return int(max(stops[stops<i]))+1,int(min(stops[stops>i]))-1
            left,right=interval(im[g['y']-886+7,:],960)
            top,bottom=interval(im[:,left+9],970-886)
            bbox=[left,top+886,right,bottom+886]
            wanted=[g['x'],g['y'],g['x']+g['width']-1,g['y']+g['height']-1]
            error=int(max(abs(z-w) for z,w in zip(bbox,wanted)))
            boxerrs.append(error)
            if j%3==0:anchor=im.astype('int16')
            diff=float(np.abs(im-anchor).mean())
            dist.append(diff)
            if error>4 or diff>3.5:warnings.append([i+1,n,error,round(diff,4)])
            if j%3==1:pics.append(Image.fromarray(im).resize((593,60),Image.Resampling.LANCZOS))
        assert not v.stdout.read(1) and v.wait()==0
    for group in range(0,len(pics),36):
        batch=pics[group:group+36]
        sheet=Image.new('L',(1248,math.ceil(len(batch)/2)*62),37)
        pen=ImageDraw.Draw(sheet)
        for j,im in enumerate(batch):
            x=(j%2)*624;y=(j//2)*62
            sheet.paste(im,(x+29,y))
            pen.text((x+2,y+25),str(j+group+1),240)
        sheet.save(E/('cue%d.png'%(group//36)))
    result=dict(cues=len(cues),samples=len(span),largestBoxShift=max(boxerrs),largestInCueDrift=round(max(dist),3),warnings=warnings)
    e.save(E/'captions-check.json',result)
    print(result,flush=True)
    assert not warnings
def article(rows):
    article_dir=work/'article';article_dir.mkdir(exist_ok=True)
    for name,key,portion in [('01-blink','half',.76),('02-input','input',.80),('03-measure','number',.28),('04-light','light',.93)]:
        r=next(r for r in rows if r['key']==key)
        n=r['first']+round(r['count']*portion)
        e.ff(['-threads',2,'-ss',n/60,'-i',E/'captioned.mp4','-frames:v',1,'-q:v',1,article_dir/f'{name}.jpg'])
    for f in re.findall(r'!\[.*?\]\(([^)]+)\)',(src/'practical.md').read_text(encoding='utf8')):
        assert Image.open(src/f).size==(1920,1080)
def check():
    r=e.read(E/'timing.json')
    cues=e.read(E/'captions.json')
    summary=e.read(E/'checks.json')
    assert summary['captioned']['sha256']==e.sha(E/'captioned.mp4')
    srt_check(cues)
    assert len([a for a in cues if a['emphasis']])>10
    assert all(' '.join(x['ko'] for x in cues if x['source']==q['key'])==q['ko'] for q in r['rows'])
    hashes=[subprocess.check_output(['ffmpeg','-v','error','-i',str(E/f'{name}.mp4'),'-vn','-c:a','copy','-f','hash','-hash','sha256','pipe:1']) for name in ['captioned','clean']]
    assert hashes[0]==hashes[1]
    print(len(r['rows']),'voice lines',len(cues),'paired KO/EN cues',hashes[0].decode(),flush=True)
    article(r['rows'])
    plates(cues)
if __name__=='__main__': check()
