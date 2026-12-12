"""Independent numeric expectations for an original 017 doll, not an engine render."""
from decisions import *
from math import cos,sin,radians,sqrt,tan,pi,isclose
def unit(v):
 length=sqrt(sum(x*x for x in v))
 assert length>0
 return tuple(z/length for z in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def facing(degree):return (sin(radians(degree)),0,cos(radians(degree)))
def diffuse(light,normal):
 a=max(0,dot(unit(light),unit(normal)))
 return dict(continuous=round(a,5),band='lit' if a>=.42 else 'shade')
def waves(u,v,t,second=True):
 # Deliberately asymmetric rates and headings.
 a=(u+.135*t)%1;b=(v-.082*t)%1 if second else (v+.135*t)%1
 return round(a,5),round(b,5)
def offset(depth_cm,vertical_fov,pixels,frame_h=1080):
 # Width of a silhouette offset parallel to the image plane at this depth.
 return 2*depth_cm*tan(radians(vertical_fov/2))*pixels/frame_h
def edge(a,b):
 z0,n0=a;z1,n1=b
 assert min(z0,z1)>0
 return dict(depth=abs(z1-z0)/min(z0,z1)>.025,normal=dot(unit(n0),unit(n1))<.76)
def shade(head,light,roof_height,extent):
 # cm in the local stage, positive Z up. Test the roof plane in front of the ray.
 assert light[2]>0
 t=(roof_height-head[2])/light[2]
 xy=[head[i]+light[i]*t for i in range(2)]
 return dict(hit=t>0 and all(abs(x)<=r for x,r in zip(xy,extent)),xy=[round(x,5) for x in xy])
def highlight(x,y,kind):
 widths={'metal':(.14,.14),'hair':(.8,.14)}
 a,b=widths[kind]
 return (x/a)**2+(y/b)**2<=1
def verify():
 plan=read(planpath(17));engine=inventory()
 assert len(check(17,plan,engine))==5 and all(e['engine']=='Unreal'for e in plan['experiments'])
 source=read(P/'trials/017-source-notes.json')
 assert sha(planpath(17))==source['planDraft']
 comp=Path(engine['Unreal']['editor']).parents[2]
 # Presence does not imply the plugins are loaded or that a capture has passed.
 files=[comp/'Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin',comp/'Plugins/Runtime/GeometryScripting/GeometryScripting.uplugin']
 env=dict(project=sha(R/unreal),version=engine['Unreal']['version'],pluginsPresent={p.name:sha(p) for p in files},tested=False)
 angles=[0,25,45,60,65,66,72,80,90]
 ramps={str(a):diffuse(facing(a),(0,0,1))for a in angles}
 assert ramps['65']['band']=='lit' and ramps['66']['band']=='shade'
 assert all(ramps[str(a)]['continuous']>ramps[str(b)]['continuous'] for a,b in zip(angles,angles[1:]))
 uv=[[t,*waves(.25,.7,t)] for t in range(6)]
 assert len(set((a,b)for t,a,b in uv))==6 and uv[1][1]>.25 and uv[1][2]<.7
 sides={str(d):[round(offset(d,40,p),6)for p in (3,7)]for d in (160,320,640)}
 for a,b in zip(sides['160'],sides['640']):assert abs(a*4-b)<.00001
 near=(260,facing(0))
 tests=[edge(near,r) for r in [(260,facing(5)),(290,facing(5)),(262,facing(55)),(300,facing(55))]]
 assert [tuple(t.values()) for t in tests]==[(False,False),(True,False),(False,True),(True,True)]
 roof=[shade((x,0,160),unit((.5,0,1)),260,(90,85)) for x in [-145,-130,0,40,45]]
 assert [r['hit']for r in roof]==[False,True,True,True,False]
 strong=diffuse(facing(0),facing(76));soft=diffuse(facing(0),unit(tuple(x+y for x,y in zip(facing(76),facing(0)))))
 assert strong['band']=='shade' and soft['band']=='lit'
 shines={k:dict(across=sum(highlight(j/100,0,k)for j in range(-100,101)),down=sum(highlight(0,j/100,k)for j in range(-100,101)))for k in ('metal','hair')}
 assert shines['metal']['across']==shines['metal']['down']==shines['hair']['down']<shines['hair']['across']
 return dict(draft=sha(planpath(17)),environment=env,mathOnly=True,engineFrames=0,approved=False,
  D1=dict(cue=[3,9],threshold=.42,lightSweep=ramps),D2=dict(cue=[10,12],uvSeconds=uv),
  D3=dict(cue=[14,18],fovDegrees=40,frameHeight=1080,widthPx=[3,7],offsetsCm=sides,seams=tests),
  D4=dict(cue=[19,23],normalBefore=strong,normalAfter=soft,roof=roof),
  D5=dict(cue=[24,26],sampleCounts=shines))
if __name__=='__main__':
 result=verify()
 target=W/('shade017-'+sha(Path(__file__))[:14]+'.json')
 if target.exists():assert read(target)==result
 else:store(target,result)
 print(target.name,sha(target),result['D1']['lightSweep']['66'],result['D5'])
