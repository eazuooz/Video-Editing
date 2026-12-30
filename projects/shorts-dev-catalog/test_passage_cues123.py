"""CPU checks for whole-word disclosure, measured states and the two panel guides."""
import re
import unittest

import prep123
import score123 as score
import passage_cues123 as cue


def show(i,t=60,n=0,lang='ko'):
    words = [w for w,_ in cue.marks(i)[:n]]
    j,k,pair = cue.resolve(i,t,words,lang)
    return (j,k),' '.join(pair)


class PassageCues(unittest.TestCase):
    def test_full_order_and_fit(self):
        plan = prep123.plan()
        self.assertEqual(list(cue.TIP),list(plan['nativeRanges']))
        for i,(native,a,b) in plan['nativeRanges'].items():
            tokens = re.findall(r'\w+',cue._lesson()['lines'][i-1]['ko'])
            end = 0
            for w,t in cue.marks(i):
                p = w.split()
                j, = [k for k in range(len(tokens)) if tokens[k:k+len(p)]==p]
                self.assertGreaterEqual(j,end)
                end = j+len(p)
                self.assertEqual(show(i,t,len([1 for _,u in cue.marks(i) if u<=t]))[0],(native,a+t))
            for t in range(b-a):
                self.assertEqual(cue.binding_key(native,a+t),(i,t))
                for n in range(len(cue.marks(i))+1):
                    ko,en = [show(i,t,n,lang) for lang in ('ko','en')]
                    self.assertEqual(ko[0],en[0])
                    self.assertNotEqual(ko[1],en[1])
                    j,k = cue.binding_key(*ko[0])
                    self.assertIn(plan['bindings'][j][k][0],('pilot','missing'))

    def test_reject_wrong_clock_or_words(self):
        for args in ((1,0),(61,0),(True,0),(42,True),(68,61),(62,20),(64,21),
                     (42,10,['사라지죠']),(42,11,['한 줄이','사라지죠','다시']),
                     (59,53,['사백오십']),(55,60,True),(55,60,(),'fr')):
            self.assertRaises(ValueError,cue.resolve,*args)
        for args in ((62,0),(63,20),(64,61),(64,-1)):
            self.assertRaises(ValueError,cue.binding_key,*args)

    def test_single_native_scene_split(self):
        for n in (0,1):
            poses = [show(i,t,n)[0] for i in (62,63,64) for t in range(21 if i==64 else 20)]
            self.assertEqual(poses,[(64,t) for t in range(61)])
        for lang,word in [('ko','직접 만든'),('en','Our robot')]:
            for i in (62,63):
                self.assertIn(word,show(i,0,1,lang)[1])
                self.assertNotEqual(show(i,19,1,lang)[1],show(64,0,1,lang)[1])

    def test_disclosures(self):
        for lang in ('ko','en'):
            for i,word in ((9,'92'),(11,'15'),(12,'16'),(28,'65'),(49,'30 cm'),(50,'10 cm'),
                           (51,'40 cm'),(55,'10 cm'),(56,'22 m'),(57,'17.6 m'),(59,'450°')):
                self.assertNotIn(word,show(i,60,0,lang)[1])
                self.assertIn(word,show(i,0,1,lang)[1])
            for i,word in ((8,'92'),(10,'15'),(13,'65'),(18,'30 cm'),(49,'10 cm'),
                           (53,'17.6'),(54,'10 cm'),(58,'450°')):
                self.assertNotIn(word,show(i,60,1,lang)[1])
            self.assertNotIn('240°',show(59,60,1,lang)[1])
            self.assertIn('240°',show(59,0,2,lang)[1])
        for i,key in ((9,(8,59)),(11,(10,60)),(19,(18,59)),(23,(22,54)),(29,(28,60)),(50,(49,60))):
            self.assertEqual(show(i)[0],key)
        self.assertEqual(score.scene(*show(13,60,1)[0])['seen'],64)
        self.assertGreater(score.scene(*show(19)[0])['distance'],3)
        self.assertEqual(score.scene(*show(19,0,1)[0])['distance'],3)

    def test_aperture_and_contact(self):
        def pose(i,t,n):
            return score.scene(*show(i,t,n)[0])
        for i in (39,40,41):
            self.assertGreater(pose(i,0,0)['gap'],pose(i,60,1)['gap'])
        for n,t,state in ((0,60,'open'),(1,0,'touch'),(1,60,'touch'),(2,0,'closed')):
            self.assertEqual(pose(42,t,n)['state'],state)
        self.assertEqual(pose(46,60,1)['distance'],3)
        self.assertEqual(pose(47,60,0)['distance'],3)
        self.assertLess(pose(47,0,1)['distance'],3)
        for n,total in ((0,1),(1,2)):
            self.assertEqual(sum(p['kind']=='gauge' for p in pose(50,60,n)['items']),total)
        for n,t,count in ((1,60,3),(2,0,4)):
            turns = [o for o in pose(59,t,n)['items'] if o['kind']=='turn' and o['tint']==score.MINT]
            self.assertEqual(len(turns),count)

    def test_stop_and_restart(self):
        self.assertEqual(show(67,60,1)[0],(67,59))
        self.assertEqual(show(67,0,2)[0],(67,60))
        self.assertEqual(show(68,60,0)[0],(68,0))
        self.assertLess(score.scene(*show(68,0,1)[0])['rate'],0)
        self.assertGreater(score.scene(*show(68,5,1)[0])['speed'],0)
        self.assertIn('dock',show(68,60,1,'en')[1])


if __name__=='__main__':
    unittest.main()
