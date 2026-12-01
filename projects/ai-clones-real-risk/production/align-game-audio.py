"""Match retained video to a fresh combined A/V section using multiple frames."""
from pathlib import Path
import hashlib,json,subprocess
import numpy as np
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local'
old=R/'production/batches/animation-18-20261031/contrast-v5/footage/local/acnh-catch-expression.mp4';new=L/'assets/acnh-sync-source.mp4'
def raw(p):
 out=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-vf','fps=60,scale=160:90','-pix_fmt','gray','-f','rawvideo','-'])
 return np.frombuffer(out,dtype=np.uint8).reshape(-1,90,160)
a=raw(old);b=raw(new);picks=[60,240,480,660,960];scores=[]
for shift in range(0,min(360,len(b)-max(picks))):
 differences=[float(np.mean(np.abs(a[p].astype(float)-b[p+shift].astype(float)))) for p in picks]
 scores.append({'shift':shift,'mean':float(np.mean(differences)),'perFrame':differences})
best=min(scores,key=lambda x:x['mean']);assert best['mean']<8,('No reliable visual correspondence',best)
outside=min(x['mean'] for x in scores if abs(x['shift']-best['shift'])>4)
assert outside>best['mean']*1.2,('Ambiguous frame alignment',best,outside)
out={'existingVideo':old.relative_to(R).as_posix(),'combinedSource':new.relative_to(R).as_posix(),'sourceRange':[3156,3178],'existingVideoSha256':hashlib.sha256(old.read_bytes()).hexdigest(),'combinedSourceSha256':hashlib.sha256(new.read_bytes()).hexdigest(),'audioOffsetSeconds':best['shift']/60,'offsetFrames':best['shift'],'method':'Multi-frame pixel correspondence at native60fps; five positions, including fish catch and presentation','probeTimes':[p/60 for p in picks],'meanAbsolutePixelError160x90':best['mean'],'perFrameError':best['perFrame'],'bestOutsideFourFrames':outside,'humanListening':False,'status':'video-correspondence-verified; audio shares the fresh source container timebase'}
(L/'qa/game-audio-alignment.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
