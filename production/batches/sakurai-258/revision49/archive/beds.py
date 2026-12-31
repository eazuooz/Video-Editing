"""Align original local backing tracks to archived cuts using their stereo difference."""
from common import *
import soundfile as sf
import numpy as np
from scipy.signal import correlate
SR=48000
def pcm(file):
    return np.frombuffer(run(['-i',file,'-vn','-ar',SR,'-ac','2','-f','f32le','-'],stdout=sp.PIPE).stdout,dtype='f').reshape(-1,2)
def side(x):return x[:,0]-x[:,1]
def fit(x,y):
    j=int(np.argmax(correlate(x,y,'valid',method='fft')))
    seg=x[j:j+len(y)]
    ratio=(seg*y).sum()/max((seg**2).sum(),1e-10)
    sim=(seg*y).sum()/np.sqrt((seg**2).sum()*(y**2).sum()+1e-12)
    return j,float(ratio),float(sim)
def search():
    songs=list((ROOT/'shared/assets/music').rglob('*.mp3'))
    for k,a,b in [('C03',265,280),('C05',128,144),('C08',426,440.6),('C10',311,330),('C11',498,511),('C19',515,552),('G05',0,12),('G15',141,164)]:
        run(['-ss',a,'-i',input_file(k),'-t',b-a,'-vn','-ar',SR,'-ac',2,STAGE/(k+'.wav')])
    result={}
    for s in songs:
        wave=pcm(s);name=s.name
        # Two periods handle excerpts straddling loop boundaries.
        stereo=side(wave)
        xy=np.concatenate((stereo,stereo[:40*SR]))
        down=xy[:len(xy)//8*8].reshape(-1,8).mean(1)
        for k,a,t,l in [('C03',265,269,6),('C05',128,132,8),('C08',426,432.5,7),('C10',311,317,8),('C11',498,504,5.5),('C19',515,521,7.8),('C19b',515,546,3.5),('G05',0,2.15,3),('G15',141,144,16)]:
            x=sf.read(STAGE/(k[:3]+'.wav'),dtype='float32')[0]
            y=side(x[round((t-a)*SR):round((t+l-a)*SR)])
            j,_,_=fit(down,y.reshape(-1,8).mean(1))
            i=max(0,j*8-100)
            j,r,score=fit(xy[i:i+len(y)+200],y)
            if k not in result or result[k]['corr']<score:result[k]=dict(track=str(s),offset=i+j-round(t*SR),level=r,corr=score)
        del wave
    for k,r in result.items():print(k,Path(r['track']).name,r['offset'],round(r['level'],3),round(r['corr'],4))
    write(STAGE/'music-fit.json',result)
if __name__=='__main__':search()
