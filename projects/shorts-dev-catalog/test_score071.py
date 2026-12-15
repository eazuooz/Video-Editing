"""Compare simulated frames with independent bounds, gaps and visible counters."""
import unittest
from score071 import (TICKS,SCENES,VIEWS,pose,strip,slip,ROOM,MAY,ALL,HIT,
                     narrow,broad,dock,Parcel,cos,sin,radians,SLIP,PAPER)
def corners(m):
 a=m['boxes']
 for j in range(0,len(a),9):
  x,y,z,w,h,d,r,_,_=a[j:j+9]
  for u,t in Parcel(x,z,r,w,d,y,h).corners():
   for level in (y,y+h):yield (u,level,t)
 a=m['balls']
 for j in range(0,len(a),5):
  x,y,z,r,_=a[j:j+5]
  for l in (-1,1):
   yield (x+l*r,y+l*r,z+l*r)
   yield (x-l*r,y-l*r,z+l*r)
def bounds(start,stop):
 pts=[]
 for i in range(start,stop+1):
  for j in range(TICKS[i]+1):
   m=pose(i,j)
   p=radians(m['pitch'])
   pts.extend((540+m['scale']*x,462-m['scale']*((y-m['focus'])*cos(p)+z*sin(p)))for x,y,z in corners(m))
 xs,ys=zip(*pts)
 return tuple(round(n)for n in (min(xs),max(xs),min(ys),max(ys)))

def end(i):return pose(i,TICKS[i])


class WarehouseTest(unittest.TestCase):
 def test_framing(self):
  for group in SCENES:
   l,r,t,b=bounds(*group)
   self.assertTrue(15<l<r<1065 and 102<t<b<834,(group,l,r,t,b))

 def test_vertical(self):
  self.assertEqual([end(i)['pitch']for i in (3,4)],[90,17])
  self.assertAlmostEqual(end(4)['amount'],.69)
  self.assertFalse(broad(Parcel(0.,0.),Parcel(.12,0.,bottom=1.24)))

 def test_once_each(self):
  self.assertEqual([end(i)['step']for i in (8,9,10,32,47)],[11,21,66,8,2])
  self.assertEqual(ALL[:11],[(0,i)for i in range(1,12)])
  self.assertEqual(ALL[11:21],[(1,i)for i in range(2,12)])
  self.assertEqual(len(set(ALL)),66)
  self.assertEqual(len(end(47)['lines']),14)
  self.assertTrue(set(HIT)<=set(MAY)<=set(ALL))

 def test_paper_has_clear_sightline(self):
  self.assertEqual(end(37)['pitch'],90)
  self.assertEqual(end(37)['flags'],1)
  for i in range(38,44):
   for tick in range(TICKS[i]+1):
    t=pose(i,tick)
    self.assertEqual((t['pitch'],t['flags']),(90,0))
    self.assertGreater((t['amount']-slip(.5).depth)*t['scale']*902/1080,11)

 def test_packing(self):
  for i in VIEWS:
   for t in range(TICKS[i]+1):
    m=pose(i,t)
    for key,size in [('boxes',9),('balls',5),('lines',7),('spans',6)]:
     self.assertEqual(len(m[key])%size,0)
    self.assertEqual(m['view'],VIEWS[i])

 def test_rotating(self):
  for i in range(19,24):
   for tick in range(TICKS[i]+1):
    frame=pose(i,tick)
    sx,sy,sz=map(list,zip(*corners(frame)))
    for value,expected in zip(frame['spans'],[min(sx),max(sx),min(sy),max(sy),min(sz),max(sz)],strict=True):
     self.assertAlmostEqual(value,expected)
  self.assertAlmostEqual(end(22)['spans'][1]-end(22)['spans'][0],.74)

 def test_paper(self):
  a,b=strip()
  self.assertTrue(broad(a,b))
  self.assertFalse(narrow(a,b))
  for j in range(61):
   m=pose(38,j)
   paper=slip(m['progress'])
   self.assertEqual(m['boxes'][-2:],[SLIP,PAPER])
   self.assertFalse(narrow(a,paper) or narrow(b,paper))
  self.assertTrue(broad(a,slip(.5)) and broad(b,slip(.5)))
  self.assertGreater(end(42)['amount'],.057)
  self.assertLess(end(42)['amount'],.058)

 def test_actual_pair(self):
  self.assertTrue(narrow(*ROOM[5:7]))
  self.assertAlmostEqual(end(45)['amount'],.27)

 def test_spheres(self):
  self.assertEqual(end(52)['marks'],[])
  for i in (53,54,59):
   p=end(i)
   self.assertAlmostEqual(p['amount'],0)
   self.assertAlmostEqual(p['marks'][0],p['marks'][3])
  self.assertAlmostEqual(end(56)['marks'][-1],.05)
  self.assertEqual(end(60)['marks'][6:9],[1.,0.,0.])

 def test_gate(self):
  for j in range(61):
   f=pose(77,j)
   load=Parcel(0.,f['boxes'][-7],width=.5,depth=.4)
   self.assertTrue(narrow(load,dock(True)[0]))
   self.assertFalse(any(narrow(load,b)for b in dock(False)[:2]))
   self.assertEqual(bool(f['step']),j==60)
  self.assertAlmostEqual(end(78)['amount'],0)

 def test_drawing_fork(self):
  self.assertEqual(end(69)['spans'],[-1.2,1.2,0,.55,-1.,1.])
  self.assertFalse(end(70)['spans'])
  self.assertEqual(end(70)['lines'][:6],[-1.,.57,-.68,1.,.57,-.68])

if __name__=='__main__':unittest.main()
