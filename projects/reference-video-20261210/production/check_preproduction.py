"""CPU checks of editorial coverage, source asset existence and numerical diagrams."""
from pathlib import Path
import json, math, subprocess
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
WORK=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
script=json.loads((ROOT/'script/narration.ko.json').read_text(encoding='utf-8'))
plan=json.loads((ROOT/'planning/scene-plan.json').read_text(encoding='utf-8'))
assets=json.loads((ROOT/'planning/unity-assets.json').read_text(encoding='utf-8'))
checks=[]
def check(name,condition,detail=''):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
check('every narration segment has exactly one ordered scene', [s['id'] for s in script['segments']]==[s['narrationId'] for s in plan['scenes']])
check('33 scenes retain input-operation-output-nextInput',len(plan['scenes'])==33 and all(all(s[k] for k in ['input','operation','output','nextInput']) for s in plan['scenes']))
check('all selected imported asset files exist',all(a['exists'] and a['sha256'] and a['guid'] for a in assets['assets']))
# A slanted triangle disproves the misleading arithmetic-mean UV example.
b=np.array([1/3,1/3,1/3]);w=np.array([1,2,4]);uv=np.array([[0,0],[1,0],[0,1]])
weights=(b/w)/(b/w).sum();answer=weights@uv
check('perspective-correct interpolation retains normalized weights',abs(weights.sum()-1)<1e-12)
check('perspective-correct UV differs from screen barycentric mean',np.linalg.norm(answer-b@uv)>.1)
# Opaque nearest-surface result should not depend on input ordering.
depths=[(.8,'building'),(.4,'actor'),(.2,'wall')]
def draw(seq):
    depth=1;name=None;shading=0
    for d,n in seq:
        if d<depth: depth,name=d,n;shading+=1
    return name,shading
check('depth comparison keeps nearest opaque surface for both orders',draw(depths)[0]==draw(depths[::-1])[0]=='wall')
check('illustrative early depth count changes with order',draw(depths)[1]==3 and draw(depths[::-1])[1]==1,'Educational single-sample counts only; not GPU performance measurements.')
# Check the stable wave model before GPU implementation. Domain and rule match .compute.
n=33;yy,xx=np.mgrid[:n,:n];previous=np.zeros((n,n));current=-.8*np.exp(-((xx-n//2)**2+(yy-n//2)**2)/8);maximum=float(np.max(abs(current)))
for frame in range(480):
    nxt=np.zeros_like(current);center=current[1:-1,1:-1]
    lap=current[:-2,1:-1]+current[2:,1:-1]+current[1:-1,:-2]+current[1:-1,2:]-4*center
    nxt[1:-1,1:-1]=(2*center-previous[1:-1,1:-1]+.22*lap)*.997
    previous,current=current,nxt;maximum=max(maximum,float(np.max(abs(current))))
check('wave has no divergent/nonfinite state at 480 updates',np.isfinite(current).all() and maximum<10,f'max absolute amplitude={maximum:.6f}; CPU prototype only')
check('wave boundary remains fixed',not np.any(current[[0,-1],:]) and not np.any(current[:,[0,-1]]))
flat=np.zeros((5,5));check('flat initial water remains flat',np.count_nonzero(2*flat-flat+.22*(np.roll(flat,1,0)+np.roll(flat,-1,0)+np.roll(flat,1,1)+np.roll(flat,-1,1)-4*flat))==0)

# Compile only; do not start Unity or dispatch shaders/GPU work.
editor=Path('C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Data')
refs=list((editor/'NetStandard/ref/2.1.0').glob('*.dll'))+list((editor/'Managed/UnityEngine').glob('*.dll'))+[editor/'Managed/UnityEditor.dll']
refs+=list((WORK/'LocalUnity/Library/ScriptAssemblies').glob('Unity.RenderPipelines.*.dll'))
unique={}
for r in refs: unique.setdefault(r.name,r)
rsp=WORK/'shader-journey-cpu-check.rsp'
out=WORK/'ShaderJourney.CpuCompile.dll'
lines=['/nologo','/target:library','/nostdlib+','/define:UNITY_EDITOR','/langversion:latest','/out:"'+str(out)+'"']+['/reference:"'+str(p)+'"' for p in unique.values()]+['"'+str(p)+'"' for p in (ROOT/'production/unity-staging').glob('*.cs')]
rsp.write_text('\n'.join(lines),encoding='utf-8')
result=subprocess.run([str(editor/'NetCoreRuntime/dotnet.exe'),str(editor/'DotNetSdk/sdk/8.0.318/Roslyn/bincore/csc.dll'),'@'+str(rsp)],capture_output=True,text=True,encoding='utf-8')
(WORK/'csharp-compile.log').write_text(result.stdout+result.stderr,encoding='utf-8')
check('Unity C# API compile without editor startup',result.returncode==0,result.stdout+result.stderr)
report={'checks':checks,'passed':all(x['passed'] for x in checks),'gpuUsed':False,'unityStarted':False,'shaderCompilerExecuted':False,'sceneSaved':False,'captureComplete':False,'next':'Parent coordinates isolated Unity import, actual shader compile, scene generation and representative output review before full capture.'}
(ROOT/'planning/preproduction-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if report['passed'] else 1)
