"""Audible teaching examples, scoped to two explicitly pinned reference edits."""
import argparse,math
from pathlib import Path
import numpy as np
import soundfile as sf
import render_reference as renderer
from prepare_reference_edit import read,sha,save

def mixed_example(plan):
    def mix(number,track,frames,dest,*,voice):
        spec=plan['audioDemonstration'];assert number in ('27','28')
        narration,rate=sf.read(str(voice),dtype='float32',always_2d=True)
        assert rate==48000 and len(narration)==round(sum(frames)/60*rate)
        bed=np.zeros((len(narration),2),np.float32);events=[]
        # Preserve source synchronization. Narration gaps are audible examples,
        # not time-stretched speech, soundtrack changes, or silence padding.
        active=np.abs(narration[:,0])>.006
        kernel=np.ones(4801,dtype=np.float32)/4801
        # A bounded moving window, calculated without an O(N*K) convolution.
        z=np.pad(active.astype(np.float32),(2400,2400));cs=np.r_[0,np.cumsum(z,dtype=np.float64)]
        speech=(cs[4801:]-cs[:-4801])>.5
        envelope=np.where(speech,.18,1.).astype(np.float32)
        for cut in plan['cuts']:
            if cut['kind']!='gameplay':continue
            source=spec['gameAudio'][cut['path']];path=Path(source['path']);assert sha(path)==source['sha256']
            audio,sr=sf.read(str(path),dtype='float32',always_2d=True);assert sr==rate and audio.shape[1]==2
            a=round(cut['sourceStart']*rate);count=cut['frames']*800;start=cut['startFrame']*800
            part=audio[a:a+count].copy();assert len(part)==count
            rms=float(np.sqrt(np.mean(part.astype(np.float64)**2)));assert rms>1e-7
            gain=min(8.,10**(-23/20)/rms);part*=gain
            fade=min(2400,len(part)//2);part[:fade]*=np.linspace(0,1,fade)[:,None];part[-fade:]*=np.linspace(1,0,fade)[:,None]
            bed[start:start+count]+=part*envelope[start:start+count,None]
            events.append(dict(kind='synchronized-game-audio',source=str(path),sourceSha256=source['sha256'],sourceStart=a,frames=count,outputStart=start,gain=gain,sourceSpeedChanged=False))
        if number=='27':
            # One deterministic authored shoe impact; each comparison reuses
            # the identical samples. Delayed returns alone distinguish wet.
            rng=np.random.default_rng(2701);t=np.arange(round(.13*rate))/rate
            dry=(.18*np.sin(2*np.pi*(95*t-130*t*t))+.10*rng.normal(size=len(t)))*np.exp(-t*42)
            dry=dry.astype(np.float32)
            for event in spec['footsteps']:
                start=round(event['atSeconds']*rate);wet=event['wet']
                taps=[(0,1.)]+([(int(.095*rate),.48),(int(.18*rate),.28),(int(.285*rate),.15)] if wet else [])
                for delay,gain in taps:
                    a=start+delay;b=a+len(dry);assert 0<=a<b<=len(bed)
                    bed[a:b]+=dry[:,None]*gain
                events.append(dict(kind='authored-same-footstep',outputStart=start,wet=wet,taps=taps))
            sf.write(str(dest/'authored-dry-footstep.wav'),dry,rate,subtype='FLOAT')
        sf.write(str(dest/'teaching-audio-bed.wav'),bed,rate,subtype='FLOAT')
        raw=dest/'mix-unmastered.wav';sound=dest/'mix.m4a'
        sf.write(str(raw),np.repeat(narration,2,axis=1)+bed,rate,subtype='FLOAT')
        edit=renderer.edit;gain=-16.6-edit.rms_measure(raw)['integratedLUFS'];ceiling=-2.7
        for _ in range(3):
            edit.ffmpeg('-i',raw,'-af',f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10**(ceiling/20):.6f}:level=false:latency=true,aresample=48000','-c:a','aac','-b:a','192k',sound)
            levels=edit.rms_measure(sound)
            if -18<=levels['integratedLUFS']<=-15 and levels['truePeakDbTP']<-1:break
            gain+=-16.6-levels['integratedLUFS'];ceiling-=max(0,levels['truePeakDbTP']+1.6)
        else:raise ValueError(levels)
        proof=dict(events=events,addedBackgroundMusic=False,gameSoundUsedAsTeachingExample=True,originalAudioTimeWarp=False,actualHumanListening=False,dryNarrationSha256=sha(voice),audioBedSha256=sha(dest/'teaching-audio-bed.wav'),fileSha256=sha(sound),**levels)
        save(dest/'audio-example-proof.json',proof);return sound,proof
    return mix

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    plan=read(a.edit)
    assert dict((r['path'],r['sha256']) for r in plan['inputs'])[str(Path(__file__))]==sha(Path(__file__))
    renderer.music.PLAN_FILE=Path(__file__).with_name('audio-example-plan-v1.json')
    renderer.music.mixed_sound=mixed_example(plan)
    renderer.run(a.edit,a.capture,a.execute)
