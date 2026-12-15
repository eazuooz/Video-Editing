import json
import unittest
from math import dist, hypot
import score065 as motion
from climb065 import lengths, GRIP, PALM


class LadderShots(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(motion.GAME,{1,2,6,7,17,18,29,30,50,51,64,65})
        self.assertEqual(set(motion.VIEWS.values()),set(range(1,12)))
        previews=list(motion.testposes())
        self.assertEqual(len(previews),len(set((r['id'],r['tick']) for r in previews)))
        self.assertEqual(previews,json.loads(json.dumps(previews,allow_nan=False)))
        for i,last in motion.TICKS.items():
            selected=[r['tick'] for r in previews if r['id']==i]
            self.assertEqual((min(selected),max(selected)),(0,last))

    def test_keeps_lengths_even_when_reaching_for_the_rails(self):
        for i,last in motion.TICKS.items():
            for tick in range(last+1):
                pose=motion.pose(i,tick)
                for who in ('actor','second') if pose['paired'] else ('actor',):
                    p=pose[who]
                    for j,(side,label) in enumerate((('R','near'),('L','far'))):
                        a,b,c,d,torso=lengths(side)
                        u,v=p.get('rails',[0]*4)[2*j:2*j+2]
                        arm,leg=p[label+'Arm'],p[label+'Leg']
                        actual=(hypot(dist(arm[:2],arm[2:4]),u),hypot(dist(arm[2:4],arm[4:]),v-u),
                                dist(leg[:2],leg[2:4]),dist(leg[2:4],leg[4:]),dist(arm[:2],leg[:2]))
                        for real,bind in zip(actual,(a,b,c,d,torso),strict=True):
                            self.assertAlmostEqual(real,bind*p['size'],places=6,msg=(i,tick,label))
                    self.assertAlmostEqual(p['nearArm'][4]+p['size']*PALM,p['grip'][0])
                    self.assertAlmostEqual(p['nearArm'][5],p['grip'][1])

    def test_changes_only_one_condition(self):
        def at(i):
            return motion.pose(i,motion.TICKS[i])['actor']
        self.assertEqual(at(13),at(14))
        self.assertAlmostEqual(at(11)['grip'][1],1.70)
        self.assertAlmostEqual(at(23)['target']-at(23)['grip'][1],.08)
        self.assertAlmostEqual(at(27)['target']-at(27)['grip'][1],.072)
        self.assertAlmostEqual(at(25)['grip'][1],GRIP)
        self.assertAlmostEqual(at(38)['grip'][1],1.70)
        self.assertAlmostEqual(at(42)['grip'][1],1.78)
        self.assertLess(at(46)['nearArm'][3],at(46)['otherElbow'][1])
        self.assertGreater(at(61)['miss'],.08)
        self.assertLess(at(63)['miss'],1e-6)
        self.assertTrue(at(69)['landing'])

    def test_last_frame_and_stance(self):
        for i,who,low,high in [(52,'actor',80,81),(57,'second',0,1)]:
            last=motion.pose(i,60)[who]
            move=dist(motion.pose(i,59)[who]['grip'],last['grip'])*1000
            self.assertTrue(low<move<high)
            self.assertEqual(motion.pose(59,30)[who],last)
            for frame in range(61):
                row=motion.pose(i,frame)[who]
                self.assertLess(dist(row['farArm'][4:],last['farArm'][4:]),1e-12)
                self.assertLess(dist(row['farLeg'][4:],last['farLeg'][4:]),1e-12)

if __name__=='__main__':unittest.main()
