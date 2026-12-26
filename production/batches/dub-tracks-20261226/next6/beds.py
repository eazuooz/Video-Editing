"""How each finished sound was put together, and the same sound without the Korean voice: beds/<ep>.wav (48 kHz stereo, as long as the uploaded file)."""
import json,subprocess,hashlib
from pathlib import Path
import numpy as np, soundfile as sf
Y=Path('E:/YamyamProduction'); O=Y/'dub-tracks/next6'; G=Path('D:/Github/VideoEditing/projects/gpt-ada-game-dev-claims/production/local/edit'); SR=48000
R=json.load(open('D:/Github/VideoEditing/projects/shorts-four-mechanics/publishing/youtube-upload.json',encoding='utf8'))['items']
I={'m'+r['episode']:dict(video=r['videoId'],master=r['file'].replace('D:\\','E:\\'),sha=r['sha256'],voice=Y/f'shorts-four-mechanics/v1/audio/{r["episode"]}-voice.wav',mix=Y/f'shorts-four-mechanics/v1/audio/{r["episode"]}-mix.wav',srt=Y/f'shorts-four-mechanics/v1/output/{r["episode"]}/ko.srt') for r in R}
I['gem']=dict(video='mshJaNpUacw',master=str(Y/'shorts-gemini-live2d/v1/output/shorts-gemini-live2d.captioned.mp4'),sha='e247186925f16ff7aef369fee4319ad99da167845e63308a7c487293656f6cfe',voice=Y/'shorts-gemini-live2d/v1/audio/narration.wav',mix=Y/'shorts-gemini-live2d/v1/audio/mix.wav',srt=Y/'shorts-gemini-live2d/v1/output/shorts-gemini-live2d.ko.srt')
I['ada']=dict(video='-4CyYLZQLWA',master=str(G/'gpt-ada-game-dev-claims-captioned.mp4'),sha='bbc858d23b2bf73e6bdd54566a01de6727fdae466e5c259717186e10756dfef8',voice=G/'narration-stem.wav',mix=G/'final-mix.wav',srt=G.parent/'delivery/output/gpt-ada-game-dev-claims/gpt-ada-game-dev-claims.ko.srt')
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
db=lambda x:round(float(20*np.log10(np.sqrt((x.astype(np.float64)**2).mean())+1e-12)),1)
def lag(a,b,w=SR*3):   # shift of a against b in samples
    m=min(len(a),len(b),SR*120); n=1<<int(np.ceil(np.log2(2*m))); X=np.fft.rfft(a[:m,0],n)*np.conj(np.fft.rfft(b[:m,0],n)); c=np.fft.irfft(X,n); s=np.r_[c[-w:],c[:w]]; return int(np.argmax(np.abs(s)))-w
B={}
for k,i in I.items():
    ok=hashlib.sha256(open(i['master'],'rb').read()).hexdigest()==i['sha']; M=rd(i['master']); X=rd(i['mix']); V=rd(i['voice']); s=lag(M,X); v=lag(X,V)
    x=np.zeros_like(M); q=min(len(X),len(M)-max(0,s)); x[max(0,s):max(0,s)+q]=X[max(0,-s):max(0,-s)+q]; g=float((M*x).astype(np.float64).sum()/(x.astype(np.float64)**2).sum())
    vv=np.zeros_like(X); q=min(len(V),len(X)-max(0,v)); vv[max(0,v):max(0,v)+q]=V[:q]
    # the voice's gain inside the mix, from the parts where it speaks
    a=float((X*vv).astype(np.float64).sum()/(vv.astype(np.float64)**2).sum()); bed=X-a*vv; on=np.abs(vv[:,0])>.02
    print(k,'sha',ok,'master',round(len(M)/SR,3),'mix',round(len(X)/SR,3),'voice',round(len(V)/SR,3),'mix starts at',round(s/SR,4),'gain',round(20*np.log10(g),2),'left over',db(M-g*x),'of',db(M),'| voice shift',v,'gain',round(a,4),'bed while speaking',db(bed[on]),'silent parts',db(bed[~on]),'voice',db(vv[on]),flush=True)
    B[k]=dict(video=i['video'],master=i['master'],srt=str(i['srt']),mix=str(i['mix']),voice=str(i['voice']),mixStart=s/SR,mixGain=g,voiceShift=v,voiceGain=a,seconds=round(len(M)/SR,3))
json.dump(B,open(O/'beds.json','w'),indent=1)
