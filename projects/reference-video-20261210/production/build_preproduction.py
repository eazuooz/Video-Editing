"""Build reviewable planning artifacts; no rendering, ASR, or GPU work."""
from pathlib import Path
import hashlib, json, re

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[1]
WORK=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
def save(rel, data):
    p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

sources=[
('REF','참고 영상 전체','https://www.youtube.com/watch?v=t-9bjR1axAg','첨부 영상 전체 및 메타데이터·공식 챕터 관찰','research-reference-only'),
('VS','Microsoft vertex shader stage','https://learn.microsoft.com/en-us/windows/win32/direct3d11/vertex-shader-stage','정점별 변환·스키닝·속성 출력','primary-read'),
('RASTER','Microsoft rasterization rules','https://learn.microsoft.com/en-gb/windows/win32/direct3d11/d3d10-graphics-programming-guide-rasterizer-stage-rules','단일 샘플 픽셀 중심·top-left 규칙, multisample 차이','primary-read'),
('PS','Microsoft pixel shader stage','https://learn.microsoft.com/en-us/windows/win32/direct3d11/pixel-shader-stage','픽셀 입력 보간·출력 색·깊이·discard','primary-read'),
('INTERPOLATION','Microsoft HLSL struct interpolation','https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/dx-graphics-hlsl-struct','원근 보정, noperspective, 샘플링 조건','primary-read'),
('EARLY','Microsoft earlydepthstencil','https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/sm5-attributes-earlydepthstencil','일찍 깊이를 검사하는 조건과 최적화','primary-read'),
('PIPELINE','Microsoft pipeline stages','https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-pipeline-stages','고정 기능과 프로그래머블 단계, 출력 병합','primary-read'),
('SKIN','Unity MeshDeformation','https://docs.unity.com/en-us/engine/6000.0/script-reference/unityeditor/meshdeformation','CPU / GPU / GPUBatched; Unity GPU 경로는 컴퓨트','primary-read'),
('COMPUTE','Unity compute shaders','https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/shaders/writing-custom/class-compute-shader','컴퓨트 실행과 버퍼, 플랫폼 지원','primary-read'),
('WAVE','NVIDIA GPU Gems 2 Chapter44','https://developer.nvidia.com/gpugems/gpugems2/part-vi-simulation-and-numerical-algorithms/chapter-44-gpu-framework-solving','2D 파동 방정식의 유한 차분과 격자','primary-search-summary'),
('WATER','NVIDIA GPU Gems Chapter1','https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models','물의 높이와 법선, vertex/pixel 분업','primary-search-summary'),
('PSO','Epic avoiding runtime shader compilation','https://dev.epicgames.com/documentation/en-us/unreal-engine/optimizing-rendering-with-pso-caches-in-unreal-engine','PSO 준비·런타임 끊김·사전 준비/배포 차이','primary-read'),
('ASD','Microsoft introducing Advanced Shader Delivery','https://devblogs.microsoft.com/directx/introducing-advanced-shader-delivery/','중간 표현→GPU·드라이버에 맞는 코드, 사전 배포','primary-read'),
('ASD2026','Microsoft Advanced Shader Delivery hardware update','https://devblogs.microsoft.com/directx/advanced-shader-delivery-is-available-now-across-hardware/','현 시점에 PC도 사전 컴파일 배포 경로가 존재','primary-read'),
('CACHE','NVIDIA Auto Shader Compilation','https://www.nvidia.com/ko-kr/geforce/news/nvidia-app-dlss-4-5-dynamic-multi-frame-generation-available-now/','드라이버 업데이트 이후 재컴파일을 미리 수행하는 기능','primary-read'),
('FHD01','Lies of P independent footage candidate','https://www.youtube.com/watch?v=vEdrgsiYf70','4K/FHD60 스트림 확인; 시작35초 FHD60 확보, 로딩 화면은 없음','downloaded-not-selected'),
]
save('research/sources.json',{'asOf':'2026-12-10','items':[dict(id=i,title=t,url=u,support=s,status=st) for i,t,u,s,st in sources],
 'footageNotes':['FHD01의 실제 시작35초는 게임 오프닝이며 셰이더 컴파일 대기 화면이 아니다. 질문 도입용 채택 불가. 워터마크 HSM이 보이고 업로더명과 달라 원제작·이용 조건 재확인 필요.','원본 REF 영상과 그 자산·완성 도식은 편집 소스로 사용하지 않는다.','우선안은 보유 게임 또는 자체 Unity 빌드의 실제 준비 화면을1920×1080로 직접 촬영. 자체 빌드라면 우리 Unity 시연으로 표시. 자료가 없는데 컴파일 숫자/지연을 꾸미지 않는다.']})

facts=[
 ('F01','R03,R04','정점 셰이더는 클립 공간 위치 등 속성을 출력한다. 실제 화면 샘플 선택은 후속 단계다.','VS,PIPELINE'),
 ('F02','R05,R06','스키닝은 vertex shader 전용이 아니다. Unity6 GPU/GPUBatched는 compute다.','SKIN,VS'),
 ('F03','R08','픽셀 중심 포함 예시는 단일 샘플 기본 조건. 경계에는 top-left 규칙, MSAA는 여러 샘플.','RASTER'),
 ('F04','R10,R11','정점 UV를 내부로 보간하며 기본 원근 투영에는 perspective correction을 쓴다.','INTERPOLATION'),
 ('F05','R12','단순 Lambert 확산광 모형. 실제 material은 반사/여러 광원 등을 추가할 수 있다.','VS,PS'),
 ('F06','R14,R17','깊이를 검사·기록하는 불투명 조건에서 앞뒤 가림을 처리한다. 투명 블렌딩 순서는 별도다.','PIPELINE,PS'),
 ('F07','R17','해설용0–1과 실제raw depth 또는 미터를 섞지 않는다. 실제UnityAPI/플랫폼의 reversed-Z 확인을 촬영 로그에 기록.','PIPELINE'),
 ('F08','R18,R19','Early-Z는 가능한 조건에서 색 계산을 줄인다. discard/깊이 출력/UAV 등 실제 파이프라인 상태를 검사.','EARLY'),
 ('F09','R20','GPU 코어와 CPU 코어를 같은 물건처럼 비교하지 않고 병렬 처리 역할만 설명.','COMPUTE'),
 ('F10','R21,R22,R23','한정된2D파동 격자모형과 ping-pong 결과를 사용. 동일 높이표를 시연/법선/메시에서 재사용.','WAVE,WATER,COMPUTE'),
 ('F11','R28,R29','게임의중간표현에서 GPU/드라이버코드로 이어지는 컴파일과 PSO생성을 구분.','ASD,PSO'),
 ('F12','R30,R31','현재PC도컴파일결과사전배포가존재한다. 항상플레이어PC에서만가능하다고말하지않는다.','ASD2026'),
 ('F13','R30,R32','스터터나캐시재구축은실제로그가있을때만실측주장. 로딩문구만으로매번전체컴파일이라고판정하지않는다.','PSO,CACHE')]
save('research/fact-checks.json',{'items':[dict(id=i,segments=s.split(','),claim=c,sourceIds=r.split(',')) for i,s,c,r in facts], 'notMeasured':['원본 오버드로 수치','우리 Unity 실제 GPU 호출 수','우리 빌드 컴파일 프레임 타임','상용 게임 내부 GPU 구현']})

base='Assets/ThirdParty/YamyamAssetLibrary/'
assets=[
('town',base+'020-old-town-environment-town-and-courtyards-godot-unity-blend/EmaceArt/19th Century Town and Courtyards/Prefabs/Bld/EA_BLD_House_02a_PRE.prefab',20,'지속 테스트베드의 건물; 초기01a는 작은 목조 구조물이라 실제 샘플 확인 후02a로 교체'),
('wall',base+'020-old-town-environment-town-and-courtyards-godot-unity-blend/EmaceArt/19th Century Town and Courtyards/Prefabs/Walls/EA_concrete_wall_01a_PRE.prefab',20,'캐릭터 앞의 가림 대상'),
('tree',base+'020-old-town-environment-town-and-courtyards-godot-unity-blend/EmaceArt/19th Century Town and Courtyards/Prefabs/Nature/EA_Tree_01a_PRE.prefab',20,'거리/배경/후처리 기준 대상'),
('actor',base+'047-philipp-stylized-modular-low-poly-character/EmaceArt/Character#1 PHILIPP/Tourists/Prefabs/EA_C_Tourist_idle_03_Bottle_1.prefab',47,'실제 기존 리그와 팔동작; 같은 캐릭터의점/UV/표면/깊이'),
('walk',base+'047-philipp-stylized-modular-low-poly-character/EmaceArt/Character#1 PHILIPP/Tourists/Prefabs/EA_C_Tourist_walk_01.prefab',47,'필요한 전경 등장 및 최종 완성 장면'),
('armClip',base+'047-philipp-stylized-modular-low-poly-character/EmaceArt/Character#1 PHILIPP/Tourists/Animations_Humanoid/Tourist_idle_03_Bottle_1.anim',47,'기존 팔 굽힘 클립을사용. 캡처전 실제팔 가림과뷰 검수')]
catalog=json.loads((REPO/'shared/assets/unity-asset-library.json').read_text(encoding='utf-8-sig'))
products={x['index']:x for x in catalog['products']}
records=[]
for i,p,n,purpose in assets:
    f=REPO/'unity/VideoEditing'/p;meta=Path(str(f)+'.meta')
    records.append(dict(id=i,path=p,purpose=purpose,exists=f.exists(),sha256=digest(f) if f.exists() else None,
     guid=re.search(r'guid:\s*(\w+)',meta.read_text()).group(1) if meta.exists() else None,
     sourceUrl=products[n]['publicProductUrl'],license='EmacEArt Asset License; personal/commercial own projects permitted, standalone asset redistribution prohibited; public product License section checked2026-12-10',
     visualStatus='selected-file-exists; not newly rendered in this task'))
save('planning/unity-assets.json',{'editor':'6000.6.0f1','pipeline':'URP17.6.0','catalog':'shared/assets/unity-asset-library.json','assets':records,
 'sourceProtection':'Copy dependency closure only into separate LocalUnity project; do not modify shared vendor files or publish source asset files.',
 'existingModuleCandidate':'projects/game-math-pipeline-shaders/production/unity-staging (read-only reference; no assumption that its present output satisfies this new script)',
 'sceneTarget':'D:/YamyamProduction/reference-video-20261210/analysis-v1/LocalUnity/Assets/VideoScenes/ShaderJourney'})

# Ordered role mapping, rather than approximate timestamps pretending to be final audio bindings.
rows=[
('R01','실제 게임/자체 빌드의 준비 화면','사용자 대기 경험','준비 표시 관찰','컴파일 질문','셰이더 역할','loading','FHD01 rejected; new1080capture needed'),
('R02','같은 완성 거리→입력좌표→처리 흐름','완성 이미지','데이터와 처리 단계 분해','파이프라인','정점','overview','Unity + MotionCanvas'),
('R03','캐릭터→점 표시','실제메시','정점 일부선택','위치목록','투영','vertices','Unity'),
('R04','카메라·스크린·근/원거리기둥','정점위치','MVP변환·시선선','투영위치','변형전정점','projection','Unity; actualCamera projection'),
('R05','기존병들기애니메이션→팔확대','리그·클립','골격재생','굽힌팔','피부정점','skinning','Unity; importedAnimation'),
('R06','선택정점·뼈별영향·완성팔','boneWeights/bindPoses','가중변환','같은정점의변형','삼각형','weights','Unity readback; do not hardcode50/50'),
('R07','같은메시정점→선→삼각형','triangles index','한triangle선택','표면','삼각형coverage','mesh','Unity'),
('R08','선택삼각형확대·샘플격자','3 projectedvertices','coverage test','covered samples','색계산','coverage','MotionCanvas from numericdata'),
('R09','실루엣→단색→실제텍스처','covered samples','fragmentcolor','색칠된형상','UV','color','Unity'),
('R10','캐릭터옷의한삼각형↔atlas','mesh UV','대응점선택','vertex UV','보간','uv','Unity data + MotionCanvas'),
('R11','같은삼각형내부샘플→색','3 UV / clipW','perspective-correct interpolate','sample UV/color','법선','interpolation','our math; clear illustrative overlay'),
('R12','표면N과광원L방향→밝기','worldnormal/light','max(0,dot(N,L))','확산광','픽셀다른활용','normal','Unity shader + linkedarrows'),
('R13','평면창문·디졸브동일배경','view/UV/noise','interior lookup / clip','색/폐기결과','가림','effects','Unity actual shaders'),
('R14','벽뒤캐릭터가잘못덮임→깊이OFF라벨','wall/actor draws','ZTest Always','잘못된가림','깊이필요','occlusion','Unity deliberate setting'),
('R15','같은거리4레이어→한칸덧칠','far-to-near layers','paintover','overdraw count','가림검사','painter','illustrative layers with count'),
('R16','카메라·벽·사람깊이기록','geometry/viewdepth','depthwrite','depthmap','한샘플비교','depth','Unity normalizedlinear distance labeled'),
('R17','같은한샘플의3깊이','illustrative depths','compare/write','nearest surface','early reject','depth_compare','MotionCanvas; illustrative explicitly'),
('R18','색→비교 vs 비교→색','same samples','early rejection','saved shading steps','actualscene','earlyz','teaching algorithm, not hardware measurement'),
('R19','동일구도near/farorder','opaque draw order','depthtest','same correctocclusion','GPU compute','draw_order','actual render + counter only if measured'),
('R20','병렬작업도식→같은거리웅덩이','independent items','dispatch','heightwork','neighbors','compute','Unity + simplediagram'),
('R21','물웅덩이충격→heightgrid','current/previous grid','impulse','centerheight','stencil','water_impulse','Unity deterministic data'),
('R22','한칸4이웃→다음표','current+previous','finite difference damped','nextheightbuffer','mesh displacement','water_grid','same buffer data; no fake ripple'),
('R23','같은표→vertex변위→법선','heightfield','vertex sample / finite derivative','litwave','image','water_render','Unity compute/vertex/fragment'),
('R24','완성scene→screen texture','camera color','fullscreen pass','postoutput','bloom','post','Unity render texture'),
('R25','원본/threshold/blur/합성','same camera color','bright filter+blur+add','bloom','depth reuse','bloom','Unity real intermediary textures'),
('R26','R16깊이→초점거리→흐림','same color+depth','circle ofconfusion','depth offield','wholepipeline','dof','Unity render texture actual viewdepth'),
('R27','오늘장면thumbnail→처음준비화면','prioroutputs','recap','compiledprogramneed','machinecode','return_hook','MotionCanvas + same openingfootage'),
('R28','CPUISA동일계열→GPU다른코드','programtarget','hardware-specific translation','codevariants','intermediate','machine','MotionCanvas'),
('R29','IR→driver→GPU / PSO','DXIL/SPIR-V/state','compile/create','runnablepipeline','whenprepare','compile','MotionCanvas; factual schematic'),
('R30','콘솔고정환경→지연프레임','pipeline notready','compilation wait','longframe','preparebefore','stutter','actual log required; otherwise labeled timing model'),
('R31','로딩/사전배포→플레이','same requiredpipeline','prepareearlier','readybeforefirstuse','cache','warmup','schematic; no inventedbenchmark'),
('R32','cache write/read→versionchange','compiledartifact+key','reuse/checkinvalidate','ready/rebuild','summary','cache','MotionCanvas'),
('R33','우리단계썸네일→완성거리','alloutputimages','summarize answer','firstquestionanswered','end','summary','actual newshots; final10srecap maintained')]
script=json.loads((ROOT/'script/narration.ko.json').read_text(encoding='utf-8'))
segs={x['id']:x for x in script['segments']}
scenes=[]
for i,(ident,visual,inp,op,out,nxt,mode,tool) in enumerate(rows):
    scenes.append(dict(shotId=f'S{i+1:02d}',narrationId=ident,referenceRange=segs[ident]['reference'],chapter=segs[ident]['chapter'],visual=visual,input=inp,operation=op,output=out,nextInput=nxt,mode=mode,tool=tool,
     frameClock='actual approved WAV start/end; unbound',cameraPolicy='Same courtyard and actor; analytical inserts retain selection marker; return to same view',
     measurementKind='engine-readback' if mode in ['vertices','weights','mesh','uv'] else 'mixed-see-tool-and-label',
     status='planned-not-captured',finalFrameTimecodes=None))
save('planning/scene-plan.json',{'schemaVersion':1,'scene':'ShaderJourney courtyard','width':1920,'height':1080,'fps':60,'voiceTimingBound':False,'scenes':scenes})

lines=['# 원본 → 새 대본 → 실제 자료 대응표','',
'새 대본은 33개 문단이다. 공식 챕터 순서를 유지하며 필요한 조건을 보완했다. 시각은 원본 관찰 구간이고 최종 새 영상의 길이는 아직 측정하지 않았다. 실제 TTS·Unity 촬영·합성·전체 재생 QA는 다음 단계다.','',
'[독립 대본](../script/full-script.ko.md) · [씬 계획](scene-plan.json) · [자산 목록](unity-assets.json) · [사실 검증](../research/fact-checks.json) · [규칙 비교/최소 제안](rules-comparison.md)','',
'| 원본 | 새 문단 | 새 화면과 설명 역할 | 결과 → 다음 입력 | 현재 상태 |','|---|---|---|---|---|']
for s in scenes:lines.append(f"| {s['referenceRange']} | {s['narrationId']} {s['chapter']} | {s['visual']} | {s['output']} → {s['nextInput']} | 설계 완료 / 촬영 전 |")
(ROOT/'planning/correspondence.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
md=['# '+script['title'],'','제작용 독립 한국어 대본 · 33문단 · 음성 생성 전','']
for s in script['segments']:md += [f"## {s['id']} · {s['chapter']}",'',s['text'],'']
(ROOT/'script/full-script.ko.md').write_text('\n'.join(md),encoding='utf-8')
(ROOT/'script/readthrough.ko.txt').write_text('\n\n'.join(s['text'] for s in script['segments']),encoding='utf-8')

original=Path('C:/Users/1/Downloads/유니티 로우폴리 에셋/videoplayback.mp4')
evidence={'sourcePath':str(original),'sha256':digest(original),'duration':573.254240,'width':640,'height':360,'fps':30,
 'sampling':{'intervalSeconds':5,'count':115,'allContactSheetsReviewed':True},'audio':{'cpuASR':'whisper-tiny completed','humanFullListening':False,'unreliableMachineRepetitions':True},
 'motion':'sampled-frame sequence reviewed; not every frame motion reviewed','sourceUrl':'https://www.youtube.com/watch?v=t-9bjR1axAg','sourceChannel':'데브조생','sourceTitle':'셰이더가 하는 일부터 셰이더 컴파일까지',
 'newProduction':{'tts':False,'unityCapture':False,'fullRender':False,'reviewLink':False},'analysisMediaRoot':str(WORK)}
save('research/evidence.json',evidence)
print('33 scene mappings, source/fact/asset manifests, narration review and evidence written.')
