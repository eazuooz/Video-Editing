"""Upload one already prepared local diagram through a one-use Notion upload URL."""
from pathlib import Path
import json,sys,requests,hashlib
P=Path(__file__).resolve().parents[1]
config=json.loads(Path(sys.argv[1]).read_text('utf-8'));source=Path(config['source']);upload=config['upload'];target=P/'production/local/wiki'/f"{config['name']}-receipt.json"
assert not target.exists(), 'Never repeat an upload POST already completed'
with source.open('rb') as f:
 response=requests.post(upload['upload_url'],headers=upload.get('upload_headers',{}),files={upload.get('upload_form_field','file'):(upload['filename'],f,'image/jpeg')},timeout=120)
 response.raise_for_status();result=response.json()
record={'name':config['name'],'source':str(source),'sha256':hashlib.file_digest(source.open('rb'),'sha256').hexdigest(),'file_upload_id':upload['file_upload_id'],'result':result}
target.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n','utf-8')
print(json.dumps(record,ensure_ascii=True))
