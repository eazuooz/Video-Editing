import unittest
import platform122 as model


class TrainTests(unittest.TestCase):
    def test_equal_work(self):
        for limit in range(1,7):
            rows = model.prepare(limit)
            self.assertEqual([x for r in rows for x in r['placed']],list(range(6)))
            self.assertEqual(sum(r['ms']-12 for r in rows),12)
            self.assertEqual(rows[-1]['built'],6)
        self.assertEqual([r['ms'] for r in model.prepare(6)], [24])
        self.assertEqual([r['ms'] for r in model.prepare(2)], [16,16,16])
        self.assertTrue(model.prepare(6)[0]['late'])
        self.assertFalse(any(r['late'] for r in model.prepare(2)))

    def test_preparing_before_view_does_not_erase_work(self):
        d = model.report()
        for k in ['cold','warm']:
            self.assertEqual(sum(r['mesh'] for r in d[k]),7)
        self.assertEqual([r['ms'] for r in d['cold']],[23,16,16])
        self.assertEqual([r['ms'] for r in d['warm']],[15,16,16,16])
        self.assertEqual(d['warm'][0]['frame'],-1)
        self.assertEqual(d['warm'][0]['placed'],[])

    def test_buffer_at_both_edges(self):
        test = model.approach(12,[10,12,13,11,10])
        self.assertEqual([x['active'] for x in test],[True,True,False,False,True])
        self.assertEqual([sum(r['changed'] for r in model.approach(n)) for n in (10,12)],[6,2])
        self.assertEqual(model.approach(12)[-1]['active'],False)

    def test_same_surface_not_same_instances(self):
        for reuse in (True,False):
            rows=model.grove(reuse)
            self.assertTrue(all(len(set(v['ids']))==6 for v in rows))
            unique={i for r in rows for i in r['ids']}
            self.assertEqual(len(unique),6 if reuse else 24)
            self.assertEqual(rows[-1]['created'],len(unique))
            self.assertEqual(rows[-1]['reused'],24-len(unique))

    def test_exit_boundary(self):
        for hidden in [4,5,6,7,8]:
            rows=model.passage(hidden)
            self.assertEqual(sum(r['underCover'] for r in rows),hidden)
            self.assertFalse(any(r['showNext'] for r in rows[:-1]))
            self.assertEqual(rows[-1]['showNext'],hidden>=6)
            self.assertEqual(rows[-1]['missingAtExit'],max(0,6-hidden))
            self.assertEqual(rows[-1]['completed'],min(hidden,6))

    def test_earlier_start(self):
        rows=model.passage(4,early=2)
        self.assertEqual(rows[0]['tick'],-2)
        self.assertEqual(next(r['completed'] for r in rows if r['tick']==0),2)
        self.assertEqual(sum(r['underCover'] for r in rows),4)
        self.assertFalse(rows[-2]['showNext'])
        self.assertTrue(rows[-1]['showNext'])
        self.assertEqual(rows[-1]['missingAtExit'],0)

    def test_bad_input(self):
        for func, arg in ((model.prepare,0),(model.prepare,7),(model.approach,9),(model.passage,0)):
            with self.assertRaises(ValueError):
                func(arg)
        with self.assertRaises(ValueError):
            model.prepare(1, early=True)
