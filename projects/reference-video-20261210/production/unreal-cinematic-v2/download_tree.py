from pathlib import Path
import json, urllib.request, hashlib
from prepare import WORK, HERE, save
d=json.loads((WORK/'textures/tree_small_02.json').read_text('utf8'));m=d['fbx']['2k']['fbx'];out=WORK/'textures/tree_small_02';out.mkdir(exist_ok=True)
rows=[]
for rel,row in [(m['url'].rsplit('/',1)[1],m),*m['include'].items()]:
 if rel.endswith('.exr'):continue
 dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():urllib.request.urlretrieve(row['url'],dest)
 digest=hashlib.md5(dest.read_bytes()).hexdigest()
 assert digest==row['md5'],rel
 rows.append({'path':str(dest),'url':row['url'],'md5':digest,'license':'CC0','licenseSource':'https://polyhaven.com/license'})
save(HERE/'tree-source.json',{'asset':'tree_small_02','files':rows})
print('TREE_DOWNLOADED',len(rows))
