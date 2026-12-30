"""No media decode, leases, subprocesses or writes."""
import unittest
from unittest.mock import Mock, patch

import corners130 as c


class CornersTest(unittest.TestCase):
    def setUp(self):
        self.evidence,self.items = c.inputs()
        self.clock = c.field.clock(list(range(0,540*15360,256)),c.BASE,0)

    def test_focus_and_edges(self):
        cuts = c.windows(self.items,self.clock)
        self.assertEqual([len(v['pts']) for v in cuts.values()],[570,570,480,480])
        self.assertTrue(self.evidence['muted'] and self.evidence['localReviewOnly'])
        for v in cuts.values():
            self.assertFalse(v['confirmed'])
            self.assertEqual(v['viewport'],[420,0,1080,1080])
            self.assertEqual(v['detailIndices'],sorted(set(v['detailIndices'])))
            self.assertEqual(len(v['detailIndices']),12)
            self.assertEqual(v['pts'][v['detailIndices'][6]],v['subjectPts'])
            self.assertEqual(v['pts'][-1]+256,v['after'][0])
        self.assertLess(cuts['pillar']['after'][-1],cuts['wall']['before'][0])

    def test_missing_frame_and_overlap(self):
        self.clock['packetPts'].remove(7955712)
        with self.assertRaisesRegex(ValueError,'cadence'):
            c.windows(self.items,self.clock)
        self.items['hall']['start'] = 159
        with self.assertRaisesRegex(ValueError,'overlap'):
            c.windows(self.items,self.clock)

    def test_wrong_survey_subject(self):
        survey = c.read(c.SURVEY)
        survey['times'][62]['pts'] += 256
        with self.assertRaisesRegex(ValueError,'subject'):
            c.requests(c.read(c.STORY),survey)

    def test_preserve_live_or_unknown_session(self):
        g = Mock()
        w = Mock()
        w.__truediv__ = Mock(return_value=Mock(exists=lambda:False))
        w.glob.side_effect = lambda k: ['record'] if k=='*-session.json' else []
        g.LEASE.exists.return_value = False
        g.busy_reason.return_value = None
        with patch.object(c,'W',w),patch.object(c,'R',w),patch.object(c,'read',return_value={'child':1}):
            for known,live,child in [(False,False,False),(True,True,False),(True,False,True)]:
                g.ours.return_value = known
                g.alive.side_effect = [live,child]
                with self.assertRaisesRegex(ValueError,'session'):
                    c.idle(g)
            g.alive.side_effect = [False,False]
            c.idle(g)
            w.glob.side_effect = lambda k: []
            g.busy_reason.return_value = 'occupied'
            with self.assertRaisesRegex(ValueError,'busy'):
                c.idle(g)


if __name__=='__main__':
    unittest.main()
