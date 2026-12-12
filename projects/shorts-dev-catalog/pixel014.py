"""Reference vectors for the 014 Unreal material. CPU expectations, never publish as a capture."""
from decisions import *
import math
nx,ny=16,12
water=7
def src(x,y,phase,stage):
 off=(2 if stage==2 else round(2*math.sin(1.37*y+phase))) if stage>=2 and y>=water else 0
 return min(nx-1,max(0,x+off)),y
def light(x,y,phase,stage,c):
 if stage==1:c=(*c[:2],c[2]+.12)
 if stage>=4:
  a=.045*(1+math.sin(.8*x+1.1*y+phase))
  c=tuple(v*(1-a)+a for v in c)
 if stage>=5:
  w=max(0,1-math.hypot(x-10,y-3)/6)**2
  c=tuple(v+f*w for v,f in zip(c,(.32,.22,0)))
 return [round(min(1,max(0,v)),6) for v in c]
def test():
 draft=P/'drafts/014-preflight.json';x=read(draft);env=inventory();checked=check(14,x,env)
 assert all(q['inputsFound'] and q['engine']=='Unreal' for q in checked)
 fixture=P/'fixtures';files=['014-coordinates.hlsl','014-light.hlsl']
 vectors=[];count=0
 for phase in [0.,1.5,3.0]:
  for stage in range(6):
   for y in range(ny):
    for u in range(nx):
     a,b=src(u,y,phase,stage);count+=1
     assert 0<=a<nx and b==y
     if y<water or stage<2:assert a==u
     if y>=water and stage==2:assert a==min(nx-1,u+2)
     if stage>=3:assert abs(a-u)<=2
     if (u,y) in [(0,10),(8,9),(10,3),(15,11),(10,8),(4,3)]:
      vectors.append(dict(stage=stage,phase=phase,destination=[u,y],read=[a,b],uv=[(a+.5)/nx,(b+.5)/ny],rgb=light(u,y,phase,stage,(.15,.25,.38))))
 assert src(8,9,0.,2)==(10,9)
 assert src(10,3,0.,2)==(10,3)
 assert len({src(8,9,t,3) for t in [0.,1.5,3.]})>=2
 assert light(10,3,0.,5,(0,0,0))[0]>light(10,3,0.,4,(0,0,0))[0]
 assert light(4,3,0.,5,(0,0,0))==light(4,3,0.,4,(0,0,0))
 return dict(plan=sha(draft),inputShaders={k:sha(fixture/k) for k in files},environment=env['Unreal'],assetSha={k:sha(R/k) for q in checked for k in q['assets']},
  grid=[nx,ny],waterFrom=water,lamp=[10,3],colorIn=[.15,.25,.38],checks=count,vectors=vectors,
  test='Read X=10 for output X=8 in row 9. The reflection moves left while the physical lamp stays at X=10. Verify the UV conversion on a padded viewport and render at fixed exposure.',
  materialCompiled=False,engineCaptured=False)
if __name__=='__main__':
 x=test();store(P/'fixtures/014-sampling.json',x)
 print(x['checks'],len(x['vectors']),x['assetSha'].keys())
