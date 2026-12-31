"""Reconstruct the exact local music bed specified by the original G02 mix proof."""
import hashlib
import numpy as np
import soundfile as sf
from scipy import signal
from common import *

def decode(src,end,loop=False):
    cmd=['-stream_loop','-1'] if loop else []
    pcm=run(cmd+['-i',src,'-vn','-sn','-t',end,'-ar',48000,'-ac',2,'-f','f32le','-'],stdout=sp.PIPE).stdout
    return np.frombuffer(pcm,dtype='<f4').reshape(-1,2)
def remix():
    k='G02'
    for lang in ('ko','en'):subfile(k,lang,cues(k,lang))
    target=STAGE/'G02-master.wav'
    proof=read(ROOT/'projects/animation-exaggeration/production/local/pacing-v3/audio-proof.json')
    song=ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert hashlib.sha256(song.read_bytes()).hexdigest()==proof['bgmSHA256']
    total=round(db[k]['metrics']['duration']*60)*800
    seconds=total/48000
    reference=decode(song,seconds,True)[:total].copy()
    if len(reference)<total:reference=np.pad(reference,((0,total-len(reference)),(0,0)))
    reference*=10**(-28/20)/np.sqrt(np.mean(reference**2))*proof['gain']
    reference*=np.minimum(np.arange(total)/48000,(total-1-np.arange(total))/96000).clip(0,1)[:,None]
    src=decode(input_file(k),seconds)[:total]
    # Mono speech cancels in the side channel. Check the timestamp and gain on both sides of the loop.
    offsets=[]
    for t in [14,90,182,307,362]:
        idx=slice(t*48000,(t+7)*48000)
        side=np.diff(src[idx],axis=1).ravel()
        ref=np.diff(reference[idx],axis=1).ravel()
        corr=signal.correlate(side,ref,method='fft')
        p=corr.argmax()
        offsets.append(int(p-len(ref)+1))
        print('bed alignment',t,offsets[-1],round(float(corr[p]/np.sqrt((side*side).sum()*(ref*ref).sum())),4),round(float(corr[p]/(ref*ref).sum()),4),flush=True)
    assert max(offsets)-min(offsets)<=1 and abs(offsets[0])<4800
    reference=np.roll(reference,int(np.median(offsets)),axis=0)
    # Restore the narrator before gain adjustment. Retain the original bed at the same low level.
    voice=src-reference[:len(src)]
    sf.write(out(k)/'G02.music.flac',reference,48000,subtype='PCM_24')
    sf.write(STAGE/'G02-voice.flac',voice,48000,subtype='PCM_24')
    sf.write(target,voice*10**(4.05/20)+reference[:len(src)],48000,subtype='FLOAT')
    deliver(k,[input_file(k),target],audio='1:a:0',audio_filter='alimiter=limit=0.82:attack=5:release=80:level=disabled:latency=1')
    notes(k,(77.25,'원래 음원의 시간과 크기를 대조한 뒤 반주를 분리하고 목소리만 보강했다.'),(135.1,'공격 신호와 작은 화면에서의 가독성을 순서대로 번역했다.'))
if __name__=='__main__':remix()
