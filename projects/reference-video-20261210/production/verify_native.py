from pathlib import Path
import json,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');Q=W/'native-qa';Q.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=[];tiles=[];font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',24)
for p in sorted((W/'unity-motion').glob('*.mp4')):
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]));s=info['streams'][0];duration=float(info['format']['duration'])
 assert s['width']==1920 and s['height']==1080 and s['avg_frame_rate']=='60/1',p
 decode=subprocess.run(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(p),'-f','null','-'],capture_output=True)
 assert decode.returncode==0 and not decode.stderr,(p,decode.stderr)
 hashes=[]
 for second in range(0,int(duration),2):
  frame=Q/f'{p.stem}-{second:02}.png'
  subprocess.run(['ffmpeg','-y','-hide_banner','-v','error','-threads','2','-ss',str(second),'-i',str(p),'-frames:v','1','-threads','1',str(frame)],check=True)
  hashes.append(sha(frame));im=Image.open(frame).convert('RGB');im.thumbnail((640,360));tile=Image.new('RGB',(640,396),'black');tile.paste(im,(0,36));ImageDraw.Draw(tile).text((10,4),f'{p.stem} / {second}s',font=font,fill='white');tiles.append(tile)
 results.append({'mode':p.stem,'nativeWidth':s['width'],'nativeHeight':s['height'],'fps':s['avg_frame_rate'],'frames':int(s.get('nb_frames',0)),'duration':duration,'decodePassed':True,'sampledDistinctFrames':len(set(hashes)),'sha256':sha(p)})
for start in range(0,len(tiles),9):
 sheet=Image.new('RGB',(1920,1188),'#222222')
 for n,tile in enumerate(tiles[start:start+9]):sheet.paste(tile,((n%3)*640,(n//3)*396))
 sheet.save(Q/f'contact-{start//9:02}.jpg',quality=92)
water=[read(W/'unity-review-v2'/f'water-frame-{n:03}.json')for n in [0,1,2,30,60]]
assert water[0]['heights'][24]<0
depth=np.asarray(Image.open(W/'unity-review-v2/postprocess-linear-depth.png').convert('L'))
assert depth.max()-depth.min()>80 and len(np.unique(depth))>30
orderA=np.asarray(Image.open(W/'unity-review-v2/order_far.png')).astype(float);orderB=np.asarray(Image.open(W/'unity-review-v2/order_near.png')).astype(float)
report={'capturedShots':results,'actualWaterCenterAtImpulse':water[0]['heights'][24],'sameHeightTextureSource':water[0]['source'],'nativeDepth':read(W/'unity-review-v2/depth-readback.json'),'depthGrayRange':[int(depth.min()),int(depth.max())],'opaqueOrderMeanAbsolutePixelDifference':float(np.mean(abs(orderA-orderB))),'contactSheets':len(list(Q.glob('contact-*.jpg'))),'fullMotionHumanPlayback':False,'visualContactReviewPending':True}
(P/'planning/native-capture-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Native FHD60 captures decoded:',len(results),'contact sheets:',report['contactSheets'],'water:',report['actualWaterCenterAtImpulse'],'depth range:',report['depthGrayRange'])
