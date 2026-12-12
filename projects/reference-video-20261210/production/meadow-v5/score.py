"""An original 80 BPM nocturne for the 600 second program, with no external samples."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'unreal-cinematic-v2'))
from audio_revision import ff,measure,save,W
out=W.parent/'meadow-v5/audio'
src=W/'audio'
rate=24000
beat=.75
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

@lru_cache(None)
def voice(kind,n,d):
    t=np.arange(int(d*rate))/rate
    f=440*2**((n-69)/12)
    p=2*np.pi*f*t
    sin=np.sin
    rng=np.random.default_rng(3762+n)
    if kind=='cloud':
        v=(sin(p*.997)+sin(p*1.003)+.37*sin(2*p)+.19*sin(3*p*1.002)+.075*sin(5*p))/2
        v*=np.minimum(1,t/.54)*np.minimum(1,(d-t)/1.45)*(.91+.09*sin(t*4.5))
    elif kind=='keys':
        v=sin(p+.25*sin(p*2)*np.exp(-t*6))+.27*sin(p*2.004)+.13*sin(p*3.01)
        v*=np.minimum(t/.014,1)*np.exp(-t*1.94)
    elif kind=='bass':
        v=(sin(p)+.54*sin(p*2)+.20*sin(p*3))*np.exp(-t*.88)*np.minimum(t/.024,1)
    elif kind=='bell':
        v=(sin(p+.75*np.exp(-t*8)*sin(3*p))+.15*sin(2.01*p))*np.minimum(1,t/.008)*np.exp(-t*3.2)
    elif kind=='kick':
        v=sin(2*np.pi*(49*t+3.7*(1-np.exp(-t*36))))*np.exp(-t*10)*np.minimum(1,t/.004)
    else:
        noise=rng.normal(0,1,len(p))
        if kind=='hat':v=signal.sosfilt(signal.butter(2,6300,'highpass',fs=rate,output='sos'),noise)*np.exp(-t*42)
        else:v=(signal.sosfilt(signal.butter(2,[900,4300],'bandpass',fs=rate,output='sos'),noise)*.57+.31*sin(2*np.pi*194*t))*np.exp(-t*18)
        v*=np.minimum(t/.005,1)
    return np.float32(v*np.minimum((d-t)/.055,1))

def compose():
    music=np.zeros((rate*605,2),np.float32)
    def note(pos,kind,n,length,amp,pan=0):
        x=round(pos*beat*rate);v=voice(kind,n,length)
        music[x:x+len(v)]+=v[:,None]*np.float32([amp*(1-pan),amp*(1+pan)])
    chords=[(38,[53,57,60,64]),(34,[53,57,60,62]),(41,[53,57,60,67]),(36,[52,55,62,67]),(31,[53,58,62,69]),(33,[52,55,60,64]),(36,[55,58,62,64]),(38,[53,57,62,65])]
    parts=[[0,1,2,3,0,1,4,5],[1,3,0,7,1,5,4,3],[4,5,0,3,1,4,5,0],[2,6,1,5,4,3,0,0]]
    for bar in range(200):
        phrase=bar//8; part=[0,0,1,0,2,1,0,3,2,1,0,1,2,3,0,2,1,3,0,2,1,0,3,1,2][phrase]
        root,notes=chords[parts[part][bar%8]]
        base=bar*4
        for j,n in enumerate(notes):
            note(base+j*.024,'cloud',n,4.33,.09,[.20,-.32,.43,-.16][j])
            note(base+j*.041,'keys',n,2.7,.063,[0,.18,-.22,.12][j])
        note(base,'bass',root,1.61,.225)
        if bar not in (0,199) and phrase not in (5,13,15):
            note(base+2.48,'bass',root if bar%2 else root+7,1.1,.142)
        if (bar%4!=3 or part==1) and bar<198:
            for j,b in enumerate([[1.5,2.5,3.5],[.5,1.5,2.75],[1,2.5,3.0],[.75,1.5,3.5]][part]):
                n=notes[([2,1,3,0,1,2,0,3][bar%8]+j)%4]+12
                note(base+b,'bell',n,1.85,.049 if j!=1 else .035,.29*(-1)**j)
                note(base+b+.75,'bell',n,1.9,.013,-.44*(-1)**j)
        if 5<=bar<196 and phrase not in (6,11,15,19):
            for b in [0,2.5] if bar%2 else [0,1.5,2.5]:note(base+b,'kick',0,.46,.277)
            for b in [1.02,3.02]:note(base+b,'rim',bar%3,.29,.077,.065)
            for i in range(8):
                if i%2 or part==2:note(base+i*.5+.028*(i%2),'hat',i,.154,.052 if i%2 else .021,.26*(-1)**(i//2))
    for d in [.137,.31,.567]:
        k=int(d*rate);music[k:]+=.113*music[:-k,::-1]
    music=signal.sosfilt(signal.butter(2,33,'highpass',fs=rate,output='sos'),music,axis=0).astype('float32')
    sf.write(out/'night-circuit.wav',music/max(1,np.max(np.abs(music))*1.12),rate,subtype='PCM_24')

def mix():
    mfile=out/'night-circuit.wav'
    receipt=json.loads((src/'mix-receipt.json').read_text('utf8'))
    assert sha(src/'final-mix.wav')==receipt['sha256']
    track=measure(mfile)
    target=-28.5
    gain=10**((target-float(track['input_i']))/20)
    old,sr=sf.read(src/'final-mix.wav',dtype='float32')
    speech,_=sf.read(src/'voice-aligned.wav',dtype='float32')
    assert len(old)==36077*800 and sr==48000
    n=len(old)
    x=np.arange((n+479)//480)/100
    env=np.minimum(1,np.minimum(x/2.3,(599.92-x)/8)).clip(0,1)
    for row in receipt['cuts']:
        a=row['start'];b=a+row['duration']
        env*=np.clip(np.maximum(a-x,x-b)/1.85,0,1)
    rms=np.sqrt(np.mean(np.pad(speech[:,0],(0,len(env)*480-n)).reshape(-1,480)**2,axis=1))
    active=ndimage.maximum_filter1d(rms,31)>.018
    env*=ndimage.gaussian_filter1d(np.where(active,.53,1.),13)
    bed=signal.resample_poly(sf.read(mfile,dtype='float32')[0],2,1,axis=0)[:n]
    for start in range(0,n,sr*5):
        stop=min(n,start+sr*5)
        bed[start:stop]*=np.interp(np.arange(start,stop)/sr,x,env*gain).astype('float32')[:,None]
    sf.write(out/'ducked.wav',bed,sr,subtype='PCM_24')
    old+=bed
    assert np.max(np.abs(old))<.92
    sf.write(out/'mix.wav',old,sr,subtype='PCM_24')
    ff(['-i',out/'mix.wav','-c:a','aac','-b:a','256k',out/'mix.m4a'])
    final=measure(out/'mix.m4a')
    print(final,flush=True)
    assert -17.5<float(final['input_i'])<-14.9 and float(final['input_tp'])<-1.
    save(out/'levels.json',dict(title='Night Circuit',originalScore=True,source='production/meadow-v5/score.py',audioBaseline=receipt['sha256'],voiceGainChangeDb=0,tts=False,gameOnlyIntervals=receipt['cuts'],musicTarget=target,duckedMusic=measure(out/'ducked.wav'),final=final,excerpt=measure(out/'mix.m4a',350,45),frames=36077,aacHash=ff(['-v','error','-i',out/'mix.m4a','-map','0:a','-c','copy','-f','hash','-hash','sha256','pipe:2']).strip()))
if __name__=='__main__':
    if 'mix' not in sys.argv:compose()
    mix()
