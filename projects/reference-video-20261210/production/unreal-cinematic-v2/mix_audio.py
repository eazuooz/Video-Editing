"""Quieter native game music; continuous sample-clock narration, no master pumping."""
from pathlib import Path
import json, math, hashlib
import numpy as np
import soundfile as sf
from audio_revision import W, OLD, OUT, ff, measure, save

def main():
    t=json.loads((OLD/'edit/timing.json').read_text('utf8'));total=round(t['seconds']*48000)
    mono,sr=sf.read(OUT/'narration.wav',dtype='float32');assert sr==48000
    speech=np.zeros((total,2),np.float32);start=96000;speech[start:start+len(mono)]=mono[:,None]
    raw=OUT/'voice-stereo.wav';sf.write(raw,speech,sr,subtype='FLOAT')
    levels=measure(raw);voice_gain=-16-float(levels['input_i']);speech*=10**(voice_gain/20)
    sf.write(OUT/'voice-aligned.wav',speech,sr,subtype='FLOAT')
    game,gr=sf.read(OLD/'edit/source-game-normalized.wav',dtype='float32',always_2d=True);assert gr==sr
    ambience=np.zeros_like(speech);clips=[]
    for cut in json.loads((OLD/'edit/cut-ledger.json').read_text('utf8')):
        if cut['kind']!='game':continue
        a=round(cut['startFrame']/60*sr);n=round(cut['frames']/60*sr);origin=round(cut['sourceIn']*sr)
        clip=game[origin:origin+n].copy()*10**(-5/20)
        fade=min(round(.08*sr),n//2);clip[:fade]*=np.linspace(0,1,fade)[:,None];clip[-fade:]*=np.linspace(1,0,fade)[:,None]
        ambience[a:a+n]+=clip;clips.append({'key':cut['key'],'start':a/sr,'duration':n/sr,'additionalGainDb':-5})
    block=480;pad=(-len(speech))%block
    rms=np.sqrt(np.mean(np.pad(speech,((0,pad),(0,0))).reshape(-1,block,2)**2,axis=(1,2)))
    targets=np.where(rms>10**(-45/20),10**(-10/20),1.)
    gain=1.;envelope=[]
    for x in targets:
        coefficient=np.exp(-.01/(.015 if x<gain else .35));gain=float(x+(gain-x)*coefficient);envelope.append(gain)
    ambience*=np.interp(np.arange(total),np.arange(len(envelope))*block,envelope)[:,None]
    combined=speech+ambience;peak=float(np.max(np.abs(combined)));assert peak<.89,peak
    sf.write(OUT/'game-ducked.wav',ambience,sr,subtype='PCM_24');sf.write(OUT/'final-mix.wav',combined,sr,subtype='PCM_24')
    final=measure(OUT/'final-mix.wav')
    save(OUT/'mix-receipt.json',{'policy':'speech-first-quieter-game-music-v1','voiceGainDb':voice_gain,'gameNormalizationLUFS':-28,'gameGainDuringSpeechDb':-10,'attackSeconds':.015,'releaseSeconds':.35,'addedBGM':False,'separateMusicAndEffectsAvailable':False,'gameSourcePreserved':True,'voiceNeverDucked':True,'amixNormalization':False,'wholeTrackLimiterApplied':False,'durationSeconds':len(combined)/sr,'finalLevels':final,'cuts':clips,'sha256':hashlib.sha256((OUT/'final-mix.wav').read_bytes()).hexdigest(),'humanListening':False})
    # Word-aligned 400ms/100ms scan of every paragraph, keeping quiet syllables.
    reports=[]
    timing=json.loads((OLD/'voice/narration.timing.json').read_text('utf8'))
    for e in timing['entries']:
        sid=e['scene_id'];a=round((2+e['start'])*sr);b=round((2+e['end'])*sr)
        proof=json.loads((OLD/'voice/asr'/(sid+'.json')).read_text('utf8'))
        windows=[]
        for off in range(0,b-a-round(.4*sr)+1,round(.1*sr)):
            lo,hi=off/sr,off/sr+.4
            covered=sum(max(0,min(hi,w['timestamp'][1] or hi)-max(lo,w['timestamp'][0] or 0))for w in proof['words'])
            if covered<.2:continue
            db=20*np.log10(max(1e-10,float(np.sqrt(np.mean(speech[a+off:a+off+round(.4*sr)]**2)))))
            windows.append({'start':round((a+off)/sr,3),'rmsDbfs':round(db,2)})
        vals=[x['rmsDbfs']for x in windows]
        reports.append({'scene':sid,'speechWindows':windows,'p10Dbfs':float(np.percentile(vals,10)),'p90Dbfs':float(np.percentile(vals,90))})
    save(OUT/'local-level-scan.json',{'windowSeconds':.4,'stepSeconds':.1,'wordCoverageGateSeconds':.2,'paragraphCount':len(reports),'allSpokenParagraphsScanned':True,'paragraphs':reports,'humanListening':False})
    print('MIX_READY',final,flush=True)

if __name__=='__main__':main()
