"""Extract only selected full-resolution analytical stills, not QA thumbnails."""
from pathlib import Path
import json,subprocess,hashlib
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';A=P/'production/local/assets'
acnh=R/'production/batches/animation-18-20261031/contrast-v5/footage/local/acnh-catch-expression.mp4'
records=[]
for source,name,second in [(A/'fish.mp4','fish-frame-2',16.72),(A/'fish.mp4','fish-frame-4',29.39),(acnh,'acnh-frame-wait',3.2),(acnh,'acnh-frame-catch',8.5),(acnh,'acnh-frame-show',13.2)]:
 target=A/(name+'.jpg')
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-ss',str(second),'-i',str(source),'-frames:v','1','-q:v','2',str(target)],check=True)
 records.append({'file':target.relative_to(R).as_posix(),'source':source.relative_to(R).as_posix(),'time':second,'transformation':'native1920x1080 still; no resampling','sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest()})
(P/'sources/analysis-frames.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf-8')
