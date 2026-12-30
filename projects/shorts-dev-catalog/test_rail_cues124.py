"""Text receipts, font metrics and analytical rail states only."""
import re
import unittest

import prep124
import rail_cues124 as cue
import score124 as score


def show(i,t=60,n=1,lang='ko'):
    words = [w for w,_ in cue.marks(i)[:n]]
    j,k,labels = cue.resolve(i,t,words,lang)
    return score.pose(j,k),' '.join(labels),cue.masks(i,t,words)


def hidden(boxes,x,y):
    return any(a<=x<c and b<=y<d for a,b,c,d in boxes)


def sensor(i,t,n):
    return score.expected(show(i,t,n)[0])


class RailCues(unittest.TestCase):
    def test_bound_addresses_and_languages(self):
        plan = prep124.plan()
        self.assertEqual(list(cue.TIP),list(plan['nativeRanges']))
        for i in cue.TIP:
            seq = cue.marks(i)
            self.assertEqual([w for w,_ in seq],[r['words'] for r in plan['wordRanges'][i]])
            for n in range(len(seq)+1):
                for t in range(61):
                    s,ko,boxes = show(i,t,n)
                    other,en,other_boxes = show(i,t,n,'en')
                    self.assertEqual((s,boxes),(other,other_boxes))
                    self.assertNotEqual(ko,en)
                    self.assertEqual(s['view'],score.VIEWS[i if n or seq[0][1] or i in (4,30) else i-1])
                    self.assertIn(plan['bindings'][s['id']][s['tick']][0],('pilot','missing'))
                    self.assertTrue(all(0<=a<c<=1080 and 0<=b<d<=1080 for a,b,c,d in boxes))

    def test_reject_wrong_progress_and_words(self):
        for args in [(True,1),(28,5),(29,1),(30,-1),(10,False),(8,61),(39,0,(),'fr'),
                     (38,0,['떨어져요']),(38,0,['반 장','떨어져']),(38,0,'반 장'),
                     (39,60,['예순 장이면','팔 밀리초예요','더'])]:
            self.assertRaises(ValueError,cue.resolve,*args)
            if len(args)<=3:
                self.assertRaises(ValueError,cue.masks,*args)

    def test_sensor_and_switch_boundaries(self):
        for i,which,before,after in [(8,0,False,True),(12,0,False,True),(14,2,False,True),
                                    (18,1,False,True),(19,1,True,False),(26,1,True,False),
                                    (41,0,False,True),(55,1,True,False)]:
            self.assertEqual(sensor(i,60,0)['lamps'][which],before,i)
            self.assertEqual(sensor(i,0,1)['lamps'][which],after,i)
        self.assertEqual(show(8,0)[0]['timeMilli'],10500)
        self.assertEqual([show(i,0)[0]['timeMilli'] for i in (12,13,18,19)],[11000,18000,12000,18000])
        self.assertEqual(sensor(19,60,1)['lamps'],[True,False,False])
        self.assertEqual([sensor(24,t,n)['passCount'] for t,n in ((60,0),(0,1),(60,1))],[0,1,1])

    def test_hold_native_clock(self):
        for i,n,k,y in [(4,1,11,789),(11,1,11,789),(12,0,11,789),(13,0,18,789),
                        (17,1,12,829),(18,0,12,829),(18,1,17,829),(19,0,18,829),(19,1,17,869),
                        (20,1,12,869),(25,1,19,789),(26,1,19,789)]:
            self.assertTrue(hidden(show(i,60,n)[2],212+28*k,y),i)
        for i,k,y in [(12,11,789),(13,18,789),(18,12,829),(19,17,829),(21,17,869)]:
            self.assertFalse(hidden(show(i,0)[2],212+28*k,y),i)

    def test_contact_inclusive_and_release(self):
        for i in (31,32,40):
            self.assertEqual({show(i,t)[0]['timeMilli'] for t in range(61)},{14000,15000})
        for i in (30,31,32,33,34,35,36,57,58,59):
            self.assertTrue(hidden(show(i)[2],540,852))
        self.assertFalse(sensor(36,60,1)['lamps'][0])
        for t in range(61):
            self.assertTrue(sensor(37,t,1)['lamps'][0])
        self.assertEqual(cue.marks(38),(('반 장',45),('떨어져요',46)))
        self.assertEqual(show(38,60,1)[0]['timeMilli'],14750)
        self.assertTrue(sensor(38,60,1)['lamps'][0])
        self.assertEqual(show(38,0,2)[0]['timeMilli'],14767)
        self.assertFalse(sensor(38,0,2)['lamps'][0])
        self.assertTrue(hidden(show(41,60,0)[2],898,329))
        self.assertFalse(hidden(show(41,0)[2],898,329))

    def test_no_early_results(self):
        for lang in ('ko','en'):
            for i,n,answer in [(12,1,'11'),(13,1,'8'),(18,1,'12'),(19,1,'18'),(24,1,'1'),
                               (27,1,'18.5'),(39,2,'1/120'),(39,2,'8.33'),(41,1,'0'),
                               (44,1,'1 cm'),(48,1,'4 cm'),(51,1,'5'),(51,1,'0'),
                               (52,1,'10'),(56,1,'18.5'),(60,1,'14.75')]:
                pattern = rf'(?<!\d){re.escape(answer)}(?!\d)'
                self.assertNotRegex(show(i,60,n-1,lang)[1],pattern,i)
                self.assertRegex(show(i,0,n,lang)[1],pattern,i)
            self.assertNotIn('1/120',show(38,60,2,lang)[1])
        for i,n,shown in [(50,1,0),(51,0,0),(51,1,2),(52,0,2),(52,1,3)]:
            boxes = show(i,60,n)[2]
            for r in range(3):
                for k in range(10):
                    self.assertEqual(hidden(boxes,257+80*k,784+51*r),r>=shown)
        self.assertEqual([show(50,t)[0] for t in range(61)],[score.pose(50,t) for t in range(61)])
        for t in range(61):
            s,txt,_ = show(50,t,1,'en')
            self.assertIn(f"Target {s['trial']+1} of 10",txt)
        self.assertIn('판정등',show(53)[1])

    def test_first_contact_from_neighbour_and_latch(self):
        for i,first in ((27,18500),(48,14250),(56,18500),(60,14250)):
            before = show(i,60,0)[0]
            states = [show(i,t)[0] for t in range(61)]
            self.assertLess(before['timeMilli'],first)
            self.assertFalse(score.expected(before)['lamps'][0])
            self.assertEqual(states[0]['timeMilli'],first)
            self.assertTrue(all(a['timeMilli']<b['timeMilli'] for a,b in zip(states,states[1:])))
            self.assertEqual(score.expected(states[0])['lamps'],[True,i in (48,60),i in (48,60)])
        for i in (48,60):
            self.assertEqual(sensor(i,60,1)['lamps'],[False,True,True])
        self.assertFalse(hidden(show(60)[2],540,852))
        self.assertEqual(sensor(56,0,1)['visible'][0],18.5)
        self.assertEqual(sensor(56,0,1)['contact'],[-1,-1,0])


if __name__=='__main__':
    unittest.main()
