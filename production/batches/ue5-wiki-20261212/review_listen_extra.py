"""Collect the rest of the low recognition matches and fastest phrases for listening."""
from course_scope import *
import numpy as np
import soundfile as sf

A=REVIEW/'three-pass-20261229'
OUT=BASE/'delivery'
def collect():
    heard={(k,n) for g in read(A/'listen.json') for k,n,_ in g}
    from course_check import rate
    other=set()
    for k in sorted(ALL):
        for word in read(dest(k)/'asr.json')['items']:
            if rate(k,word)<.83:other.add((k,word['scene']))
        for scene in read(dest(k)/'decoded-qa.json')['audio']['scenes']:
            if scene.get('effectiveSyllablesPerSecond',0)>=7.3:other.add((k,scene['scene']))
    chunks=[];index=[];groups=[]
    def commit():
        if not index:return
        sf.write(A/f'extra-{len(groups)}.wav',np.concatenate(chunks),16000)
        groups.append(index.copy())
        print(len(groups),len(index),sum(len(x) for x in chunks)/16000,flush=True)
        index.clear();chunks.clear()
    for k,n in sorted(other-heard):
        tl=read(dest(k)/'timeline.json')[n-1]
        t=2+tl['start']/60
        file=OUT/k/(k+'.captioned.mp4')
        audio=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-ss',str(t),'-t',str(tl['frames']/60),'-i',str(file),'-vn','-ac','1','-ar','16000','-f','f32le','-'],creationflags=CREATE)
        pcm=np.frombuffer(audio,np.float32)
        assert abs(len(pcm)-tl['frames']/60*16000)<1600
        if sum(len(x) for x in chunks)+len(pcm)>16000*52:commit()
        chunks.extend([pcm,np.zeros(6000,np.float32)])
        index.append([k,n,' '.join(c[1] for c in tl['cues'])])
    commit()
    save(A/'extra-playlist.json',groups)
if __name__=='__main__':
    with hold('listen-extra'):
        collect()
