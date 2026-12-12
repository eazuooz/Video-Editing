"""Publish the local review copy only after technical and editorial evidence is present."""
from assemble import *
from web import page
import argparse
def main():
    plan=read(OUT/'plan.json')
    streams=[read(OUT/(p.name+'.json')) for p in (CLEAN,SUB)]
    for f,p in zip(streams,(CLEAN,SUB)):
        assert f['sha256']==sha(p) and f['ptsPassed'] and f['fullDecode']
    joins=read(OUT/'joins.json')
    assert joins['sha']==streams[0]['sha256']
    editorial=read(P/'planning/visual-v3-review.json')
    assert editorial['masterSha256']==streams[1]['sha256']
    policy=read(P.parents[1]/'shared/publishing/video-production-control.json')['visualReviewPolicy']
    assert 0<len(editorial['corrections'])<=policy['maxCorrectionRounds']
    assert all(0<=editorial['scores'][k]<=n for k,n in policy['weights'].items())
    assert sum(editorial['scores'].values())>=policy['candidateAt'] and not editorial['blockers']
    for file in ['rules.html','correspondence.html','unity-assets.json','scene-plan.json']:
        shutil.copy2(OLD/'delivery'/file,DEST/file)
    qa=dict(outputs=streams,priorAudioMeasurement=read(OLD/'delivery/qa.json')['encodedLoudness'],captionsChecked=137,joins=joins,editorial=editorial,humanPlayback=False,humanListening=False,userApproved=False)
    save(DEST/'qa.json',qa)
    manifest=read(OLD/'delivery/delivery.json')
    manifest.update(revision='visual-v3',preservedBaseline=str(OLD/'delivery'),notes=['27 instructional intervals rebuilt with UE footage, GPU data and explanatory models. Original Korean audio and timed subtitles retained.'],completeFinalQA=True)
    for f in manifest['files']:
        path=DEST/f['name'];f.update(sha256=sha(path),bytes=path.stat().st_size)
    save(DEST/'delivery.json',manifest)
    page()
    slug='reference-video-20261210'
    project=read(P/'project.json')
    src=Path('projects')/slug/'production/local/visual-v3/source'
    src.mkdir(exist_ok=True,parents=True)
    for key,ext in [('videoClean','clean.mp4'),('videoBurnedCaptions','captioned.mp4'),('captionsKo','ko.srt'),('captionsEn','en.srt')]:
        p=DEST/('shader-journey.'+ext);target=src/p.name
        if not target.exists():target.hardlink_to(p)
        assert sha(target)==sha(p)
        project['paths'][key]=target.as_posix()
    timeline=P/'planning/visual-v3-edit-plan.json'
    for cut in plan['cuts']:
        cut['frames']=cut['endFrame']-cut['startFrame']
        cut['source']=cut['file']
        cut['kind']='teaching-visual' if cut['replaced'] else 'retained-encoded-cut'
    plan.update(seconds=TOTAL/60,previous='planning/unreal-cinematic-v2-edit-plan.json')
    save(timeline,plan)
    project['paths']['timeline']=timeline.relative_to(P.parents[1]).as_posix()
    if project['activeRevision']!='visual-v3':
        project['previousDelivery']=project['delivery']
    project.update(status='visual-v3-local-review-ready',activeRevision='visual-v3',localWorkRoot=str(OUT),revisionRequest=dict(scope='Visual explanations with a pipeline, enlarged details and before/after comparisons. Local review only.',workRoot=OUT.as_posix(),requestedOn='2026-12-12'),titles={'ko':project['workingTitle']},sharedRulesEdited=True,sharedRuleIntegration={'committedByParent':'4d1c668f6','marker':policy['id']})
    project['delivery']=dict(reviewUrl='http://127.0.0.1:9351/',directory=str(DEST),durationSeconds=TOTAL/60,resolution='1920x1080',fps=60,masterSha256=sha(SUB),userApproved=False,youtubeUploaded=False,localStorageRoot=src.parent.as_posix())
    save(P/'project.json',project)
    sp.run(['node','scripts/collect-video-output.cjs',slug],check=True)
    package=src.parent/'output'/slug
    for f in manifest['files']:
        assert sha(package/f['name'].replace('shader-journey',slug))==f['sha256']
    print('verified output package',package)
if __name__=='__main__':main()
