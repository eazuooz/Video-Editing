import unittest
from base64 import b64encode
import pilot190
import guide190 as guide
import brick190 as model
import checks190 as checks
import score190 as score


class Brick(unittest.TestCase):
    def test_source(self):
        key,cfg,_,poses=pilot190.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(poses.splitlines()),270)
        self.assertFalse(cfg['gameplayIncluded'])

    def test_sweep(self):
        self.assertEqual([score.pose(i,60)['clock'] for i in range(24,33)],[0]*6+[30,60,60])
        self.assertEqual([checks.expected(score.pose(i,60))['yaw10'] for i in (44,47,50)],[[840,840]]*3)
        for i in (24,25,26):
            self.assertEqual(guide.titles(score.pose(i,60),'ko')[1].split()[-3:],['96','·','0'])
        self.assertEqual(model.report()['edgeMm'],[125,304])
        self.assertEqual(checks.reference(score.pose(17,60),1,0),[52,128,230])
        self.assertEqual(checks.reference(score.pose(17,60),1,1),[204,128,230])

    def test_labels(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_masks(self):
        row=score.pose(5,60)
        with self.assertRaises(ValueError):checks.expected(dict(row,clock=33))
        samples=bytes(v for j in (0,1) for k in (0,1) for v in checks.reference(row,j,k)+[7+j])
        trace=dict(pose=row,frame=5,orientation=1,parcels=2,cx=0,cz=0,span=3.94,
                   elevation=0,seconds=1,state=checks.expected(row),probe=b64encode(samples).decode())
        trace.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for tag in (5,6,7,8,11,12):
            trace['pixels'][tag]=trace['safe'][tag]=12000
            trace['top'][tag]=286
            trace['bottom'][tag]=645
            trace['left'][tag]=301
            trace['right'][tag]=629
        for tag,x in ((11,411),(12,888)):
            trace['left'][tag]=x-39
            trace['right'][tag]=x+39
        trace['pixels'][0]=1080**2-sum(trace['pixels'])
        trace['safe'][0]=1024*780-sum(trace['safe'])
        self.assertFalse(checks.assess(row,5,trace,model.report())[1])
        trace['probe']=b64encode(bytes(16)).decode()
        self.assertTrue(checks.assess(row,5,trace,model.report())[1])
