"""025. Contact geometry for an original animated fitting room, units in centimetres."""
from decisions import *
from math import atan2, cos, sin, acos, asin, hypot, isclose, radians, degrees

def pose(angle,mode,heel=8):
 # A smooth transition from standing to sitting. The shank is vertical in this isolated test.
 assert 0<=angle<=90 and 0<=heel<=12
 assert mode in ('flat','intersect','lift','shorten')
 if mode=='flat':heel=0
 thigh,shin,ankle,foot=44,42,7,19
 if mode=='shorten':shin-=heel
 footPitch=asin(heel/foot)
 joint=ankle+(0 if mode=='intersect' else heel)
 knee=joint+shin
 hip=knee+thigh*cos(radians(angle))
 head=hip+79
 hipX= -thigh*sin(radians(angle))
 toe=(foot*cos(footPitch),joint-ankle-heel)
 return dict(ankle=joint,knee=knee,hip=hip,head=head,hipX=hipX,lowerLeg=shin,shoePitch=degrees(footPitch),
             shoeContact=toe[1],toeX=toe[0],seatGap=hip-49 if angle==90 else None,handMiss=hip-93 if angle==0 else None)

def reach(a,b,x,y,side):
 # A two-link limb. Refuse a target beyond the physical reach, without stretching the bones.
 assert a>0 and b>0 and side in (-1,1)
 d=hypot(x,y)
 if not (abs(a-b)<d<=a+b):return None
 phi=atan2(y,x)+side*acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d))))
 p,q=a*cos(phi),a*sin(phi)
 assert isclose(hypot(x-p,y-q),b,abs_tol=1e-7)
 return [p,q]

def test():
 out={}
 for heel in (0,4,8,12):
  for degree in range(91):
   baseline,clip,lift,fix=[pose(degree,m,heel) for m in ('flat','intersect','lift','shorten')]
   assert clip['shoeContact']==-heel and lift['shoeContact']==fix['shoeContact']==0
   for key in ['head','hip','knee']:
    assert baseline[key]==fix[key]==clip[key] and isclose(lift[key]-heel,baseline[key],abs_tol=1e-7)
   assert fix['lowerLeg']==baseline['lowerLeg']-heel
   if degree==0:assert lift['handMiss']==heel and fix['handMiss']==0
   if degree==90:assert abs(lift['seatGap']-heel)<1e-7 and abs(fix['seatGap'])<1e-7
 for mode in ('flat','intersect','lift','shorten'):
  out[mode]=[pose(a,mode)for a in (0,45,90)]
 # Test a fixed handle at 46 cm from the shoulder line, 24 cm below the original shoulder.
 out['arm']={m:reach(31,27,46,-24-out[m][0]['handMiss'],-1) for m in ('flat','lift','shorten')}
 assert all(out['arm'].values()) and out['arm']['flat']==out['arm']['shorten']!=out['arm']['lift']
 assert reach(31,27,46,-36,-1) is None and reach(31,27,0,0,1) is None
 return out

def proof():
 ref=P/'trials/025-reference-listening.json'
 assert sha(ref)=='b0e5ae02be6442c5d6662bead09b1d2d090ba99ed4e80f4ce56e8789c8ccf09c'
 candidates={}
 for item in ['011/Character_3_1_1.fbx','011/Walk_A.fbx','001/Chair_1_A.fbx']:
  path,=locate('Unity',item)
  candidates[item]=dict(path=path,sha256=sha(R/path),meta=sha(R/(path+'.meta')))
 return dict(n=25,model=sha(Path(__file__)),reference=sha(ref),unit='cm',cases=test(),engines=inventory(),assets=candidates,
    sources=['https://docs.unity3d.com/6000.0/Documentation/Manual/InverseKinematics.html',
             'https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-two-bone-ik-in-unreal-engine'],
    selection='두 엔진 모두 손이 닿을 목표점을 줄 수 있다. Unity에서는 011 걷기와 인물, 001 의자 파일을 확인했고 손잡이 높이를 고정한 채 무릎, 골반, 손의 위치를 같은 카메라로 비교할 수 있다. Unreal에서는 같은 인물의 뼈를 새로 연결한 뒤 Two Bone IK의 목표와 팔꿈치 방향을 맞춰야 한다. Unity 시험을 우선한다.',
    limits='정강이가 수직인 정지 자세와 앉는 동작의 모형이다. 8cm는 예시다. 걷는 동작에서는 땅에 닿는 발과 무릎 각도를 따로 확인한다. 실제 심즈의 수치, 충돌 규칙, 내부 구현으로 설명하지 않는다.',
    pilot=False,gameLocked=False,scriptLocked=False,final=False)
if __name__=='__main__':
 doc=proof()
 f=P/'trials/025-contact-model.json'
 if not f.exists():store(f,doc)
 assert read(f)==doc
 print('025 model',sha(f),{k:(v[0]['shoeContact'],v[0]['handMiss'],round(v[-1]['seatGap'],4))for k,v in doc['cases'].items() if k!='arm'})
