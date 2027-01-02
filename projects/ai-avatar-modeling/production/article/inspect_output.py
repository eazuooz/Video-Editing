"""Verify actual encoded pictures, caption bars and sound alongside the local source record."""
from picture import *
import subprocess as sp,hashlib
from pathlib import Path

def frames(folder,points,filters,width,height,bands):
    def selection(a):
        if len(a)<10:return '('+'+'.join('eq(n\\,'+str(i)+')' for i in a)+')'
        mid=len(a)//2
        return '('+selection(a[:mid])+'+'+selection(a[mid:])+')'
    numbers=sorted(set(points))
    graph='select='+selection(numbers)+','+filters
    command=['ffmpeg','-nostdin','-v','error','-filter_threads','2','-threads','2','-i',str(folder/'captioned.mp4'),'-an','-vf',graph,'-fps_mode','vfr','-f','rawvideo','pipe:1']
    with sp.Popen(command,stdout=sp.PIPE) as reader:
        try:
            for i in numbers:
                b=reader.stdout.read(width*height*bands)
                assert len(b)==width*height*bands,(i,len(b))
                yield i,np.frombuffer(b,dtype='uint8').reshape((height,width,bands)).squeeze()
            assert not reader.stdout.read(1) and reader.wait()==0
        finally:
            if reader.poll() is None:reader.terminate()

def captions_check(folder):
    cues=read(folder/'captions.json')
    span={}
    for lang in ('ko','en'):
        parts=(folder/f'captions.{lang}.srt').read_text(encoding='utf8').strip().split('\n\n')
        assert len(cues)==len(parts)
        end=0
        for i,(q,part) in enumerate(zip(cues,parts)):
            n,t,*txt=part.splitlines()
            assert q['start']>=end and q['end']>q['start']+.34
            assert int(n)==i+1 and ' '.join(txt)==q[lang] and 1<=len(txt)<=2
            assert t==e.cp.srt_stamp(q['start'])+' --> '+e.cp.srt_stamp(q['end'])
            end=q['end']
            a,b=(round(q[k]*60) for k in ('start','end'))
            for f in (a+1,(a+b)//2,b-2):span[f]=i
    assert len(span)==len(cues)*3
    regular=e.cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
    heavy=e.cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
    drift=[];errors=[];flags=[];pics=[]
    for j,(frame,v) in enumerate(frames(folder,span,'crop=1920:140:0:908,format=gray',1920,140,1)):
        q=cues[span[frame]]
        g=e.cp.geometry(q['ko'],regular,heavy,q['emphasis'].get('ko'))
        def limits(line,p):
            dark=np.flatnonzero(line<225)
            assert line[p]>225 and (dark<p).any() and (dark>p).any(),(frame,p)
            return int(dark[dark<p][-1])+1,int(dark[dark>p][0])-1
        x,r=limits(v[g['y']-908+7],960)
        y,b=limits(v[:,x+9],970-908)
        error=max(abs(x-g['x']),abs(y+908-g['y']),abs(r-x+1-g['width']),abs(b-y+1-g['height']))
        if j%3==0:ref=v.astype('int16')
        movement=float(np.abs(v-ref).mean())
        errors.append(error);drift.append(movement)
        if error>4 or movement>3.5 or (v[y+10:b-10,x+12:r-12]<128).sum()<100:flags.append([q['number'],frame,error,movement])
        if j%3==1:pics.append(Image.fromarray(v).resize((605,44),Image.Resampling.LANCZOS))
    for start in range(0,len(pics),50):
        chunk=pics[start:start+50]
        sheet=Image.new('L',(1280,46*math.ceil(len(chunk)/2)),30)
        for j,pic in enumerate(chunk):
            x,y=(j%2)*640,(j//2)*46
            ImageDraw.Draw(sheet).text((x+2,y+17),str(start+j+1),240)
            sheet.paste(pic,(x+33,y))
        sheet.save(folder/f'cue-sheet-{start//50}.png')
    result=dict(cues=len(cues),samples=len(span),maxBoxError=max(errors),maxInCueDrift=round(max(drift),3),flags=flags)
    save(folder/'captions-check.json',result)
    print('captions',str(result)[:400],flush=True)
    assert not flags

def shots_check(folder):
    rows=read(folder/'timing.json')['rows']
    cuts=read(folder/'cuts.json')
    seen=list(dict.fromkeys(c['block'] for c in cuts))
    if folder==E:assert seen==list(index)
    shots={}
    for j,c in enumerate(cuts):
        n=c['n'];first=c['frame'];last=first+n-1
        assert c['asset']==index[c['block']]['file']
        assert first==(cuts[j-1]['frame']+cuts[j-1]['n'] if j else 0)
        for n in (first,first+n//2,last):shots[n]=j
    for row in rows:
        shots[round(30*(row['start']+row['end']))]=max(i for i,c in enumerate(cuts) if c['line']<=row['i'])
    photos=[];errors=[];flags=[];active=-1
    for f,arr in frames(folder,shots,'scale=416:234:flags=lanczos,format=rgb24',416,234,3):
        j=shots[f];c=cuts[j]
        k=groupkey(c['source'])
        if active!=j:
            active=j
            still=stills/f"{k}-{c['source']}.png"
            art=np.asarray(Image.open(still).convert('RGB').resize((416,234),Image.Resampling.LANCZOS)).astype('int16')
        hh=19 if specs[k][1]=='clip' else 195
        err=float(np.abs(art[:hh]-arr[:hh]).mean())
        errors.append(err)
        if err>12:flags.append([f,c['source'],round(err,2)])
        if f==c['frame']+c['n']//2:
            photos.append((c['source'],f,Image.fromarray(arr)))
    assert len(photos)==len(cuts)
    for start in range(0,len(photos),24):
        chunk=photos[start:start+24]
        sheet=Image.new('RGB',(4*321,math.ceil(len(chunk)/4)*199),BG)
        for j,(key,frame,im) in enumerate(chunk):
            x,y=j%4*321,j//4*199
            ImageDraw.Draw(sheet).text((x+2,y+1),f'{key}   {frame//3600:02d}:{frame//60%60:02d}',fill=SUN)
            sheet.paste(im.resize((318,179),Image.Resampling.LANCZOS),(x,y+17))
        sheet.save(folder/f'shots-{start//24}.jpg',quality=93)
    result=dict(cuts=len(cuts),samples=len(shots),sourceOrder=seen,maxDelta=round(max(errors),3),flags=flags)
    save(folder/'pictures-check.json',result)
    print('pictures',str(result)[:420],flush=True)
    assert not flags

def sound(folder):
    def audio_hash(video):
        return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(video),'-map','0:a','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
    a,b=[audio_hash(folder/(name+'.mp4')) for name in ['clean','captioned']]
    assert a==b
    levels=read(folder/'levels.json')
    checks=read(folder/'checks.json')
    assert levels['master']==checks['captioned']['sha256']
    gain=[row['aac']-row['music'] for row in levels['rows']]
    diff=[abs(x['aac']-y['aac']) for x,y in zip(levels['rows'],levels['rows'][1:])]
    m=dict(audio=a,margin=round(min(gain),2),largestJoin=round(max(diff),2),integrated=checks['audio']['input_i'],truePeak=checks['audio']['input_tp'])
    save(folder/'sound-check.json',m)
    print(m,flush=True)
    assert float(m['truePeak'])< -1.0 and -18<float(m['integrated'])< -14 and min(gain)>8 and max(diff)<3

if __name__=='__main__':
    folder=w/'opening' if 'opening' in sys.argv else E
    checks=read(folder/'checks.json')
    for name in ['captioned','clean']:assert e.sha(folder/(name+'.mp4'))==checks[name]['sha256']
    shots_check(folder)
    captions_check(folder)
    sound(folder)
