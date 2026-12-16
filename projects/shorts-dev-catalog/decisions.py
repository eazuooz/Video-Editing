"""Bind each demonstration to explicit dialogue and compare both engine options before narration lock."""
from series import *
from functools import lru_cache
import re
policy='script-demo-engine-choice-v1'
unity='unity/VideoEditing'
unreal='unreal/VideoEditing/VideoEditing.uproject'
projects={'Unity':unity,'Unreal':unreal}
def inventory():
 u=(R/unity/'ProjectSettings/ProjectVersion.txt').read_text('utf8').splitlines()[0].split()[-1]
 e=read(R/unreal)['EngineAssociation']
 c={'Unity':(u,f'C:/Program Files/Unity/Hub/Editor/{u}/Editor/Unity.exe'),
    'Unreal':(e,f'C:/Program Files/Epic Games/UE_{e}/Engine/Binaries/Win64/UnrealEditor-Cmd.exe')}
 return {k:dict(version=v,project=projects[k],editor=x,installed=Path(x).is_file()) for k,(v,x) in c.items()}
@lru_cache(None)
def locate(engine,asset):
 assert '..' not in asset and not Path(asset).is_absolute()
 if engine=='Unity':
  pack,name=asset.split('/',1)
  assert re.fullmatch('[0-9]{3}',pack) and Path(name).name==name
  paths=sorted((R/unity/'Assets/ThirdParty/YamyamAssetLibrary').glob(pack+'-*/**/'+name))
 else:
  root=R/unreal;paths=[root.parent/'Content'/asset]
 return [f.relative_to(R).as_posix() for f in paths if f.is_file()]
def planpath(n):return P/'plans'/f'{n:03}.json'
def video_seconds(probe):
 if 'format' in probe:
  return float(probe['format']['duration'])
 # A silent, complete excerpt may carry only the elementary stream clock.
 from fractions import Fraction
 video,=probe['streams']
 if video['codec_type']!='video' or video['start_pts']!=0:
  raise ValueError('Expected a single silent video starting at zero')
 ticks=video['duration_ts']
 frames=int(video['nb_frames'])
 rate=Fraction(video['avg_frame_rate'])
 unit=Fraction(video['time_base'])
 if type(ticks)!=int or min(rate,unit,frames,ticks)<=0 or ticks*unit*rate!=frames:
  raise ValueError('Inconsistent excerpt length')
 return float(ticks*unit)

def check(n,x,env,lock=False):
 assert n in scope and x['n']==n and x['policy']==policy and x['game'] in x['title']
 assert set(x['refmap'])==set(scope[n]['refs']) and all(x['refmap'].values())
 lines=x['lines'];assert [l['id'] for l in lines]==list(range(1,len(lines)+1))
 for l in lines:
  assert re.fullmatch('[GD][1-9][0-9]*',l['shot']) and l['ko'].strip() and l['en'].strip()
 shots={l['shot'] for l in lines}; demos={s for s in shots if s.startswith('D')}
 assert demos and shots-demos
 decisions=x['experiments']
 assert len(demos)==len(decisions) and demos=={s['shot'] for s in decisions}
 result=[]
 for s in decisions:
  engine=s['engine'];assert s['project']==projects[engine]
  assert s['cues']==[l['id'] for l in lines if l['shot']==s['shot']]
  assert all(s[k].strip() for k in ['question','change','result','why','needs','assets'])
  assert all(k in s['why'] for k in projects)
  assets=locate(engine,s['assets'])
  ready=env[engine]['installed'] and bool(assets)
  result.append(dict(shot=s['shot'],engine=engine,assets=assets,installed=env[engine]['installed'],inputsFound=ready))
  if lock:
   assert ready and read(planpath(n))==x
   pilot=read(Q/f'{n:03}'/'pilot.json')
   assert pilot['planSha']==sha(planpath(n))
   proof=pilot['experiments'][s['shot']]
   assert proof['engine']==engine and proof['matchesExplanation'] is True and proof['observation'].strip()
   for key in ['capture','diagnostics']:
    p=Q/f'{n:03}'/proof[key]['path']
    assert p.resolve().is_relative_to((Q/f'{n:03}').resolve()) and p.stat().st_size>0 and sha(p)==proof[key]['sha256']
 if lock:
  assert x['status']=='locked'
  assert all(l['shot'] in x['gameShots'] for l in lines if l['shot'].startswith('G'))
  for g in x['gameShots'].values():
   assert re.fullmatch('[A-Za-z0-9_-]{11}',g['clip'])
   r=D/'game'/g['clip'];e=read(r/'evidence.json')
   assert e['id']==g['clip'] and sha(r/e['name'])==g['sha256']==e['sha256']
   stream=e['probe']['streams'][0]
   assert stream['width']>=1920 and stream['height']>=1080
   assert 0<=g['start']<g['end']<=video_seconds(e['probe']) and g['observation'].strip() and g['localScopeChecked'] is True
 return result
def collect():
 assert read(R/'shared/publishing/video-production-control.json')['scriptDemoEngineChoice']['id']==policy
 env=inventory();plans={}
 for n in scope:
  if not planpath(n).is_file():continue
  x=read(planpath(n));checks=check(n,x,env,x['status']=='locked')
  plans[n]=dict(sha256=sha(planpath(n)),checks=checks,draft=x)
 return env,plans
if __name__=='__main__':
 env,plans=collect()
 print(env)
 for n,p in plans.items():print(n,[(x['shot'],x['engine'],x['inputsFound']) for x in p['checks']])
