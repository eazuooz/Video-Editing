"""Timing and regression checks use the real pilot and deliberately broken inputs."""
import unittest
import copy
import cue036
import score036
from series import P,Q,read,sha


class Fork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path=P/'plans/036.json'
        cls.plan=read(cls.path)
        cls.frame=read(P/'trials/036-framing.json')
        w=Q/'036'/cls.frame['window']
        assert sha(w)==cls.plan['windowEvidence']
        cls.src=read(w)

    def test_previous_episode_excluded(self):
        for g in self.plan['gameShots'].values():
            for other in read(P/'plans/034.json')['gameShots'].values():
                self.assertTrue(g['end']<=other['start'] or g['start']>=other['end'])

    def test_first_or_last_half_frame(self):
        for k,item in self.plan['gameShots'].items():
            n=2*len(item['cuts'][0]['pts'])
            for count in (n,n-1):
                pts=cue036.timeline_clips(k,item,self.src,count)
                self.assertEqual(pts[::2],item['cuts'][0]['pts'])
                self.assertEqual(pts[1::2],pts[::2][:count//2])
            with self.assertRaises(AssertionError):
                cue036.timeline_clips(k,item,self.src,n+1)
            bad=copy.deepcopy(item)
            bad['cuts'][0]['pts'][7]=bad['cuts'][0]['pts'][6]
            with self.assertRaises(AssertionError):
                cue036.timeline_clips(k,bad,self.src,80)

    def test_controls_at_word_edges(self):
        for i,marker,field,old,new in [(5,'color','flag',0,-1),(6,'swap','flag',-1,1),
                (12,'hide','tree',0,1),(13,'light','light',0,1),(14,'flight','bird',-1,0),
                (21,'move','reward',1,2),(23,'giant','reward',2,3),(29,'bridge','merge',0,1)]:
            edge={marker:45}
            self.assertEqual([cue036.pose(i,t,120,edge)[field] for t in [44,45]],[old,new])
        self.assertAlmostEqual(score036.check_route(),19.3452)
        with self.assertRaises(AssertionError):score036.state(4,421)

    def test_mapping_complete(self):
        self.assertEqual(len(self.frame['mapping']),len(self.plan['refmap']['A30']))
        used=set(n for row in self.frame['mapping'] for n in row)
        self.assertEqual(used|{15,16,17},set(range(1,33)))
        self.assertEqual(self.plan['clip'],'vSjirHAvNPQ')

    def test_chest_visibility_regression(self):
        proof=read(P/'trials/036.json')
        metrics=proof['pixelChecks']
        self.assertGreater(metrics['previous'][0]['chestArea'][0],5000)
        self.assertEqual(metrics['current']['chestArea'][:2],[0,0])
        self.assertGreater(metrics['current']['chestArea'][2],14000)
        self.assertEqual(metrics['current']['towerLamp'][1],0)
        self.assertEqual(len(metrics['current']['fourExits']),4)
        self.assertEqual(proof['lockedPlan'],sha(self.path))


if __name__=='__main__':unittest.main()
