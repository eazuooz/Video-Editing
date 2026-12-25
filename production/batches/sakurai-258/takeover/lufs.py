"""Loudness of every caption the way listeners notice it: K-weighted energy of its speech, voice alone and full mix.

Run in the batch folder: takeover/lufs.py CODE ... (CODE@old measures the sound kept from before the even voice)."""
import json, sys
from pathlib import Path
import numpy as np, av
from scipy.signal import lfilter
def load(p, rate=48000):
    r=av.AudioResampler('fltp','mono',rate); out=[]
    with av.open(str(p)) as c:
        for f in c.decode(audio=0):
            for g in r.resample(f): out.append(g.to_ndarray()[0])
    return np.concatenate(out)
def k(x):  # BS.1770 filters at 48 kHz
    x=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1.,-1.69065929318241,.73248077421585],x)
    return lfilter([1.,-2.,1.],[1.,-1.99004745483398,.99007225036621],x)
def cap(x):  # mean energy of the 100 ms blocks that are within 15 dB of the caption's own loudest second
    n=4800; e=np.mean(x[:len(x)//n*n].reshape(-1,n)**2,axis=1)+1e-12
    g=np.mean(np.sort(e)[-max(1,min(len(e),6)):]); e=e[e>g*10**-1.5]
    return 10*np.log10(np.mean(e))-.691
st=json.loads(Path('state.json').read_text('utf-8'))
for c in sys.argv[1:]:
    c,_,old=c.partition('@')
    row=st['delivered'].get(c) or st['activeVoice']; T=Path(row['folder']); B=T/'superseded/before-even-voice' if old else T
    clock=json.loads((T/'clock/clock.json').read_text('utf-8'))
    out=[]
    for name,p,shift in (('voice',B/'clock/narration.wav',120),('mix',B/'audio/mix.m4a',0)):
        x=k(load(p)); v=np.array([cap(x[(q['startFrame']-shift)*800:(q['endFrameExclusive']-shift)*800]) for q in clock['cues']])
        d=v-np.median(v); w=np.argsort(d)[:2]
        out.append('%s min %.1f max %+.1f std %.2f'%(name,d.min(),d.max(),d.std())+(' lowest '+', '.join('%.0fs %.1f'%(clock['cues'][i]['startFrame']/60,d[i]) for i in w) if name=='mix' else ''))
    print(c+('(before)' if old else ''),' | '.join(out),flush=True)
