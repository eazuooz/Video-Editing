"""Inspect current encoded media, preserve evidence, and prepare review frames."""
from pathlib import Path
import json,sys,subprocess,hashlib
import numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent));import edit as e
Q=e.L/'qa';Q.mkdir(exist_ok=True)
def main():
 t=e.read(e.E/'timing.json');cues=e.read(e.E/'cues.json');cuts=e.read(e.E/'cut-ledger.json');video=e.E/'captioned.mp4'
 # Full decode is separate from this cue/cut and local-level review.
 stamps=sorted(set(round((c['start']+c['end'])/2,3)for c in cues)|set(round(s['start']+s['audioSeconds']/2,3)for s in t['scenes']))
 expr='+'.join(f'between(t,{x-.009},{x+.009})'for x in stamps)
 e.ff(['-i',video,'-vf',f"select='{expr}'",'-fps_mode','vfr','-q:v','3',Q/'frame-%04d.jpg'],'qa-frames')
 files=sorted(Q.glob('frame-*.jpg'));assert len(files)>=len(stamps)
 # Separate readable caption strips and full-frame contact sheets.
 f=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',24)
 for page,offset in enumerate(range(0,len(files),12),1):
  im=Image.new('RGB',(1720,12*195),'#121812');d=ImageDraw.Draw(im)
  for j,p in enumerate(files[offset:offset+12]):
   frame=Image.open(p);im.paste(frame.crop((100,865,1820,1040)),(0,j*195+20));d.text((10,j*195),p.stem,font=f,fill='white')
  im.save(Q/f'captions-{page:02}.jpg',quality=92)
 for page,offset in enumerate(range(0,len(files),12),1):
  im=Image.new('RGB',(1440,4*295),'#121812');d=ImageDraw.Draw(im)
  for j,p in enumerate(files[offset:offset+12]):
   x=(j%3)*480;y=(j//3)*295;im.paste(Image.open(p).resize((480,270)),(x,y+25));d.text((x+5,y),p.stem,font=f,fill='white')
  im.save(Q/f'full-{page:02}.jpg',quality=90)
 # PTS monotonicity and frame coverage across the complete encoded master.
 raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(video)])
 pts=np.array([float(x)for x in raw.decode().splitlines()if x.strip()]);assert len(pts)==t['totalFrames'] and np.max(abs(np.diff(pts)-1/60))<.000002
 # Decode the actual AAC once for read-back and per-paragraph continuity.
 A=e.L/'final-asr';(A/'chunks').mkdir(parents=True,exist_ok=True)
 e.ff(['-i',video,'-vn','-c:a','pcm_f32le',A/'chunks/01-scene.wav'],'qa-final-audio')
 original=e.read(e.P/'project.json');script=e.read(e.H/'narration.spoken-ko.json')
 e.save(A/'script.json',{'scenes':[{'id':'01','title':'Complete encoded mix','lines':[x for s in script['scenes']for x in s['lines']]}]})
 original['paths']['script']=(A/'script.json').relative_to(e.R).as_posix();original['tts']['outputDir']=A.relative_to(e.R).as_posix();e.save(A/'manifest.json',original)
 full,sr=sf.read(A/'chunks/01-scene.wav',always_2d=True);stem,st=sf.read(e.E/'narration-stem.wav',always_2d=True);assert sr==st
 lines=e.read(e.L/'voice/narration.timing.json')['entries'];levels=[]
 def active(a):
  a=a.mean(axis=1);n=round(sr*.05);a=a[:len(a)//n*n].reshape(-1,n);db=20*np.log10(np.maximum(np.sqrt(np.mean(a*a,axis=1)),1e-9));return float(np.median(db[db>db.max()-25]))
 for p in lines:
  a=round((2+p['start'])*sr);b=round((2+p['end'])*sr);before=active(stem[a:b]);after=active(full[a:b]);levels.append({'scene':p['scene_id'],'paragraph':p['paragraph'],'start':2+p['start'],'end':2+p['end'],'stemMedianDbfs':before,'encodedMedianDbfs':after,'differenceDb':after-before})
 assert max(abs(x['differenceDb'])for x in levels)<3
 e.save(Q/'review-evidence.json',{'masterSha256':e.sha(video),'cueCount':len(cues),'frameSamples':len(files),'cutCount':len(cuts),'ptsMonotonicAnd60fps':True,'paragraphLevels':levels,'visualHumanApproval':False,'humanListening':False,'frameReviewComplete':False})
 print('QA frames',len(files),'PTS',len(pts),'paragraph levels',len(levels),flush=True)
if __name__=='__main__':main()
