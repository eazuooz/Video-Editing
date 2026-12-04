"""Execute one Notion-supplied single-part upload, without logging its URL/headers."""
from pathlib import Path
import json,sys,requests
P=Path(__file__).resolve().parents[1];R=P.parents[1];L=P/'production/local'
config_path=Path(sys.argv[1]).resolve();assert config_path.is_relative_to(L.resolve())
c=json.loads(config_path.read_text(encoding='utf-8'));image=(R/c['file']).resolve()
assert image.is_relative_to((L/'wiki-critical-v3').resolve()) and image.suffix=='.jpg'
with image.open('rb') as f:
 r=requests.post(c['upload_url'],headers=c.get('upload_headers',{}),files={'file':(image.name,f,'image/jpeg')},timeout=120)
 r.raise_for_status();result=r.json()
dest=config_path.with_suffix('.result.json');dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':r.status_code,'resultFile':str(dest),'keys':list(result)},ensure_ascii=False))
