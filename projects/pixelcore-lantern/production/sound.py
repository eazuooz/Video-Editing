"""Keep voice and ducked music+effects as separate masters."""
from core import *
import soundfile as sf
import sys
sys.path.insert(0,str(R/'production/batches/ue5-wiki-20261212'))
from take_leveling import level
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
def stamp(n):
    m=round(n*1000/60)
    return f'00:{m//60000:02d}:{m//1000%60:02d},{m%1000:03d}'
def rms(a):
    return 10*np.log10(1e-11+np.mean(a*a))
def median(a):
    y=a[:len(a)//960*960].reshape(-1,960)
    db=10*np.log10(np.mean(y*y,axis=1)+1e-10)
    return float(np.median(db[db>db.max()-25]))
def subtitle_rows(c,z,first,stop):
    if not c.get('clause'):return [dict(first=first,stop=stop,ko=c['ko'],en=c['en'])]
    i,j=c['clause']
    a,b=c['ko'][:i].strip(),c['ko'][i:].strip()
    length=lambda s:sum(1.6 if x in '.,?!' else 0 if x==' ' else 1 for x in s)
    unit=len(z)//240
    m=length(a)/(length(a)+length(b))*unit
    # Use a measured pause near the clause boundary, penalizing other syllable gaps.
    power=np.mean(z[:unit*240].reshape(unit,240)**2,axis=1)
    p=np.convolve(power,np.ones(6)/6,'same')
    win=np.arange(max(76,int(m-min(55,unit*.13))),min(unit-78,int(m+min(55,unit*.13))))
    best=win[np.argmin(np.maximum(-52,10*np.log10(p[win]+1e-10))+((win-m)/12)**2)]
    mid=first+round(best*.6)
    return [dict(first=first,stop=mid,ko=a,en=c['en'][:j].strip()),dict(first=mid,stop=stop,ko=b,en=c['en'][j:].strip())]
def timing(partial=False):
    pcm=[np.zeros(120*400,dtype='float32')];starts=120;rows=[];subs=[]
    for k,c in enumerate(script,1):
        name=c['key']
        src=A/(name+'.wav')
        if partial and not src.exists():break
        assert (A/(name+'.txt')).read_text('utf8')==c.get('spoken',c['ko'])
        a,sr=sf.read(src,dtype='float32')
        assert sr==24000 and a.ndim==1 and len(a)>12000
        active=np.flatnonzero(abs(a)>10**(-46/20))
        clip=a[max(active[0]-1120,0):active[-1]+3120].copy()
        before=median(clip)
        z,meta=level(clip,sr)
        z=z.astype('float32')
        # Smooth small changes over a word, preserving syllables, pauses and final consonants.
        from scipy.ndimage import gaussian_filter1d
        chunk=480
        pad=np.pad(z,(0,-len(z)%chunk))
        power=(pad.reshape(-1,chunk)**2).mean(1)
        track=10*np.log10(power+1e-11)
        active=(track>track.max()-25).astype(float)
        smooth=lambda q:gaussian_filter1d(q,11,mode='nearest')
        trend=smooth(track*active)/np.maximum(.001,smooth(active))
        envelope=np.clip((median(z)-trend)*.77,-3.9,3.9)
        z*=10**(np.interp(np.arange(len(z)),(np.arange(len(power))+.5)*chunk,envelope)/20)
        gain=float(np.clip(-23-median(z),-12,12))
        z*=10**(gain/20)
        peak=np.maximum(0,np.abs(z)-.58)
        z=np.sign(z)*(np.minimum(np.abs(z),.58)+.27*np.tanh(peak/.27))
        z[:60]*=np.linspace(0,1,60)
        z[-90:]*=np.linspace(1,0,90)
        mid=len(z)//2
        lead=0
        frames=math.ceil((lead+len(z))/400)+(58 if k==len(script) else 42 if name in ('a12','b13','c11','d08','e09','f10') else 36 if name in ('a07','a10','e02','f06','f07','g02','g04','g05') else 20)
        subs.extend([dict(q,key=name) for q in subtitle_rows(c,z,starts,starts+frames)])
        pcm.append(np.pad(z,(lead,frames*400-len(z)-lead)))
        rows.append(dict(**c,num=k,first=starts,stop=starts+frames,samples=len(z),sha256=sha(src),gainDb=round(float(gain),2),
            sourceMedian=round(before,2),level=round(median(z),2),secondHalfDelta=round(median(z[mid:])-median(z[:mid]),2)))
        starts+=frames
    if partial:return rows,subs
    starts+=600
    pcm.append(np.zeros(600*400,dtype='float32'))
    sf.write(A/'narration.wav',np.concatenate(pcm),24000,subtype='FLOAT')
    for ii,r in enumerate(subs,1):r["num"]=ii
    for lang in ('ko','en'):
        txt=''.join(f"{r['num']}\n{stamp(r['first'])} --> {stamp(r['stop'])}\n{r[lang]}\n\n" for r in subs)
        (O/f'{P.name}.{lang}.srt').write_bytes(txt.encode())
    save(H/'timeline.json',dict(frames=starts,seconds=starts/60,rate=60,cues=rows,subtitles=subs))
    print(starts,'frames',round(starts/60,2),'s',[(r['key'],r['level'],r['secondHalfDelta']) for r in rows])
    return starts,rows

def mix(frames,cues):
    assert sha(M)=='06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
    n=frames*800;dur=frames/60
    fx=np.zeros((n,2),np.float32)
    # Brief water drops, wood tap, a lamp switch and movement noise; not a second music bed.
    rng=np.random.default_rng(32)
    moments=[('a01',.16,'drop'),('a02',.5,'swish'),('a06',.04,'wood'),('a10',.2,'wood'),('b05',.35,'swish'),('b09',.7,'drop'),('b11',.42,'wood'),('b13',.54,'switch'),('c03',.64,'swish'),('c06',.42,'drop'),('c09',.52,'swish'),('d01',.48,'swish'),('d07',.34,'switch'),('e02',.5,'drop'),('e07',.3,'switch'),('f05',.36,'wood'),('f06',.62,'swish'),('g02',.34,'switch'),('g06',.63,'swish'),('g09',.53,'drop')]
    for key,u,kind in moments:
        pos=.48
        cue=next(r for r in cues if r['key']==key)
        j=round(800*(cue['first']+u*(cue['stop']-cue['first'])))
        t=np.arange(14300)/48000
        noise=rng.standard_normal(len(t))
        if kind=='swish':
            a=np.convolve(noise,np.ones(31)/31,'same')*np.sin(np.arange(len(t))/len(t)*np.pi)**2*.058
        elif kind=='drop':
            a=.045*np.sin(2*np.pi*(412*t+3800*t*t))*np.exp(-t*27)*(1-np.exp(-t*460))
        elif kind=='wood':
            a=.034*(np.sin(2*np.pi*350*t)+.6*np.sin(2*np.pi*874*t))*np.exp(-t*46)
        else:
            a=.034*noise*(np.exp(-t*170)+np.where(t>.036,np.exp(-(t-.036)*230),0))
        fx[j:j+len(t)]+=a[:,None]*np.array([1-pos,pos])*1.4
    sf.write(A/'fx.wav',fx,48000,subtype='FLOAT')
    voice=A/'narration.wav'
    met=loud(voice);gain=-16-float(met['input_i'])
    ff('-i',M,'-i',M,'-filter_complex',f'[0:a]aresample=48000[a];[1:a]aresample=48000[b];[a][b]acrossfade=d=4:c1=tri:c2=tri,atrim=end_sample={n},afade=t=in:d=0.6,afade=t=out:st={dur-2}:d=1.94','-c:a','pcm_f32le',W/'music.wav')
    bgmet=loud(W/'music.wav')
    bgGain=-32.5-float(bgmet['input_i'])
    fc=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,asplit=2[vo][key];'
        f'[1:a]volume={bgGain}dB[bg];[bg][key]sidechaincompress=threshold=0.036:ratio=3:attack=16:release=285:makeup=1[duck];'
        f'[duck][2:a]amix=inputs=2:normalize=0,atrim=end_sample={n},asplit=2[bed][b];'
        f'[vo][b]amix=inputs=2:normalize=0,atrim=end_sample={n},alimiter=limit=0.728:level=false:latency=true[mix]')
    ff('-i',voice,'-i',W/'music.wav','-i',A/'fx.wav','-filter_complex',fc,'-map','[mix]','-c:a','pcm_f32le',A/'mix.wav','-map','[bed]','-c:a','pcm_f32le',A/'bed.wav')
    for stem in ['mix','bed']:assert sf.info(A/(stem+'.wav')).frames==n
    shift=0
    for _ in range(3):
        ff('-i',A/'mix.wav','-af',f'volume={shift}dB','-c:a','aac','-b:a','192k',A/'sound.m4a')
        stats=loud(A/'sound.m4a')
        if float(stats['input_tp'])<=-1.5:break
        shift+=-1.92-float(stats['input_tp'])
    assert float(stats['input_tp'])<=-1.5 and -18.5<float(stats['input_i'])<-14
    ff('-i',A/'sound.m4a','-ar','24000','-ac','1','-c:a','pcm_f32le',W/'readback.wav')
    dec=sf.read(W/'readback.wav',dtype='float32')[0];vo=sf.read(voice,dtype='float32')[0]
    bed=sf.read(A/'bed.wav',dtype='float32')[0].mean(1)[::2]
    report=[]
    for c in cues:
        sl=slice(c['first']*400,c['stop']*400)
        v=vo[sl]*10**((gain+shift)/20)
        report.append(dict(id=c['num'],voiceOverBed=round(float(rms(v)-rms(bed[sl])),2),
                           delta=round(float(rms(dec[sl])-rms(v)),2)))
    print('Mix',stats,'bed difference',min(x['voiceOverBed'] for x in report),'max change',max(abs(x['delta']) for x in report))
    save(Q/'mix.json',dict(voice=met,gain=gain,bgm=bgmet,bgmGain=bgGain,trim=shift,measured=stats,bed=loud(A/'bed.wav'),aac=sha(A/'sound.m4a'),detail=report))
if __name__=='__main__':mix(*timing())
