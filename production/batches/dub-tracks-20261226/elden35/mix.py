"""Cut the fitted narration per Short and put it over that Short's own sound (its mix minus the Korean voice).
usage: mix.py <lang,lang> [episodes] -> output/<lang>/<episode>-<videoId>.<lang>.mp3 and work/mix-<lang>.json"""
import json,subprocess,sys,hashlib
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
O=Path('E:/YamyamProduction/dub-tracks/elden35'); J=json.load(open(O/'jobs/all.json',encoding='utf8')); Bd=json.load(open(O/'beds.json')); SR=48000
only=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
def ff(x,af): return subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',af,'-f','null','-'],input=x.astype('<f4').tobytes(),capture_output=True).stderr.decode('utf8','ignore')
def lufs(x):
    t=ff(x,'ebur128=peak=true'); s=t[t.rindex('Summary:'):]; return float(s.split('I:')[1].split('LUFS')[0]),float(s.split('Peak:')[1].split('dBFS')[0])
for l in sys.argv[1].split(','):
    V,r=sf.read(str(O/f'work/{l}.voice.wav'),dtype='float32'); (O/f'output/{l}').mkdir(parents=True,exist_ok=True); rp=O/f'work/mix-{l}.json'; rep=json.load(open(rp)) if rp.exists() else {}
    for E in J['episodes']:
        e=E['episode']
        if only and e not in only: continue
        b=Bd[e]; d=Path(b['dir']); mix,_=sf.read(str(d/'mix-unmastered.wav'),dtype='float32',always_2d=True); ko,_=sf.read(str(d/'narration-timed.wav'),dtype='float32',always_2d=True); n=len(mix); ko=np.pad(ko[:n,:1],((0,max(0,n-len(ko))),(0,0)))*b['voiceGain']; bed=mix[:n]-ko
        v=V[int(round(E['offset']*r)):int(round((E['offset']+E['duration'])*r))]; v=resample_poly(v,2,1).astype(np.float32)[:n]; v=np.pad(v,(0,n-len(v)))[:,None]
        g=lufs(np.repeat(ko,2,1))[0]-lufs(np.repeat(v,2,1))[0]; x=np.repeat(v*10**(g/20),2,1)+bed   # the new voice as loud as the Korean one was
        gain=-16.6-lufs(x)[0]; ceil=-2.7; f=O/f'output/{l}/{e}-{E["id"]}.{l}.mp3'
        for _ in range(3):
            subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10**(ceil/20):.6f}:level=false:latency=true,aresample=48000','-c:a','libmp3lame','-b:a','192k',str(f)],input=x.astype('<f4').tobytes(),check=True)
            y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2); I,P=lufs(y)
            if -17.6<=I<=-15.6 and P<-1: break
            gain+=-16.6-I; ceil-=max(0,P+1.6)
        rep[e]=dict(id=E['id'],file=f.name,seconds=round(len(y)/SR,3),video=E['duration'],lufs=I,peak=P,voiceGainDb=round(g,1),sha256=hashlib.sha256(f.read_bytes()).hexdigest()); assert abs(len(y)/SR-E['duration'])<.1,(e,len(y)/SR,E['duration'])
    rp.write_text(json.dumps(rep,indent=0)); q=list(rep.values()); print(l,len(q),'files; LUFS',min(a['lufs'] for a in q),'to',max(a['lufs'] for a in q),'peak',max(a['peak'] for a in q),'voice gain',min(a['voiceGainDb'] for a in q),'to',max(a['voiceGainDb'] for a in q))
