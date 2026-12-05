"""Check current edit inputs, keeping missing teaching images visible as work."""
import argparse
from functools import lru_cache
from pathlib import Path
import subprocess
from config import EPISODES, FPS, ROOT, load, paths, save, sha

@lru_cache(maxsize=200)
def media(path):
    import json
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format',
        '-of','json',path],creationflags=subprocess.CREATE_NO_WINDOW))

@lru_cache(maxsize=200)
def digest(path):return sha(path)

def check(episode):
    source,work,_=paths(episode);plan=load(source/'teaching-plan.json')
    registry=load(source/'source-review.json')
    details=load(work/'details/manifest.json')['scenes'] if (work/'details/manifest.json').exists() else {}
    errors=[];pending=[];inputs=[]
    for name,item in registry.items():
        if not isinstance(item,dict) or 'file' not in item:
            continue  # Primary-source notes share this registry with video assets.
        p=Path(item['file'])
        if not p.exists():errors.append(f'{name}: missing gameplay {p}');continue
        if item.get('classification') not in ('independent-gameplay','publisher-gameplay-excerpts'):
            errors.append(f'{name}: prohibited/unclassified footage')
        if digest(str(p))!=item['sha256']:errors.append(f'{name}: SHA changed')
        if item.get('sourceRecovery', {}).get('sourceWindowReviewPending'):
            pending.append(f'{name}: recovered source needs current-media window review')
        v=next(s for s in media(str(p))['streams'] if s['codec_type']=='video')
        if min(v['width'],v['height'])<1080:errors.append(f'{name}: native source below1080')
        inputs.append({'source':name,'path':str(p),'sha256':item['sha256']})
    for key,row in plan['scenes'].items():
        for ref in row.get('sourceWindowRefs',[]):
            if ref['source'] not in registry:errors.append(f'{key}: unknown source {ref["source"]}');continue
            src=registry[ref['source']]
            windows=src.get('verifiedWindows',src.get('clipWindows',[]))
            if not any(a<=ref['start']<ref['end']<=b+.001 for a,b,*rest in windows):
                errors.append(f'{key}: unverified window {ref}')
        asset=row.get('diagramAsset',{})
        if asset.get('path'):
            p=ROOT/asset['path']
            if not p.exists():errors.append(f'{key}: missing diagram {p}');continue
            info=media(str(p));seconds=float(info['format']['duration'])
            if asset.get('endFrame',0)>round(seconds*FPS)+1:errors.append(f'{key}: diagram overrun')
        if row.get('newDiagramRequired') and not row.get('summary'):
            if key not in details:pending.append(f'{key}: new teaching diagram remains')
        if key in details:
            for asset in details[key]['assets']:
                p=Path(asset['path'])
                if not p.exists() or digest(str(p))!=asset['sha256']:errors.append(f'{key}: detail changed/missing {p}')
                if not asset.get('visualReviewed'):pending.append(f'{key}: actual detail image review pending')
    result={'episode':episode,'stage':'source-input-preflight','errors':errors,'pending':pending,
        'sourceInputs':inputs,'teachingPlanSha256':sha(source/'teaching-plan.json'),
        'finalEncodedReviewed':False,'humanReviewed':False}
    save(work/'asset-preflight.json',result)
    print(episode,'errors',len(errors),'pending',len(pending),flush=True)
    for error in errors:print('ERROR',error,flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('episodes',nargs='+',choices=EPISODES)
    records=[check(ep) for ep in p.parse_args().episodes]
    raise SystemExit(1 if any(r['errors'] for r in records) else 0)
