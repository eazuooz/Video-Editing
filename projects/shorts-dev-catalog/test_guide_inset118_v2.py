"""Metadata, word gates and font extents only. No image rendering or Unity."""
import unittest
from unittest.mock import patch

import guide_inset118 as old
import guide_inset118_v2 as guide


class CorrectedInset(unittest.TestCase):
    def test_two_predicates_on_same_pose(self):
        for cue,noun,verb in ((32,'꼭짓점을','놓치니까'),(35,'모서리가','살아나요')):
            self.assertEqual(guide.marks(cue),((noun,60),(verb,60)))
            for lang in ('ko','en'):
                question = old.labels(cue,60,(),lang)
                answer = old.labels(cue,60,[noun],lang)
                self.assertEqual(guide.labels(cue,60,(),lang),question)
                self.assertEqual(guide.labels(cue,60,[noun],lang),
                                 dict(answer,reached=False,caption=question['caption']))
                self.assertEqual(guide.labels(cue,60,[noun,verb],lang),answer)
                for tick in range(60):
                    self.assertEqual(guide.labels(cue,tick,[noun,verb],lang),old.labels(cue,tick,(),lang))
            for wrong in [[verb],[noun,noun],[noun,verb[:-1]],[noun,verb,noun],noun]:
                with self.assertRaises(ValueError):
                    guide.labels(cue,60,wrong)

    def test_totals_wait_for_complete_pose_and_speech(self):
        for cue,amount,rates in ((36,30,(5,20)),(37,120,(5,20)),(38,360,(20,60))):
            ((word,tick),) = guide.marks(cue)
            boards = old.desk.pose(cue,tick)['boards']
            self.assertEqual(tuple(b['count'] for b in boards),rates)
            self.assertEqual(old.desk.raster(**boards[int(cue!=36)])[1]['bytes'],amount)
            for lang in ('ko','en'):
                for t,words in ((tick-1,[word]),(tick,())):
                    row = guide.labels(cue,t,words,lang)
                    self.assertFalse(row['reached'])
                    self.assertNotIn(str(amount),row['caption'])
                row = guide.labels(cue,tick,[word],lang)
                self.assertTrue(row['reached'])
                self.assertIn(str(amount),row['caption'])
                old._box(row['caption'],1016)
                if cue==38:
                    self.assertIn('60점' if lang=='ko' else '60 points',row['caption'])
        self.assertEqual(guide.labels(36,60,['여섯 바이트니까'])['caption'],'5점 × 6바이트 = 30바이트')
        self.assertNotIn('흰색',guide.labels(39,60)['caption'])

    def test_no_layout_or_unchanged_word_drift(self):
        for cue in range(31,40):
            ((noun,_),) = old.marks(cue)
            for t in (0,6,9,10,12,59,60):
                for lang in ('ko','en'):
                    for words in ((),(noun,)):
                        a = old.labels(cue,t,words,lang)
                        b = guide.labels(cue,t,words,lang)
                        if cue in (32,35,36,38) and t==60 and words:
                            for field in ('reached','caption'):
                                del a[field],b[field]
                        self.assertEqual(a,b)
        for cue in (30,40):
            with self.assertRaises(ValueError):
                guide.labels(cue,60)

    def test_proof_samples_hold_nouns_on_sheet_four(self):
        rows = old.read(old.binding.RAW)['checks']
        seq = guide.samples(rows)
        self.assertEqual([i for i,_ in seq],[i for i,_ in old.samples(rows)])
        self.assertEqual(seq[37],(95,('꼭짓점을',)))
        self.assertEqual(seq[40],(108,('모서리가',)))
        for slot,(serial,words) in enumerate(seq):
            cue,t = rows[serial]['id'],rows[serial]['tick']
            for lang in ('ko','en'):
                item = guide._driver.labels(cue,t,words,lang)
                self.assertEqual(item['reached'],slot<36 and t==60)
                old._box(item['caption'],1016)

    def test_new_digest_and_private_driver(self):
        self.assertIsNot(old,guide._driver)
        self.assertIs(guide._driver.labels,guide.labels)
        self.assertIs(guide._driver.samples,guide.samples)
        self.assertIs(guide._driver.proposal,guide.proposal)
        self.assertEqual(old.marks(32),(('꼭짓점을',60),))
        for fn in ('_draw','panel','phone_checks','_pilot','pilot'):
            self.assertEqual(getattr(guide._driver,fn).__code__,getattr(old,fn).__code__)
        with patch.object(guide._driver,'guard') as guard,patch.object(guide._driver,'reserve') as reserve:
            proposal = guide.proposal()
            self.assertEqual(proposal['plan'],'493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785')
            self.assertFalse(proposal['voiceTimed'] or proposal['visualApproval'])
            key = guide.digest(proposal)
            self.assertNotEqual('inset118-'+key[:16],guide.PRIOR.parent.name)
            guard.assert_not_called()
            reserve.assert_not_called()
        print('Corrected guide proposal',key)


if __name__=='__main__':
    unittest.main()
