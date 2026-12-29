# Does the rest get louder when the Korean voice speaks? 300-3400 Hz, 50 ms frames: level of the rest while the voice is on / off, and how closely the rest follows the voice.
import json,glob,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
O='E:/YamyamProduction/dub-tracks/shorts50/'
def one(f):
    s=json.load(open(f,encoding='utf8')); a,r=sf.read(O+f"beds/{s['id']}.master.wav",dtype='float32'); b,_=sf.read(O+f"beds/{s['id']}.bed.wav",dtype='float32'); n=min(len(a),len(b)); a=a[:n].mean(1); b=b[:n].mean(1); fq=np.fft.rfftfreq(n,1/r); w=(fq>300)&(fq<3400); v=np.fft.irfft(np.fft.rfft(a-b)*w,n); b=np.fft.irfft(np.fft.rfft(b)*w,n); k=r//20
    d=lambda x:20*np.log10(np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1))+1e-6)
    V,B=d(v),d(b); on=V>np.percentile(V,95)-20; off=V<np.percentile(V,95)-35; md=lambda x:float(np.median(x)) if len(x)>5 else float('nan')
    return s['episode'],round(md(V[on]),1),round(md(B[on]),1),round(md(B[off]),1),round(float(np.percentile(B[on],95)),1),round(float(((V[on]-V[on].mean())*(B[on]-B[on].mean())).mean()/(V[on].std()*B[on].std()+1e-9)),2)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as x: R=list(x.map(one,sorted(glob.glob(O+'src/s*.json'))))
    print('episode voice | rest while speaking | rest in pauses | loudest rest while speaking | follows the voice')
    for r in sorted(R,key=lambda r:r[1]-r[4]): print(*r,'  margin of the loudest',round(r[1]-r[4],1))
