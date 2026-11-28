"""Repair intermediate PCM clipping, preserving exact video packets and source voice."""
import argparse,copy,hashlib,json,shutil,sys
from pathlib import Path
import av
import float_narration
import render as legacy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import build_pc_review as edit
import render_clarity_music_v5 as music
from make_approved_voice_v2 import read,save,sha,resource_guard
from render_approved_review_v2 import pcm
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')

def video_digest(path):
    h=hashlib.sha256();count=0
    with av.open(str(path)) as c:
        for p in c.demux(c.streams.video[0]):
            if not p.size:continue
            h.update(bytes(p));count+=1
    return dict(packetCount=count,sha256=h.hexdigest())

def run(plan_path,old,execute):
    plan=read(plan_path);number=plan['episode'];lp=Path(plan['lock']);lock=read(lp);prior=read(old/'render-proof.json')
    assert prior['voiceLockSha256']==sha(lp)
    for f in ('clean','captioned'):assert sha(old/f'{f}.mp4')==prior[f]['sha256']
    inputs={str(p):sha(p) for p in [plan_path,old/'render-proof.json',Path(__file__),Path(float_narration.__file__),Path(music.__file__),music.PLAN_FILE]}
    fp=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest();output=WORK/'render-audio-r2'/number/fp[:12]
    print(json.dumps(dict(episode=number,fingerprint=fp,output=str(output))),flush=True)
    if (output/'render-proof.json').exists():
        saved=read(output/'render-proof.json')
        for f in ('clean','captioned'):assert sha(output/f'{f}.mp4')==saved[f]['sha256']
        print('Exact float-audio repair preserved');return
    if not execute:return
    output.mkdir(parents=True,exist_ok=True)
    with legacy.reservation(output):
        root=Path(plan['voiceOutput']);takes=[]
        for i,text in enumerate(lock['narrationKo']):
            source=root/'approved-voice'/f'{number}-{i}.wav';q=read(root/'voice-qa-source'/f'{number}-{i}.json');receipt=pcm(source)
            assert q['sha256']==receipt['sha256'] and q['expected']==text
            takes.append(dict(path=source,review=q,**receipt))
        narration=float_narration.narration_audio(takes,plan['voiceFrames'],output)
        frames=plan['bodyFrames']+plan['appendixFrames']
        if plan['appendixFrames']:
            target=output/'narration-appendix.wav'
            edit.ffmpeg('-i',narration,'-af','apad','-t',frames/60,'-ar',48000,'-ac',1,'-c:a','pcm_f32le',target);narration=target
        sound,mix=music.mixed_sound(number,prior['music'],[frames],output,voice=narration)
        proof=copy.deepcopy(prior);preserved={}
        for flavor in ('clean','captioned'):
            target=output/f'{flavor}.mp4'
            edit.ffmpeg('-i',old/f'{flavor}.mp4','-i',sound,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',target)
            before=video_digest(old/f'{flavor}.mp4');after=video_digest(target);assert before==after
            proof[flavor]=edit.validate(target,frames);preserved[flavor]=after
        for lang in ('ko','en'):shutil.copyfile(old/f'{lang}.srt',output/f'{lang}.srt')
        proof.update(fingerprint=fp,sourceInputs=inputs,mix=mix,
            audioRepair=dict(reason='Integer intermediate PCM clipped after positive clip gain; use float PCM until the approved master limiter',priorRenderProof=str(old/'render-proof.json'),priorSha256=sha(old/'render-proof.json'),sourceWavAndTimingPreserved=True,videoPacketsPreserved=preserved,internalPcm='float32'),
            finalMixAsr='pending new encoded audio',localLevelContextReview='pending',movingVisualReview='retained video packets; see original output review',finalEpisodeComplete=False)
        save(output/'render-proof.json',proof);print('Float intermediate audio repaired; original picture packets preserved',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--previous',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args();run(a.edit.resolve(),a.previous.resolve(),a.execute)
