import unittest
from dashboard import source_shot

class SourceWindowTests(unittest.TestCase):
 def setUp(self):
  self.shots={
   'G1':dict(start=1,end=3,cuts=[dict(window='G1',pts=[1000,1500]),dict(window='G2',pts=[2000,2500])]),
   'G2':dict(start=3,end=4,cuts=[dict(window='G2',pts=[3000,3500])])}
  self.cut=dict(window='G2',startMs=2000,lastMs=2500,firstPts=2000,lastPts=2500)

 def test_window_split_across_two_shots(self):
  self.assertIs(source_shot(self.shots,self.cut),self.shots['G1'])
  later=dict(self.cut,startMs=3000,lastMs=3500,firstPts=3000,lastPts=3500)
  self.assertIs(source_shot(self.shots,later),self.shots['G2'])

 def test_bad_endpoints_or_window(self):
  for d in [dict(lastMs=3000),dict(startMs=-1),dict(startMs=2600),
            dict(window='G1'),dict(firstPts=2200),dict(firstPts=2500,lastPts=2000),dict(lastPts=3500)]:
   with self.subTest(d=d),self.assertRaises(ValueError):
    source_shot(self.shots,dict(self.cut,**d))

 def test_ambiguous_owner(self):
  with self.assertRaises(ValueError):
   source_shot(dict(self.shots,G3=self.shots['G1']),self.cut)

 def test_legacy_window_without_pts(self):
  shot=dict(start=1,end=2)
  self.assertIs(source_shot({'G1':shot},dict(window='G1',startMs=1000,lastMs=1920)),shot)
  with self.assertRaises(ValueError):
   source_shot({'G1':shot},dict(window='G2',startMs=1000,lastMs=1920))

 def test_rounded_ms_at_exact_start(self):
  shot=dict(start=26412386/60000,end=26748722/60000,
            cuts=[dict(window='G4',pts=[26412386,26747721])])
  clip=dict(window='G4',scale='1/60000',firstPts=26412386,lastPts=26747721,
            startMs=440206.43333,lastMs=445795.35)
  self.assertIs(source_shot({'G4':shot},clip),shot)
  for bad in [dict(startMs=440206.43332),dict(lastMs=445795.34),dict(scale='1/30000')]:
   with self.subTest(bad=bad),self.assertRaises(ValueError):
    source_shot({'G4':shot},dict(clip,**bad))
  with self.assertRaises(ValueError):
   source_shot({'G4':dict(shot,end=clip['lastPts']/60000)},clip)
