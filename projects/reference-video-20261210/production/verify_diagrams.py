"""Review frames from encoded MotionCanvas movies, not renderer-preview screenshots."""
from pathlib import Path
import json,subprocess
from PIL import Image,ImageDraw,ImageFont
W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');P=Path(__file__).resolve().parents[1];Q=W/'diagram-encoded-qa';Q.mkdir(exist_ok=True)
def main():
 rows=[]
 for path in sorted((W/'diagrams').glob('*.mp4')):
  data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]));v=next(x for x in data['streams']if x['codec_type']=='video');assert(v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',480),path
  q=subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',str(path),'-vf','select=eq(n\,0)+eq(n\,240)+eq(n\,479)','-fps_mode','vfr',str(Q/(path.stem+'-%02d.png'))],capture_output=True);assert q.returncode==0 and not q.stderr,q.stderr
  rows.extend([{'mode':path.stem,'frame':f,'file':str(Q/(path.stem+f'-{i:02d}.png'))}for i,f in enumerate([0,240,479],1)])
 font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',21)
 for base in range(0,len(rows),9):
  im=Image.new('RGB',(1920,1188),'#222222');d=ImageDraw.Draw(im)
  for i,row in enumerate(rows[base:base+9]):
   x=i%3*640;y=i//3*396;shot=Image.open(row['file']);im.paste(shot.resize((640,360)),(x,y+36));d.text((x+8,y+4),row['mode']+' / '+str(row['frame'])+'f',font=font,fill='white')
  im.save(Q/f'contact-{base//9:02d}.jpg',quality=92)
 (P/'planning/diagram-capture-qa.json').write_text(json.dumps({'nativeFHD60':True,'framesPerDiagram':480,'encodedSamples':rows,'previewOnlyScreenshotsAcceptedAsFinalEvidence':False,'visualReviewPending':True},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print('Decoded and sampled',len(rows)//3,'actual diagram movies')
if __name__=='__main__':main()
