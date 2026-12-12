"""Camera study in SI units. Use a square lens for the probe, before engine tests."""
from series import *
import math
from fractions import Fraction
from statistics import mean
def position(i):return i/3
def leave(i):
 t=max(0,i/60)
 return 10*t*t if t<=1 else 20*t-10
def smooth(t):
 t=max(0,min(t,1))
 return t*t*(3-2*t)
def camera(i,mode):
 if mode=='pull':return position(i)-6-4*smooth((i-60)/30)
 if mode=='delay':return leave(i-12)-6+4*smooth((i-90)/60)
 if mode=='instant':return leave(i)-6
 return position(i)-6
def edge(z,angle,x=3.5,aspect=1):
 return x/(z*math.tan(math.radians(angle/2))*aspect)
def streak(i):
 # One new exposure every four output frames. Seven samples span half that interval.
 end=(i//4)*4
 return [float(Fraction(end*3-u,3))for u in range(7)]
def test():
 fovs=[38,75];side=3.5
 ticks=[i for i in range(451)if position(i)%10==0]
 assert all(b-a==30 for a,b in zip(ticks,ticks[1:]))
 d=[dict(angle=a,edgeDepth=round(side/math.tan(math.radians(a*.5)),5),far=round(edge(40,a),5),near=round(edge(6,a),5)) for a in fovs]
 assert d[0]['near']>1>d[1]['near'] and d[1]['far']<d[0]['far']
 # Pixel speed depends on the depth. A wider lens does not speed up the same distant marker.
 assert edge(6,75)-edge(6+1/3,75)>edge(40,75)-edge(40+1/3,75)
 pull=[position(i)-camera(i,'pull') for i in range(151)]
 assert pull[60]==6 and pull[90]==10
 gap=[leave(i)-camera(i,'delay') for i in range(181)]
 assert abs(max(gap)-10)<1e-6 and gap[0]==6 and abs(gap[-1]-6)<1e-6
 assert all(abs(leave(i)-camera(i,'instant')-6)<1e-6 for i in range(181))
 # A stripe fixed at z=10 is seen from multiple camera positions within the exposure.
 exposures=[streak(i) for i in range(60)]
 assert len(set(map(tuple,exposures)))==15
 assert all(abs(s[0]-s[-1]-2)<1e-6 and len(s)==7 for s in exposures)
 spans=[edge(10-camera(s[0],'base'),75)-edge(10-camera(s[-1],'base'),75) for s in exposures[:32:4]]
 assert all(0<a<b for a,b in zip(spans,spans[1:]))
 lateral=[edge(8,60,x=position(i)-10)for i in range(61)]
 visible=[i for i,x in enumerate(lateral)if abs(x)<=1]
 assert lateral[30]==0 and min(visible)>0 and max(visible)<60
 return dict(fps=60,kmh=72,gates=ticks,spacingMetres=10,aspect=1,visibility=d,
             constantSpeedPull=[pull[i] for i in (60,75,90)],startDelayFrames=12,
             gapAt=[dict(frame=i,m=round(gap[i],5))for i in [0,12,60,72,90,120,150,180]],
             distinctExposures=15,samplesPerExposure=7,edgeSmear=[round(x,6)for x in spans],
             startToEndOfExposureSeconds=2/60,roadsideVisibleCentreFrames=[min(visible),max(visible)],crossingFrame=30)
if __name__=='__main__':
 f=W/('gates023-'+sha(Path(__file__))[:16]+'.json');result=test()
 if not f.exists():store(f,result)
 assert read(f)==result
 print(sha(f),result)
