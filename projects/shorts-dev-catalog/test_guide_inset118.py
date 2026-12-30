"""Only text, model arithmetic and font metrics. The separate pilot verifies pixels."""
from copy import deepcopy
import unittest

import guide_inset118 as g


class InsetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        proof = g.read(g.binding.RAW)
        cls.traces = [g.native._json(row) for row in (g.PILOT/'trace.jsonl').read_bytes().splitlines()]
        cls.native = proof['checks']

    def test_scope(self):
        with self.assertRaises(ValueError):
            g.labels(28,60)
        for t,words,lang in [(60,['스무'],'ko'),(61,(),'ko'),(True,(),'ko'),(1,(),'ja'),
                             (60,'스무 점으로','ko'),(60,('세 배인데',),'en')]:
            with self.subTest(t=t,words=words,lang=lang),self.assertRaises(ValueError):
                g.labels(34,t,words,lang)

    def test_same_cue_and_readback_required(self):
        for serial in range(90,126):
            row = self.traces[serial]
            cue,t = row['id'],row['tick']
            packet = g.inset.bind(cue,t,row)
            self.assertEqual([p['textureSha256'] for p in packet['panes']],self.native[serial]['readback'])
            checks = g.native.desk.match(g.desk.pose(cue,t),serial,row)
            self.assertTrue(all(v==self.native[serial][k] for k,v in checks.items()))
        wrong = deepcopy(self.traces[125])
        wrong['readback'].reverse()
        with self.assertRaises(ValueError):
            g.inset.bind(39,60,wrong)
        with self.assertRaises(ValueError):
            g.inset.bind(38,60,self.traces[125])

    def test_pilot_endpoint_scope(self):
        seq = g.samples(self.traces)
        self.assertEqual([i for i,_ in seq[:36]],list(range(90,126)))
        self.assertEqual([self.traces[i]['id'] for i,a in seq[36:] if not a],list(range(31,40)))
        self.assertEqual(sum(bool(a) for i,a in seq),9)
        for i,words in seq:
            row = self.traces[i]
            labels = g.labels(row['id'],row['tick'],words)
            self.assertEqual(labels['reached'],bool(words))

    def test_full_sheet_and_magnified_crop(self):
        full,zoom = g.inset.bind(35,60,self.traces[108])['panes']
        self.assertEqual((2,[0,0,128,128],2),(full['pxPerCell'],full['sourceXYXY'],full['nearest']['ordinal']))
        self.assertLess(full['screenCellPx375'],1)
        self.assertGreater(zoom['screenCellPx375'],5.6)
        self.assertEqual([25,35,49,49],zoom['sourceXYXY'])
        self.assertEqual([35,46],zoom['nearest']['xy'])
        final = g.inset.bind(39,60,self.traces[125])
        self.assertEqual([4,9],[p['nearest']['ordinal'] for p in final['panes']])
        for p in final['panes']:
            self.assertTrue(p['target']['cornerWhite'])
            self.assertEqual([32,42],p['target']['cornerXY'])
            self.assertNotEqual(p['target']['cornerCell'],p['nearest']['cell'])

    def test_arrival_threshold_and_missing_poses(self):
        for cue,t,ordinal in [(34,10,4),(38,9,9)]:
            self.assertIsNone(g.labels(cue,t-1)['ordinals'][1])
            self.assertEqual(g.labels(cue,t)['ordinals'][1],ordinal)
            self.assertFalse(g.labels(cue,t)['reached'])
            self.assertNotIn(str(ordinal),g.labels(cue,t)['headers'][1])
        evidence = g.read(g.binding.GUIDE)
        self.assertEqual((549,474,75,55),tuple(evidence['checks'][k] for k in
            ('modelTicks','bindingsToPriorPoses','unboundTicks','unboundDistinct')))
        for mark in evidence['anchors']:
            self.assertLess(self.traces[mark['previousSerial']]['tick'],mark['firstModelTick'])
            self.assertGreater(self.traces[mark['nextSerial']]['tick'],mark['firstModelTick'])

    def test_no_numeric_or_verdict_leak(self):
        self.assertFalse(g.labels(32,60)['target'])
        self.assertTrue(g.labels(32,60,('꼭짓점을',))['target'])
        for cue,phrase in [(31,'5개'),(36,'6바이트'),(37,'120'),(38,'360'),(39,'흰색')]:
            word, = [k for k,t in g.marks(cue)]
            self.assertNotIn(phrase,g.labels(cue,59,[word])['caption'])
            self.assertNotIn(phrase,g.labels(cue,60)['caption'])
            self.assertIn(phrase,g.labels(cue,60,[word])['caption'])

    def test_all_labels_fit_and_pose_order(self):
        sizes = set()
        for cue in range(31,40):
            ((word,last),) = g.marks(cue)
            self.assertEqual(last,60)
            for t in range(61):
                panes = g.inset.layout(cue,t)['panes']
                expected = [p['nearest'] and p['nearest']['ordinal'] for p in panes]
                for lang in ('en','ko'):
                    for words in ((),(word,)):
                        item = g.labels(cue,t,words,lang)
                        self.assertEqual(expected,item['ordinals'])
                        sizes.update((label,506) for label in item['headers'])
                        sizes.update((item[k],w) for k,w in
                                     [('scope',502),('targetLabel',218),('pointLabel',218),('caption',1016)] if item[k])
        for text,width in sizes:
            g._box(text,width)


if __name__=='__main__':
    unittest.main()
