import unittest
import revision120 as r


class TestCards(unittest.TestCase):
    def test_draft_preserved(self):
        old=r.read(r.DRAFT)['lines']
        after=r.proposal()
        self.assertEqual([i['shot'] for i in old],[i['shot'] for i in after])
        self.assertEqual([i['id'] for i in old],[i['id'] for i in after])
        self.assertEqual(len(after),68)
        self.assertEqual([i['shot'] for i in after[25:27]],['G2','G2'])
        self.assertNotIn("Tetris",after[25]['en'])
        self.assertNotIn("can't predict",after[65]['en'])

    def test_roll_and_reset(self):
        for t in range(61):
            s=r.score.scene(54,t,0)
            for lang in ('ko','en'):
                a,b=r.labels(s,lang)
                self.assertEqual(('28%' in a),12<=t<24)
                self.assertEqual(('10%' in b),t>=24)
                self.assertEqual(('28%' in b),t<12)
                self.assertEqual(any(p['kind']=='success' for p in s['items']),t>=12)
                self.assertEqual(r.score.chance(54,t/60),10 if t>=24 else 28)

    def test_pair_rate_not_single_draw(self):
        for lang in ('ko','en'):
            a,b=r.labels(r.score.scene(65,60,0),lang)
            self.assertIn('6.99%',b)
            self.assertIn('1%',b)
            self.assertNotIn('1 / 7',a)
        self.assertAlmostEqual(r.score.CRITICAL['independentPairPct'],6.99,places=2)

    def test_no_answer_in_question(self):
        for lang in ('ko','en'):
            self.assertIn('?',r.labels(r.score.scene(39,0,0),lang)[0])

    def test_reject_substitution(self):
        with self.assertRaises(ValueError):
            r.labels(r.score.scene(54,12,1))
        with self.assertRaises(ValueError):
            r.labels(dict(r.score.scene(54,12,0),items=[]))
        with self.assertRaises(ValueError):
            r.labels(r.score.scene(54,12,0),'es')

    def test_coverage(self):
        for i in r.score.VIEWS:
            for t in range(61):
                s=r.score.scene(i,t,0)
                for lang in ('ko','en'):
                    self.assertEqual(len(r.labels(s,lang)),2)
