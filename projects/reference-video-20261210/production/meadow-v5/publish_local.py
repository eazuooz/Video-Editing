"""Publish the local review copy only after technical and editorial evidence is present."""
from revision import *
from assemble import CLEAN,SUB,TOTAL,P,OUT,DEST,OLD
import web

def page():
    web.sections.insert(0,(14.2,'숲 전경','인물을 중심으로 네온과 바위에 비치는 두 가지 빛을 살펴보세요.'))
    web.sections.insert(7,(216.17,'창문','숲 한가운데 있는 평면 창에 어떻게 깊이가 생기나요?'))
    web.sections.insert(8,(230.92,'네온 벽','벽 뒤의 인물이 깊이 검사를 끄자 어떻게 바뀌나요?'))
    web.sections.extend([(357.97,'원형 수면','가운데에 작은 충격을 주면 둥근 수면에서 어떤 변화가 일어나나요?'),(435.3,'네온과 블룸','불빛을 뽑아 주변으로 번지게 한 뒤 다시 합쳐 봅니다.')])
    web.sections.sort()
    web.page()
    p=D/'index.html'
    html=p.read_text('utf8').replace('셰이더 설명 보강본','셰이더 · 네온 숲').replace('가로등','네온').replace(':9348/',':9352/')
    html=html.replace('그리기 순서 비교 두 컷은 검증된 Unity 시연을 보존했습니다.', '그리기 순서 비교는 언리얼 숲 한 지점에 겹친 세 표면의 설명용 계산입니다.').replace('한 면 추적','숲 전경').replace('메시에서 선택한 세 점이 화면의 어떤 칸을 덮는지 확인합니다.', '밤 숲의 네온과 수면 반사, 새로 더한 신스 음악을 확인합니다.')
    html=html.replace('이전 검수본 비교','단풍 정원 버전 비교').replace('내레이션과 한영 자막은 이전 버전과 같습니다.', '내레이션과 한영 자막은 그대로 두고 오리지널 곡 〈Night Circuit〉을 더했습니다.')
    html=html.replace('video controls','video controls poster="preview.jpg"').replace('</style>',':root{background:#090d18}.brand,h2,a{color:#71e9fe}button{background:#121929;border-color:#304460}#question{color:#eda9cc}button:hover,button:focus-visible{color:#93f1ff;border-color:#93f1ff}</style>')
    sp.run(['ffmpeg','-loglevel','error','-y','-ss','18','-i',CLEAN,'-frames:v','1','-q:v','2',D/'preview.jpg'],check=True)
    assert 'Unity' not in html
    p.write_text(html,'utf8')

def main():
    plan=read(OUT/'plan.json')
    streams=[read(OUT/(p.name+'.json')) for p in (CLEAN,SUB)]
    for f,p in zip(streams,(CLEAN,SUB)):
        assert f['sha256']==sha(p) and f['ptsPassed'] and f['fullDecode']
    joins=read(OUT/'joins.json')
    assert joins['sha']==streams[0]['sha256']
    editorial=read(P/'planning/meadow-v5-review.json')
    assert editorial['masterSha256']==streams[1]['sha256']
    policy=read(P.parents[1]/'shared/publishing/video-production-control.json')['visualReviewPolicy']
    assert 0<len(editorial['corrections'])<=policy['maxCorrectionRounds']
    assert all(0<=editorial['scores'][k]<=n for k,n in policy['weights'].items())
    assert sum(editorial['scores'].values())>=policy['candidateAt'] and not editorial['blockers']
    for file in ['rules.html','correspondence.html','unity-assets.json','scene-plan.json']:
        shutil.copy2(OLD/'delivery'/file,DEST/file)
    qa=dict(outputs=streams,newMix=read(W/'audio/levels.json'),priorAudioMeasurement=read(OLD/'delivery/qa.json')['encodedLoudness'],captionsChecked=137,joins=joins,editorial=editorial,humanPlayback=False,humanListening=False,userApproved=False)
    save(DEST/'qa.json',qa)
    manifest=read(OLD/'delivery/delivery.json')
    manifest.update(revision='meadow-v5',preservedBaseline=str(PREV/'delivery'),notes=['Unreal cyberpunk forest, neon wall, glowing gate and pool reflections. Three-fragment depth model for draw-order comparison. Original Korean narration, character, wave data and subtitles retained. Night Circuit added beneath the voice.'],completeFinalQA=True)
    for f in manifest['files']:
        path=DEST/f['name'];f.update(sha256=sha(path),bytes=path.stat().st_size)
    save(DEST/'delivery.json',manifest)
    sources=read(PREV/'delivery/sources.json')
    sources['footageNotes'][0]='Unreal neon forest. At 05:25 the same pixel is tested near-first, then far-first. Counts are illustrative, not a GPU benchmark. The two earlier Unity shots are retired.'
    sources['environment']={'revision':'meadow-v5','levels':['overview','order_near','occlusion','depth','water_render','interior'],'meshes':'Bioluminescent forest, luminous gate, basalt face with inset strips, crystal light clusters, wet paving. Original water simulation and MC Sample character.'}
    sources['music']={'title':'Night Circuit','bpm':80,'synthesis':'Original score. No external samples.','gameAudio':'Original game audio retained with the added score faded out.'}
    save(D/'sources.json',sources)
    save(D/'scene-plan.json',plan)
    page()
    slug='reference-video-20261210'
    project=read(P/'project.json')
    src=Path('projects')/slug/'production/local/meadow-v5/source'
    src.mkdir(exist_ok=True,parents=True)
    for key,ext in [('videoClean','clean.mp4'),('videoBurnedCaptions','captioned.mp4'),('captionsKo','ko.srt'),('captionsEn','en.srt')]:
        p=DEST/('shader-journey.'+ext);target=src/p.name
        if not target.exists():target.hardlink_to(p)
        assert sha(target)==sha(p)
        project['paths'][key]=target.as_posix()
    timeline=P/'planning/meadow-v5-edit-plan.json'
    for cut in plan['cuts']:
        cut['frames']=cut['endFrame']-cut['startFrame']
        cut['source']=cut['file']
        cut['kind']='teaching-visual' if cut['replaced'] else 'retained-encoded-cut'
    plan.update(seconds=TOTAL/60,previous='planning/garden-v4-edit-plan.json')
    save(timeline,plan)
    project['paths']['timeline']=timeline.relative_to(P.parents[1]).as_posix()
    if project['activeRevision']!='meadow-v5':
        project['previousDelivery']=project['delivery']
    project.update(status='meadow-v5-local-review-ready',activeRevision='meadow-v5',localWorkRoot=str(OUT),revisionRequest=dict(scope='Cyberpunk forest and original BGM. Same voice, captions, character and water. Local review only.',workRoot=OUT.as_posix(),requestedOn='2026-12-12'),titles={'ko':project['workingTitle']},sharedRulesEdited=True,sharedRuleIntegration={'committedByParent':'4d1c668f6','marker':policy['id']})
    project['delivery']=dict(reviewUrl='http://127.0.0.1:9353/',directory=str(DEST),durationSeconds=TOTAL/60,resolution='1920x1080',fps=60,masterSha256=sha(SUB),userApproved=False,youtubeUploaded=False,localStorageRoot=src.parent.as_posix())
    save(P/'project.json',project)
    sp.run(['node','scripts/collect-video-output.cjs',slug],check=True)
    package=src.parent/'output'/slug
    for f in manifest['files']:
        assert sha(package/f['name'].replace('shader-journey',slug))==f['sha256']
    print('verified output package',package)
if __name__=='__main__':
    if 'serve' in sys.argv:
        assert (D/'index.html').exists() and web.review.D==D
        web.ThreadingHTTPServer(('127.0.0.1',9353),web.review.RangeHandler).serve_forever()
    else:main()
