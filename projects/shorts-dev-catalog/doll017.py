"""Centimetre stage for the 017 custom Unreal materials. All shapes are ours.
Camera at the origin looks along +X. Y is screen-right, Z is up.
This exports geometry and lighting instructions, never rendered pictures.
"""
from shade017 import *
from math import asin,atan2,degrees,hypot
def xyz(v):return [round(n,5) for n in v]
face=(22,22,25)
def skin(y,z):
 a,b,c=face
 return -a*sqrt(1-(y/b)**2-(z/c)**2)
def normal(y,z):
 x=skin(y,z);return unit([x/face[0]**2,y/face[1]**2,z/face[2]**2])
def bust():
 result=[]
 def part(id,at,r,paint,roll=0,mesh='Sphere',group='skull'):
  assert all(t>0 for t in r)
  result.append(dict(id=id,mesh=mesh,paint=paint,cm=xyz(at),radius=xyz(r),scale=xyz([v/50 for v in r]),roll=roll,parent=group))
 part('head',(0,0,0),face,'skin')
 part('neck',(2,0,-25),(8,8,14),'skin',group='body')
 part('bob',(9,0,4),(19,24,24),'hair')
 part('crown',(2,0,16),(21,24,13),'hair')
 part('bun',(10,-12,26),(11,12,10),'hair')
 part('tie',(6,-9,23),(10,11,4),'seam',-15)
 for s in [-1,1]:
  k='L' if s<0 else 'R'
  part('ear'+k,(0,s*21,-1),(5,4,6),'skin')
  part('earring'+k,(-3,s*23,-7),(2.6,2.6,2.6),'metal')
  part('lock'+k,(-6,21*s,6),(6,4.3,14),'hair',s*9)
  x=skin(8,2)
  # Separate eyes and pupil shells. Rotate about the local centre during a blink.
  part('eye'+k,(x,8*s,2),(1.75,3.25,4.8),'white')
  part('iris'+k,(x-1.52,7.55*s,2.3),(.88,2.23,3.6),'iris')
  part('pupil'+k,(x-2.2,7.5*s,2.6),(.44,1.3,2.2),'ink')
  part('glint'+k,(x-2.6,7.5*s-.66,3.5),(.33,.68,.72),'white')
  part('brow'+k,(skin(8,9)-.6,8*s,9),(1.1,4.1,.85),'ink',s*9)
  part('collar'+k,(-8,10*s,-31),(5,5,13),'denim',s*37,group='body')
  part('edge'+k,(-12.5,10*s,-31),(1,1.8,13),'seam',s*37,group='body')
  part('sleeve'+k,(2,25*s,-49),(11,10,17),'denim',s*12,group='body')
 part('nose',(-21.3,0,-3.6),(3.4,2.08,2.75),'skin')
 for j in range(-4,5):
  y=j*.95;z=-10.3+.091*y*y
  part('smile'+str(j),(skin(y,z)-.42,y,z),(.7,.82,.54),'ink',-j*8.5)
 for i,(y,z,r,roll) in enumerate([(-15,16,10,29),(-8,19,8,29),(0,21,7,29),(8,19,9,-29),(14,15,12,-28)]):
  part('bang'+str(i),(-16,y,z),(5.6,6,r),'hair',roll)
 part('clip',(-21,15,13),(2.1,4.5,1.6),'metal',21)
 part('jacket',(2,0,-48),(13,26,20),'denim',group='body')
 part('shirt',(-8,0,-41),(5.3,9,14),'seam',group='body')
 part('snap',(-14,0,-39),(2,2.4,2.4),'metal',group='body')
 assert len({r['id'] for r in result})==len(result)
 return result
pigment=dict(skin=['ffc298','b65c71'],hair=['48215b','26152f'],ink=['291324','241225'],denim=['168992','162948'],seam=['ffb51d','b75528'],metal=['c7f6ff','486ac5'],white=['fffdf9','e2f8fd'],iris=['41ceba','174568'])
def project(at):
 x,y,z=at;f=540/tan(radians(20));return [540+f*y/x,540-f*z/x]
def rig(d=210,y=0,cz=-11):
 return [d,y,-cz]
def add(a,b):return [x+y for x,y in zip(a,b,strict=True)]
def extent(actors,origin):
 pts=[]
 for a in actors:
  # Bounding corners include the local roll and frontmost X.
  x,y,z=add(origin,a['cm']);r,u,v=a['radius'];theta=radians(a['roll'])
  dy=abs(u*cos(theta))+abs(v*sin(theta));dz=abs(v*cos(theta))+abs(u*sin(theta))
  for s in [-1,1]:
   for t in [-1,1]:pts.append(project((x-r,y+s*dy,z+t*dz)))
 return xyz([min(a for a,b in pts),min(b for a,b in pts),max(a for a,b in pts),max(b for a,b in pts)])
def preflight():
 ev=read(P/'trials/017-shade-math.json');draft=read(P/'drafts/017-framing.json')
 assert sha(Path(ev['result']))==ev['sha256'] and sha(P/'shade017.py')==ev['toolSha']
 assert sha(P/'drafts/017-framing.json')==read(P/'trials/017-framing.json')['draftSha']
 engine=inventory()['Unreal'];folder=Path(engine['editor']).parents[2]/'Content/BasicShapes'
 parts=bust();assert set(a['paint'] for a in parts)==set(pigment)
 meshes={a['mesh'] for a in parts}|{'Plane','Cylinder','Cone','Cube'}
 pins={f'/Engine/BasicShapes/{name}':sha(folder/(name+'.uasset')) for name in sorted(meshes)}
 pairs=[rig(251,-42),rig(251,42)]
 stages=dict(twins=pairs,full=[rig(184)],outline=[rig(184),rig(368)])
 views={k:[extent(parts,o)for o in origins] for k,origins in stages.items()}
 print(views)
 assert all(min(x,y,1080-u,1080-v)>30 for group in views.values()for x,y,u,v in group)
 assert views['twins'][1][0]-views['twins'][0][2]>40
 # The lit cheek is clear of the hair, nose, mouth and pupils.
 y,z=12,-6;at=[skin(y,z),y,z];n=normal(y,z)
 arrow=add(at,[v*16 for v in n])
 dots=[[a,*xyz([dot(n,(-cos(radians(a)),sin(radians(a)),0))])] for a in range(-65,66)]
 cross=[b[0] for a,b in zip(dots,dots[1:]) if a[1]<.42<=b[1]]
 assert len(cross)==1
 mark=[]
 for o in pairs:
  p=project(add(at,o));q=project(add(arrow,o))
  assert hypot(p[0]-q[0],p[1]-q[1])>40 and all(35<v<1045 for v in p+q)
  mark.append([xyz(p),xyz(q)])
 record=dict(fov=40,units='cm',axes=['forward','right','up'],size=1080,parts=parts,colorsSRGB=pigment,meshes=pins,origins=stages,extentBounds=views,cheek=dict(at=xyz(at),normal=xyz(n),tip=xyz(arrow),projected=mark,firstLitDegree=cross[0],sweep=dots))
 path=W/('doll017-'+sha(Path(__file__))[:16]+'.json')
 if path.exists():assert read(path)==record
 else:store(path,record)
 note=dict(n=17,geometry=path.as_posix(),sha256=sha(path),plan=sha(P/'drafts/017-framing.json'),source=sha(Path(__file__)),math=sha(P/'trials/017-shade-math.json'),engine=engine['version'],parts=len(parts),views=views,cheekSwitch=cross[0],predictedArrows=mark,engineCapture=False,visualReview=False,nextTest='언리얼에서 조명 각도를 바꾸며 볼의 밝기와 머리카락 가림을 촬영한다. 눈을 깜박일 때 눈동자와 반사점이 동시에 가려지는지 확인한다.')
 store(P/'trials/017-doll.json',note)
 print(len(parts),mark,cross)
if __name__=='__main__':preflight()
