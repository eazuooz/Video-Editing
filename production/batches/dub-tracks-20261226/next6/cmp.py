import json,subprocess,numpy as np
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/next6'); B=json.load(open(O/'beds.json'))
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
db=lambda x:round(float(10*np.log10((x**2).mean()+1e-14)),1)
for e,b in B.items():
    a=rd(b['mix']); m=rd(O/f'temp/ko-{e}.mix.wav'); n=min(len(a),len(m)); print(e,len(a)-len(m),'difference',db(a[:n]-m[:n]),'of',db(a))
