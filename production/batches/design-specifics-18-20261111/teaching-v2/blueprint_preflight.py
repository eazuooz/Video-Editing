"""Validate sentence coverage and evidence bounds before speech timing exists."""
import argparse
from pathlib import Path
from config import EPISODES, ROOT, load, paths, save, sha
from prepare import sentences
from timing_draft import primary_coverage

def check(episode):
    source,work,_=paths(episode)
    blueprint=load(source/'edit-blueprint.json')
    narration=load(source/'narration.json');sources=load(source/'source-review.json')
    unity=load(source/'unity-scene-plan.json') if (source/'unity-scene-plan.json').is_file() else None
    assert blueprint['stage']=='sentence-matched-edit-draft-awaiting-tts'
    assert blueprint['narrationSha256']==sha(source/'narration.json')
    errors=[];game_beats=0;explanation_beats=0
    for scene in narration['scenes']:
        sid=scene['id'];expected=set(range(len(sentences(' '.join(scene['lines'])))))
        if sid not in blueprint['scenes']:errors.append(f'{sid}: no edit blueprint');continue
        spec=blueprint['scenes'][sid]
        primary=spec.get('primaryBeats',spec.get('beats',[]))
        coverage=primary_coverage(primary,len(expected))
        for issue in coverage['issues']:
            errors.append(f'{sid}: primary coverage {issue}')
        covered=set()
        for beat in primary:
            ids=set(beat['sentenceIndices']);covered|=ids
            if not ids<=expected:errors.append(f'{sid}: sentence index out of bounds {ids-expected}')
            if not beat.get('purpose'):errors.append(f'{sid}: beat lacks viewing purpose')
            if beat['kind']=='game':
                game_beats+=1;entry=sources[beat['source']];a,b=beat['window']
                if not any(x<=a<b<=y+.001 for x,y,*rest in entry.get('verifiedWindows',entry.get('clipWindows',[]))):
                    errors.append(f'{sid}: game beat outside reviewed windows {beat["source"]}:{a}–{b}')
                if beat.get('rate',1) not in (.25,.5,1):errors.append(f'{sid}: undeclared game rate')
                if beat.get('loop'):errors.append(f'{sid}: blind loop requested')
            else:
                explanation_beats+=1
                if beat['kind']=='unity':
                    native=unity and unity['scenes'].get(beat.get('unitySceneId'))
                    if not native or not native.get('buildRequired',native.get('renderer')=='Unity'):
                        errors.append(f'{sid}: Unity beat lacks selected native scene')
                    elif not (ROOT/'unity/VideoEditing'/beat['unityScenePath']).is_file():
                        errors.append(f'{sid}: Unity scene has not been saved')
                    continue
                if beat['kind'] not in ('diagram','plate'):errors.append(f'{sid}: unsupported kind {beat["kind"]}')
                asset=beat.get('assetPath')
                if asset and not (ROOT/asset).is_file():errors.append(f'{sid}: missing explanatory asset {asset}')
        if covered!=expected:errors.append(f'{sid}: missing sentence coverage {expected-covered}')
    result={'episode':episode,'stage':'blueprint-input-preflight','errors':errors,
        'sceneCount':len(narration['scenes']),'gameBeats':game_beats,'explanationBeats':explanation_beats,
        'narrationSha256':sha(source/'narration.json'),'blueprintSha256':sha(source/'edit-blueprint.json'),
        'speechTimingReviewed':False,'timeShareMeasured':False,'finalEncodedReviewed':False}
    save(work/'blueprint-preflight.json',result)
    print(episode,'blueprint errors',len(errors),flush=True)
    for error in errors:print(error,flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('episodes',nargs='+',choices=EPISODES)
    results=[check(ep) for ep in p.parse_args().episodes]
    raise SystemExit(1 if any(r['errors'] for r in results) else 0)
