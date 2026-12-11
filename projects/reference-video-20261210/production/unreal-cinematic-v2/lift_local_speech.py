"""Bounded gain automation for measured weak speech; no time/pitch changes."""
import json,shutil,hashlib
from pathlib import Path
import numpy as np,soundfile as sf
from audio_revision import W,OLD,OUT,save,measure,ff

def main():
    plan=[('R04',4.7,6.0,3.5),('R07',7.62,8.42,3.5),('R09',14.14,14.86,4.),('R19',14.86,19.02,7.),('R23',3.2,4.1,3.5),('R26',14.12,15.26,4.)]
    backup=OUT/'before-local-speech-lift';backup.mkdir(exist_ok=True)
    for name in ['narration.wav','final-mix.wav','final-audio.m4a','repair.json','mix-receipt.json','local-level-scan.json']:
        p=OUT/name
        if p.exists() and not(backup/name).exists():shutil.copy2(p,backup/name)
    report=[]
    for sid,lo,hi,gain in plan:
        p=OUT/(sid+'.leveled.wav');original=backup/p.name
        if not original.exists():shutil.copy2(p,original)
        data,sr=sf.read(original,dtype='float32');n=len(data);time=np.arange(n)/sr
        # Attack begins in the preceding breath; release ends after the last word.
        ramp=np.minimum(np.clip((time-(lo-.10))/.10,0,1),np.clip(((hi+.12)-time)/.12,0,1))
        ramp=ramp*ramp*(3-2*ramp);result=data*10**(gain*ramp/20)
        candidate=OUT/(sid+'.local-gain.wav');sf.write(candidate,result,sr,subtype='FLOAT')
        ff(['-i',candidate,'-af','aresample=192000,alimiter=limit=0.841395:attack=5:release=90:level=false:latency=true,aresample=48000','-ar',sr,'-c:a','pcm_f32le',p])
        corrected,cr=sf.read(p,dtype='float32');assert cr==sr and len(corrected)==n
        assert max(abs(corrected))<.85,(sid,max(abs(corrected)))
        report.append({'scene':sid,'sourceRelativeStart':lo,'sourceRelativeEnd':hi,'gainDb':gain,'attackSeconds':.1,'releaseSeconds':.12,'inputSha256':hashlib.sha256(original.read_bytes()).hexdigest(),'outputSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':n,'change':'Measured low-level spoken words; original take preserved'})
    timing=json.loads((OLD/'voice/narration.timing.json').read_text());rate=48000;audio=np.zeros(round(timing['duration_seconds']*rate),np.float32)
    for e in timing['entries']:
        data,sr=sf.read(OUT/(e['scene_id']+'.leveled.wav'),dtype='float32');assert sr==rate;start=round(e['start']*rate);audio[start:start+len(data)]=data
    sf.write(OUT/'narration.wav',audio,rate,subtype='FLOAT')
    save(OUT/'local-speech-lift.json',{'corrections':report,'sampleCountUnchanged':True,'speedAndPitchUnchanged':True,'unmodifiedQuietFlag':'R29 514.12–514.62: pause between words; no gain increase applied to the pause','humanListening':False,'finalAACRequiresNewASR':True})
    previous=json.loads((OUT/'repair.json').read_text());previous['localSpeechLift']='local-speech-lift.json';previous['narrationSha256']=hashlib.sha256((OUT/'narration.wav').read_bytes()).hexdigest();previous['narration']=measure(OUT/'narration.wav');previous['finalAACVerificationPending']=True;save(OUT/'repair.json',previous)
    print('LOCAL_SPEECH_LIFT_READY',len(report),flush=True)
if __name__=='__main__':main()
