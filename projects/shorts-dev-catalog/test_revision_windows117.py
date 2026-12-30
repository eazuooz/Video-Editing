"""Metadata and synthetic clocks only. No decoder, worker, lease or image files."""
from copy import deepcopy
from fractions import Fraction
import unittest
from unittest.mock import patch

import revision_windows117 as rw


class SourceWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(rw,'pending'):
            cls.info = {n:rw.prepare(n) for n in rw.LESSONS}
        cls.times = {}
        for n in rw.LESSONS:
            base,step = (Fraction(1,15360),256) if n==117 else (Fraction(1,60000),1001)
            cls.times[n] = rw.field.clock(list(range(0,59000*step,step)),base,0)

    def test_proposals_are_local_and_unsigned(self):
        for n,info in self.info.items():
            self.assertEqual(info['sourceBytes'],rw.LESSONS[n][2])
            self.assertEqual(info['dimensions'],[1920,1080])
            self.assertTrue(info['localReviewOnly'])
            self.assertTrue(info['credit']['url'].endswith(info['clip']))
            self.assertFalse(any(info[k] for k in ('selected','confirmed','continuousReview',
                             'sourceAudio','publicUseConfirmed','humanApproved','videoComplete')))
            self.assertNotIn('sourceRehashed',info)
            self.assertNotIn('decoded',info)
            self.assertEqual([k for k,v in info['requests'].items() if not v['alternate']],list(rw.ORDER))

    def test_views_and_order(self):
        driving,drawing,tabs = (self.info[n]['requests'] for n in (117,118,119))
        self.assertEqual([driving[k]['viewport'][0] for k in ('G3','G3b','G3c')],[420,340,260])
        self.assertEqual([drawing[k]['cues'] for k in rw.ORDER],[[1,2],[29,30],[66,67]])
        self.assertEqual(drawing['G1']['viewport'],[396,96,984,984])
        self.assertEqual(drawing['G1b']['viewport'],[500,232,778,778])
        self.assertEqual(tabs['G2']['viewport'],[585,0,984,984])
        self.assertEqual(tabs['G2']['cues'],[43,44])

    def test_cover_follows_real_clock_not_edit_rate(self):
        for n,number in ((117,29142),(118,12984),(119,8662)):
            info,clock = self.info[n],self.times[n]
            rows = rw.cuts(info,clock)
            cover = rows['cover']
            self.assertEqual(cover['targetFrame'],number)
            self.assertEqual(cover['targetPts'],cover['pts'][cover['detailIndices'][6]])
            self.assertEqual(len(set(cover['detailIndices'])),12)
            base = Fraction(*clock['timeBase'])
            t = Fraction(str(info['coverSearch']['seconds']))
            self.assertLess(clock['packetPts'][number-1]*base,t)
            self.assertLessEqual(t,cover['targetPts']*base)
            for name,row in rows.items():
                if name not in rw.ORDER and name!='cover':
                    self.assertEqual(row['pts'],rows[row['shot']]['pts'])

    def test_offset_clock(self):
        # With the same nominal rate but a different presentation origin, look up PTS again.
        clock = rw.field.clock(list(range(900,59000*1001,1001)),Fraction(1,60000),900)
        cover = rw.cuts(self.info[118],clock)['cover']
        self.assertEqual(cover['targetFrame'],12983)
        self.assertEqual(cover['targetPts'],12983*1001+900)

    def test_reject_wrong_cover_and_overlaps(self):
        info = deepcopy(self.info[118])
        info['coverSearch']['seconds'] = 218.5
        with self.assertRaisesRegex(ValueError,'outside original'):
            rw.cuts(info,self.times[118])
        info = deepcopy(self.info[117])
        info['requests']['G3b']['start'] += 1
        with self.assertRaisesRegex(ValueError,'same frames'):
            rw.cuts(info,self.times[117])
        info = deepcopy(self.info[119])
        info['requests']['G1']['start'] = info['requests']['G2']['end']+0.02
        with self.assertRaisesRegex(ValueError,'overlaps'):
            rw.cuts(info,self.times[119])

    def test_independent_pixel_comparison(self):
        shots = rw.cuts(self.info[117],self.times[117])
        for row in shots.values():
            row['fullFrameHashes'] = list(row['pts'])
            row['pixels'] = [(row['viewport'][0],p) for p in row['pts']]
        rw.compare(shots)
        shots['G3b']['fullFrameHashes'][0] += 1
        with self.assertRaisesRegex(ValueError,'Changed pixels'):
            rw.compare(shots)
        shots['G3b']['fullFrameHashes'][0] -= 1
        shots['cover']['pixels'][8] = None
        with self.assertRaisesRegex(ValueError,'Cover not from'):
            rw.compare(shots)

    def test_wrong_source_size_or_evidence(self):
        info = self.info[117]
        with self.assertRaisesRegex(ValueError,'size'):
            rw.source_at(rw.catalog.ROOT,info['clip'],1,info['evidence'])
        with self.assertRaisesRegex(ValueError,'Changed evidence'):
            rw.source_at(rw.catalog.ROOT,info['clip'],info['sourceBytes'],'0'*64)

    def test_proposal_change_stops_before_guard(self):
        with patch.object(rw,'prepare',return_value=self.info[118]),patch.object(rw,'guard') as guard:
            with self.assertRaisesRegex(ValueError,'proposal'):
                rw.extract(118,rw.field.digest(self.info[117]))
            guard.assert_not_called()

    def test_scope_rejects_closed_episode(self):
        with patch.object(rw.catalog,'scope',return_value=({}, {}, {}, set(), [])):
            with self.assertRaisesRegex(ValueError,'unregistered'):
                rw.pending(119)


if __name__=='__main__':
    unittest.main()
