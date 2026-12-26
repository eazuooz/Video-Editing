"""verify.py <lang,..>: finished files against the uploaded masters: length, time shift of the shared sound, silence at the ends."""
import json,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor as T
import numpy as np
O=Path('E:/YamyamProduction/dub-tracks/elden35'); B=json.load(open(O/'beds.json')); SR=16000
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
M=dict(zip(B,T(6).map(lambda e:rd(B[e]['master']),B)))
for l in sys.argv[1].split(','):
    R=json.load(open(O/f'work/mix-{l}.json')); bad=[]; lag=[]; dl=[]
    Y=dict(zip(R,T(6).map(lambda e:rd(O/f'output/{l}'/R[e]['file']),R)))
    for e in R:
        a,y=M[e],Y[e]; n=1<<int(np.ceil(np.log2(len(a)+len(y)))); X=np.fft.rfft(y,n)*np.conj(np.fft.rfft(a,n)); c=np.fft.irfft(X/(np.abs(X)+1e-9),n); w=SR//2; s=np.r_[c[-w:],c[:w]]; k=int(np.argmax(s))-w; sharp=float(s.max()/np.sqrt((s**2).mean()))
        lag.append(k/SR*1000); dl.append((len(y)-len(a))/SR*1000)
        if abs(k)>SR*.004 or abs(len(y)-len(a))>SR*.09 or sharp<8: bad.append((e,round(k/SR*1000,1),round((len(y)-len(a))/SR,3),round(sharp,1)))
    print(l,len(R),'files; shift ms',round(min(lag),1),'to',round(max(lag),1),'length difference ms',round(min(dl)),'to',round(max(dl)),'look at',bad)
