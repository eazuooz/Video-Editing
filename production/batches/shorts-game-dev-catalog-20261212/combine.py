from pathlib import Path
import json, subprocess,sys
w=Path('D:/YamyamProduction/shorts-game-dev-catalog/v1/work')
def check(f):
 s=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_type,duration','-of','json',str(f)]))
 a={x['codec_type']:float(x['duration']) for x in s['streams']}
 assert set(a)=={'audio','video'} and abs(a['audio']-a['video'])<1, (f,a)
 return a
if __name__=='__main__':
 for audio in sorted(w.glob('???.m4a')):
  k=audio.stem
  video=w/(k+'.mp4')
  dst=w/(k+'.analysis.mp4')
  if not dst.exists():
   subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',str(dst)],check=True)
  if 'all' in sys.argv:check(dst)
 print('analysis mp4',len(list(w.glob('*.analysis.mp4'))))
