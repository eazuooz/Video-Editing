"""Text and pure-CPU tests only. No PNG, font, guard or worker."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

import guide_overlap118 as g


class OverlapStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = g.documents()
        cls.traces = {}
        for bank,path in [('extra',g.EXTRA),('pilot',g.PILOT)]:
            data = g.native._file(path/'trace.jsonl').read_bytes()
            if sha256(data).hexdigest()!=cls.docs[bank]['trace']:
                raise ValueError('Changed trace')
            cls.traces[bank] = [g.native._json(line) for line in data.decode('utf-8-sig').splitlines()]

    def trace(self,cue,tick):
        bank,i,_ = g.address(cue,tick)
        return self.traces[bank][i]

    def test_proposal_and_rejected_digest_do_not_launch(self):
        with patch.object(g,'guard',side_effect=AssertionError), \
             patch.object(g,'reserve',side_effect=AssertionError), \
             patch.object(g.native,'read_frame',side_effect=AssertionError), \
             patch.object(g,'font',side_effect=AssertionError):
            info = g.proposal()
            self.assertEqual((info['poses'],info['audit']),(66,g.AUDIT))
            self.assertEqual(info['originalFlags'],[*range(466,473),*range(497,511)])
            with self.assertRaises(ValueError):
                g.verify('0'*64)

    def test_entire_tick_domain_against_existing_text_records(self):
        found = set()
        for cue in range(48,52):
            for t in range(61):
                bank,i,actual = g.address(cue,t)
                row = self.docs[bank]['checks'][i]
                self.assertEqual((row['id'],row['tick'],row['view']),(cue,actual,12))
                check = g.bind(self.trace(cue,t),cue,t)
                self.assertTrue(all(row[k]==v for k,v in check.items()))
                found.add((bank,i))
        self.assertEqual(found,{('pilot',i) for i in range(140,148)}
                               |{('extra',i) for i in range(456,514)})

    def test_flags_land_on_exact_slide_ticks(self):
        for i,reason in self.docs['extra']['flags']:
            row = self.docs['extra']['checks'][i]
            tick = row['tick']
            self.assertEqual(g.address(50,tick),('extra',i,tick))
            self.assertTrue(11<=tick<=17 or 43<=tick<=56)
            self.assertIn(f"cell', {int(tick<=17)}, 11,",reason)
            self.assertEqual(row['readback'],[g.FINAL]*2)
            self.assertEqual([(b['ink'],b['bytes']) for b in row['boards']],[(3,12)]*2)

    def test_held_static_only_not_neighbouring_moving_poses(self):
        g.bind(self.trace(49,0),49,29)
        for at,requested in ((0,30),(30,60)):
            with self.assertRaises(ValueError):
                g.bind(self.trace(49,at),49,requested)
        with self.assertRaises(ValueError):
            g.bind(self.trace(50,11),50,12)
        with self.assertRaises(ValueError):
            g.bind(self.trace(50,60),51,60)

    def test_changed_trace_or_early_empty_paper_rejected(self):
        for field in ('serial','id','diff','readback','boards','detail'):
            altered = deepcopy(self.trace(50,45))
            if field=='detail':
                altered[field][0] += .03
            else:
                altered[field] = self.trace(48,60)[field] if field!='diff' else 1
            with self.assertRaises(ValueError):
                g.bind(altered,50,45)

    def test_no_early_result_even_for_empty_identical_sheets(self):
        for lang in ('ko','en'):
            for cue,t in [(48,60),(49,0),(49,30),(49,60),(50,60),(51,59),(51,60)]:
                for arrived in [(),(g.GATES[cue][0],)]:
                    words = g.layout(cue,t,arrived,lang)
                    final = cue==51 and t==60 and bool(arrived)
                    self.assertEqual(words['showZero'],final)
                    self.assertEqual(words['caption'] in ('다른 칸 0개','0 cells differ'),final)
                    self.assertEqual(bool(words['copies']),cue>=50)
            self.assertEqual(g.layout(48,60,(),lang)['count'],0)
            self.assertEqual(g.layout(49,30,(),lang)['count'],1)
            self.assertEqual(g.layout(49,60,(),lang)['count'],2)

    def test_no_route_or_word_guess(self):
        for args in [(47,60),(52,0),(50,-1),(50,True),(50,61),(50.0,30),
                     (51,60,['없어요']),(50,30,['둘 다']),(50,30,True),(51,60,(),'xx')]:
            with self.assertRaises(ValueError):
                g.layout(*args)

    def test_all_source_cells_outside_copy_lane(self):
        previous = None
        for t in range(61):
            spec = g.layout(50,t)
            left,right = spec['copies']
            self.assertEqual(left==right,t==60)
            self.assertGreater(left[1]-9,552)
            self.assertLess(right[3]+9,709-5)
            if previous:
                self.assertLess(right[0],previous)
            previous = right[0]
            for side,(a,b,c,d) in enumerate(spec['windows']):
                for y in range(9,13):
                    for x in range(9,14):
                        u,v = g.desk.detail(g.desk.pose(50,t),side,x,y)
                        self.assertAlmostEqual(a+(x-8.5)*(c-a)/5,u,delta=.21)
                        self.assertAlmostEqual(b+(y-8.5)*(d-b)/4,v,delta=.01)
                        self.assertGreater(min(u-a,c-u,v-b,d-v)*984/1080*375/1080,10)

    def test_only_the_failed_contrast_is_repaired_not_the_thresholds(self):
        self.assertFalse(g._contrast(True,(172,195,223)))
        self.assertFalse(g._contrast(False,(100,142,196)))
        self.assertFalse(g._contrast(False,(186.6,248,225.6)))
        self.assertFalse(g._contrast(False,(190,255,255)))
        self.assertFalse(g._contrast(True,(86,130,208)))
        self.assertFalse(g._contrast(True,(30,90,105)))
        self.assertTrue(g._contrast(True,(17,82,164)))
        self.assertTrue(g._contrast(False,(255,255,255)))

    def test_samples_include_pre_word_variants(self):
        variants = list(g.samples())
        self.assertEqual(len(variants),70)
        self.assertEqual(len({(i,t) for i,t,words in variants}),66)
        for cue,(phrase,t) in g.GATES.items():
            self.assertIn((cue,t,()),variants)
            self.assertIn((cue,t,(phrase,)),variants)


if __name__=='__main__':
    unittest.main()
