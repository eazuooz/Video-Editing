"""Inspect native DS03--06 encoded frames and telemetry, without auto-approving them."""
from pathlib import Path
import argparse,json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import HERE,load,save,sha

def run(args):return subprocess.run(list(map(str,args)),check=True,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW).stdout

def inspect(ep,queue,review_version=None):
 profile=load(HERE/ep/'editorial-observation-20261211.json')
 for j in load(queue)['jobs']:
  if j['slug']!=ep:continue
  sid=j['cutId'];folder=Path(j['output']);movie=folder/'unity.mp4';rp=folder/'render-success.json'
  if not rp.exists():print(ep,sid,'capture pending',flush=True);continue
  r=load(rp);assert r['status']=='complete' and r['completed']==r['totalFrames']==j['frames']
  digest=sha(movie);out=HERE/'local'/ep/'native-review'
  if review_version:out=out/review_version
  out=out/sid;out.mkdir(parents=True,exist_ok=True);proof=out/'technical.json'
  profile_sha=sha(HERE/ep/'editorial-observation-20261211.json')
  if proof.exists() and load(proof).get('assetSha256')==digest and load(proof).get('editorialProfileSha256')==profile_sha:continue
  p=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',movie]));v=next(s for s in p['streams']if s['codec_type']=='video')
  assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',j['frames'])
  run(['ffmpeg','-v','error','-threads','2','-i',movie,'-threads','2','-f','null','-'])
  tp=folder/'render-telemetry.jsonl';wr=[json.loads(line)for line in tp.read_text('utf-8-sig').splitlines()if line.strip()]
  assert len(wr)==j['frames'] and all(x['frame']==i for i,x in enumerate(wr))
  telemetry=[x['state']for x in wr];native=profile['nativeActionWindows'][sid];end=native['requiredEndFrameExclusive'];assert end<=j['frames']
  frames=sorted(set([0,end-1,*range(0,end,60),*native.get('candidateDetailFrames',[])]));assert all(f<j['frames']for f in frames)
  filt="select='"+'+'.join(f'eq(n,{f})'for f in frames)+"'"
  run(['ffmpeg','-v','error','-threads','2','-i',movie,'-vf',filt,'-fps_mode','passthrough','-q:v','2','-y',out/'frame-%03d.jpg'])
  contacts=[];font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',20)
  for k in range((len(frames)+11)//12):
   selected=list(enumerate(frames))[k*12:(k+1)*12];board=Image.new('RGB',(1920,392*((len(selected)+2)//3)+40),'#111511');d=ImageDraw.Draw(board)
   d.text((8,8),f'{ep}/{sid} actual encoded native capture {digest[:16]}',fill='white',font=font)
   for n,(idx,f)in enumerate(selected):
    x=n%3*640;y=40+n//3*392;board.paste(Image.open(out/f'frame-{idx+1:03d}.jpg').resize((640,360)),(x,y));d.text((x+6,y+363),f'f{f} / {f/60:.3f}s',fill='white',font=font)
   dest=out/f'contact-{k}.jpg';board.save(dest,quality=94);contacts.append(str(dest))
  save(proof,dict(episode=ep,scene=sid,assetSha256=digest,editorialProfileSha256=profile_sha,captureReceiptSha256=sha(rp),receiptPath=str(rp),moviePath=str(movie),queuePath=str(queue),
      fullDecode='passed',nativeFrames=j['frames'],fps=60,inspectionFrames=frames,contactSheets=contacts,
      telemetrySha256=sha(tp),selectedTelemetry=[telemetry[f]for f in frames],
      requiredNativeRanges=[dict(startFrame=native.get('requiredStartFrame',0),endFrame=end,purpose=native['completeAction'])],
      motionInspected=False,comprehensionCheckPassed=False,humanReviewed=False))
  print(ep,sid,'technical samples ready',len(frames),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('episodes',nargs='+',choices=['DS03','DS04','DS05','DS06']);p.add_argument('--queue',required=True);p.add_argument('--review-version');a=p.parse_args()
 assert a.review_version is None or a.review_version.replace('-','').replace('_','').isalnum()
 for ep in a.episodes:inspect(ep,Path(a.queue),a.review_version)
