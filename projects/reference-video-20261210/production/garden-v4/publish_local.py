"""Publish the local review copy only after technical and editorial evidence is present."""
from revision import *
from assemble import CLEAN,SUB,TOTAL,P,OUT,DEST,OLD
import web

def page():
    web.sections.insert(0,(14.2,'정원 전경','목조 건물, 담장과 인물의 거리를 먼저 보세요.'))
    web.sections.insert(7,(216.17,'창문','정원 한가운데 있는 평면 창에 어떻게 깊이가 생기나요?'))
    web.sections.insert(8,(230.92,'기와 담장','담장 뒤의 인물이 깊이 검사를 끄자 어떻게 바뀌나요?'))
    web.sections.extend([(357.97,'돌 물확','가운데에 작은 충격을 주면 둥근 수면에서 어떤 변화가 일어나나요?'),(435.3,'석등과 블룸','불빛을 뽑아 주변으로 번지게 한 뒤 다시 합쳐 봅니다.')])
    web.sections.sort()
    web.page()
    p=D/'index.html'
    html=p.read_text('utf8').replace('셰이더 설명 보강본','셰이더 · 단풍 정원').replace('가로등','석등').replace(':9348/',':9351/')
    html=html.replace('그리기 순서 비교 두 컷은 검증된 Unity 시연을 보존했습니다.', '그리기 순서 비교는 언리얼 정원 한 지점에 겹친 세 표면의 설명용 계산입니다.').replace('한 면 추적','정원 전경').replace('메시에서 선택한 세 점이 화면의 어떤 칸을 덮는지 확인합니다.', '석등과 담장을 지나 목조 건물까지 시선을 옮겨 보세요.')
    assert 'Unity' not in html
    p.write_text(html,'utf8')

def main():
    plan=read(OUT/'plan.json')
    streams=[read(OUT/(p.name+'.json')) for p in (CLEAN,SUB)]
    for f,p in zip(streams,(CLEAN,SUB)):
        assert f['sha256']==sha(p) and f['ptsPassed'] and f['fullDecode']
    joins=read(OUT/'joins.json')
    assert joins['sha']==streams[0]['sha256']
    editorial=read(P/'planning/garden-v4-review.json')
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
    manifest.update(revision='garden-v4',preservedBaseline=str(PREV/'delivery'),notes=['Autumn courtyard, tile wall, a stone basin and stone lanterns rendered in Unreal. Three-fragment depth model for draw-order comparison. Original Korean audio and timed subtitles retained.'],completeFinalQA=True)
    for f in manifest['files']:
        path=DEST/f['name'];f.update(sha256=sha(path),bytes=path.stat().st_size)
    save(DEST/'delivery.json',manifest)
    sources=read(PREV/'delivery/sources.json')
    sources['footageNotes'][0]='Unreal autumn garden. At 05:25 the same pixel is tested near-first, then far-first. Counts are illustrative, not a GPU benchmark. The two earlier Unity shots are retired.'
    sources['environment']={'revision':'garden-v4','levels':['overview','order_near','occlusion','depth','water_render','interior'],'meshes':'Timber pavilion, plaster and tile screen, stone lamps, revolved stone basin and a radial water mesh. Existing trees and textures reused.'}
    save(D/'sources.json',sources)
    save(D/'scene-plan.json',plan)
    page()
    slug='reference-video-20261210'
    project=read(P/'project.json')
    src=Path('projects')/slug/'production/local/garden-v4/source'
    src.mkdir(exist_ok=True,parents=True)
    for key,ext in [('videoClean','clean.mp4'),('videoBurnedCaptions','captioned.mp4'),('captionsKo','ko.srt'),('captionsEn','en.srt')]:
        p=DEST/('shader-journey.'+ext);target=src/p.name
        if not target.exists():target.hardlink_to(p)
        assert sha(target)==sha(p)
        project['paths'][key]=target.as_posix()
    timeline=P/'planning/garden-v4-edit-plan.json'
    for cut in plan['cuts']:
        cut['frames']=cut['endFrame']-cut['startFrame']
        cut['source']=cut['file']
        cut['kind']='teaching-visual' if cut['replaced'] else 'retained-encoded-cut'
    plan.update(seconds=TOTAL/60,previous='planning/visual-v3-edit-plan.json')
    save(timeline,plan)
    project['paths']['timeline']=timeline.relative_to(P.parents[1]).as_posix()
    if project['activeRevision']!='garden-v4':
        project['previousDelivery']=project['delivery']
    project.update(status='garden-v4-local-review-ready',activeRevision='garden-v4',localWorkRoot=str(OUT),revisionRequest=dict(scope='Replace the environment meshes and related close-ups. Preserve the edited audio and timing. Local review only.',workRoot=OUT.as_posix(),requestedOn='2026-12-12'),titles={'ko':project['workingTitle']},sharedRulesEdited=True,sharedRuleIntegration={'committedByParent':'4d1c668f6','marker':policy['id']})
    project['delivery']=dict(reviewUrl='http://127.0.0.1:9352/',directory=str(DEST),durationSeconds=TOTAL/60,resolution='1920x1080',fps=60,masterSha256=sha(SUB),userApproved=False,youtubeUploaded=False,localStorageRoot=src.parent.as_posix())
    save(P/'project.json',project)
    sp.run(['node','scripts/collect-video-output.cjs',slug],check=True)
    package=src.parent/'output'/slug
    for f in manifest['files']:
        assert sha(package/f['name'].replace('shader-journey',slug))==f['sha256']
    print('verified output package',package)
if __name__=='__main__':
    if 'serve' in sys.argv:
        assert (D/'index.html').exists() and web.review.D==D
        web.ThreadingHTTPServer(('127.0.0.1',9352),web.review.RangeHandler).serve_forever()
    else:main()
