"""Verify both final movie streams, the rendered captions and the model-specific source windows."""
import math,subprocess as sp
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from model_build import E,W,e,new,art
import chapters

def pick(values):
    if len(values)<12:
        return '('+'+'.join(f'eq(n\\,{i})' for i in values)+')'
    m=len(values)//2
    return '('+pick(values[:m])+'+'+pick(values[m:])+')'

def decode(path,indices,filtering,shape):
    points=sorted(set(indices))
    graph='select='+pick(points)+','+filtering
    cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','1','-i',str(path),
        '-an','-vf',graph,'-fps_mode','vfr','-f','rawvideo','pipe:1']
    with sp.Popen(cmd,stdout=sp.PIPE) as p:
        try:
            for index in points:
                part=p.stdout.read(math.prod(shape))
                assert len(part)==math.prod(shape),(path,index,len(part))
                yield index,np.frombuffer(part,dtype=np.uint8).reshape(shape)
            assert not p.stdout.read(1) and p.wait()==0
        finally:
            if p.poll() is None:p.terminate()

def text_check():
    rows=e.read(E/'timing.json')['rows']
    chapter_idx=chapters.chapters(rows)
    assert len(rows)==101 and len(chapter_idx)==22
    span={}
    for lang in ('ko','en'):
        chunks=(E/f'captions.{lang}.srt').read_text(encoding='utf8').strip().split('\n\n')
        prev=0.
        for row,chunk in zip(rows,chunks,strict=True):
            i,t,*lines=chunk.splitlines()
            start,end=row['start'],row['end']
            assert start>=prev and end-start>.35 and int(i)==row['i']
            assert t==e.cp.srt_stamp(start)+' --> '+e.cp.srt_stamp(end)
            assert ' '.join(lines)==row[lang] and len(lines)<=2
            for n in (round(start*60)+1,round((start+end)*30),round(end*60)-2):span[n]=row
            prev=end
    assert len(span)==len(rows)*3
    reg=e.cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
    bold=e.cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
    errors=[];flags=[];differences=[]
    for j,(idx,frame) in enumerate(decode(E/'captioned.mp4',span,'crop=1920:204:0:876,format=gray',(204,1920))):
        row=span[idx];g=e.cp.geometry('\n'.join(row['lines_ko']),reg,bold)
        def border(values,center):
            dark=np.flatnonzero(values<220)
            assert values[center]>220 and (dark<center).any() and (dark>center).any(),(idx,row['key'])
            return int(dark[dark<center][-1])+1,int(dark[dark>center][0])-1
        x,right=border(frame[g['y']-876+7],960)
        y,bottom=border(frame[:,x+8],970-876)
        delta=max(abs(x-g['x']),abs(y+876-g['y']),abs(right-x+1-g['width']),abs(bottom-y+1-g['height']))
        # Measure the box independently, then compare pixels in fixed screen coordinates.
        # Chroma ringing can move a threshold crossing by one pixel on a static edge.
        left,top=g['x'],g['y']-876
        region=frame[top+6:top+g['height']-6,left+6:left+g['width']-6]
        if j%3==0:first=region.astype(np.int16)
        drift=float(np.abs(first-region).mean()) if first.shape==region.shape else 255.
        errors.append(delta);differences.append(drift)
        if delta>4 or drift>4 or (region<128).sum()<110:flags.append([row['key'],idx,delta,drift])
    data=dict(lines=len(rows),samples=len(span),maxBoxError=max(errors),pixelDelta=max(differences),flags=flags)
    e.save(E/'text-check.json',data)
    print('captions',str(data)[:440],flush=True)
    assert not flags

def pictures():
    cuts=e.read(E/'cuts.json')
    indices={}
    last=0
    for c in cuts:
        assert c['frame']==last
        for f in [0,c['n']//2,c['n']-1]:indices[last+f]=c
        last+=c['n']
    assert last==e.read(E/'timing.json')['frames']
    assert [p['source'] for p in cuts if Path(p['file']).name.startswith('model-')]==new
    def movie(tag):
        return decode(E/(tag+'.mp4'),indices,'scale=480:270:flags=area,format=rgb24',(270,480,3))
    diff=[];flags=[];stills=[];changes={};windows={}
    for (i,a),(j,b) in zip(movie('clean'),movie('captioned'),strict=True):
        assert i==j
        c=indices[i];key=c['source']
        if isinstance(key,list):key=str(key[0])+' / '+str(key[1])
        delta=float(np.abs(a[:220].astype(np.int16)-b[:220]).mean())
        diff.append(delta)
        if delta>6 or a[:220].std()<4:flags.append([key,i,round(delta,2),a[:220].std()])
        if i==c['frame']+c['n']//2:
            stills.append((key,i,Image.fromarray(b)))
        if key in art.film:
            x,y,w,h=art.film[key][4]
            windows.setdefault(key,[]).append(a[y//4:(y+h)//4,x//4:(x+w)//4].astype(np.int16))
    for k,samples in windows.items():
        shift=[round(float(np.abs(a-b).mean()),2) for a,b in zip(samples,samples[1:])]
        changes[k]=shift
        if len(shift)!=2 or min(shift)<1:flags.append([k,shift])
    assert len(stills)==len(cuts)
    for start in range(0,len(stills),18):
        sheet=Image.new('RGB',(1080,6*223),art.D)
        for j,(key,i,im) in enumerate(stills[start:start+18]):
            x=j%3*360;y=j//3*223
            ImageDraw.Draw(sheet).text((x+1,y),f'{i//3600:02}:{i//60%60:02}  {key}',font=art.font(16,'code'),fill=art.Y)
            sheet.paste(im.resize((357,201),Image.Resampling.LANCZOS),(x,y+20))
        sheet.save(W/f'final-{start//18}.jpg',quality=92)
    info=dict(cuts=len(cuts),samples=len(diff),maxDelta=max(diff),motion=changes,flags=flags)
    e.save(E/'pictures-check.json',info);print(str(info)[:600],flush=True)
    assert not flags

def sound():
    def encoded(tag):
        return sp.check_output(['ffmpeg','-v','error','-i',str(E/(tag+'.mp4')),'-map','0:a','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
    a=encoded('clean');assert a==encoded('captioned')
    levels=e.read(E/'levels.json')
    check=e.read(E/'checks.json')
    assert levels['master']==check['captioned']['sha256']
    rows=levels['rows']
    report=dict(audio=a,minMargin=round(min(q['aac']-q['music'] for q in rows),2),
                maxChange=round(max(abs(a['aac']-b['aac']) for a,b in zip(rows,rows[1:])),2),
                LUFS=check['audio']['input_i'],peak=check['audio']['input_tp'])
    e.save(E/'audio-check.json',report)
    print(str(report),flush=True)
if __name__=='__main__':
    import sys
    for name,run in [('text',text_check),('pics',pictures),('audio',sound)]:
        if len(sys.argv)==1 or name in sys.argv:run()
