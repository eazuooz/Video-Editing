import unittest
from unittest.mock import patch

import clock112 as c
import flight112 as f


class MineClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=c.packets()
        cls.doc=f.checked(f.REPORT,f.REPORT_SHA)
        cls.rows=cls.job['cues']

    def test_all_counts(self):
        self.assertEqual((self.job['frames'],self.job['nativeImages'],len(self.rows)),(6340,1547,55))
        self.assertEqual(sum(r['samples'] for r in self.rows),2442240)
        end=0
        for i,row in enumerate(self.rows,1):
            self.assertEqual((row['id'],row['start']),(i,end))
            self.assertEqual(row['samples']+row['silence'],row['count']*400)
            self.assertGreaterEqual(row['silence'],400*row['lead'])
            self.assertLessEqual(row['edges']['release'],row['count'])
            end+=row['count']
        self.assertEqual(end,self.job['frames'])

    def test_pts(self):
        for name,ids in f.GAMES.items():
            k,a,b=f.WINDOWS[name]
            pts=self.doc['shots'][k]['pts'][a:b]
            seen=c.sequence(name,self.doc)
            pairs=[p for i in ids for p in self.rows[i-1]['sourcePts']]
            self.assertEqual(seen,pairs)
            self.assertEqual(pairs[::2],pairs[1::2])
            self.assertTrue(set(pairs)<=set(pts))
            self.assertTrue(all(t-u==1001 for u,t in zip(pairs[::2],pairs[2::2])))
        j=c.join(self.rows)
        self.assertEqual([j['holeFrame'],j['holePts'],j['lastIntactPts']],[3077,19511492,19510491])
        self.assertEqual(j['speechGap'],[3075,3078])

    def test_forbid_unseen(self):
        for k,v in [('G3',(1,91,5)),('G2',(24,125,5)),('G1',(0,178,4))]:
            with patch.dict(c.INSERTS,{k:v}):
                with self.assertRaises(ValueError): c.sequence(k,self.doc)

    def test_camera_order(self):
        poses=[c.close.key(r) for r in c.close.rows()]
        for row in self.rows:
            if 'views' not in row: continue
            ticks=row['clockFrames']
            self.assertEqual(ticks,sorted(ticks))
            self.assertEqual([(row['id'],t) for t in ticks],[poses[i] for _,_,i in row['views']])
        self.assertEqual(self.rows[51]['clockFrames'][-1],60)
        self.assertEqual(set(self.rows[54]['clockFrames']),set(range(61)))
        self.assertEqual(self.rows[54]['changes']['text'],'셋만')
        self.assertEqual(self.rows[7]['samples'],72960)

    def test_reject_false_anchor(self):
        with self.assertRaises(ValueError):
            c.motion(15,100,dict(start=0,release=90),[(0,'캐면',35,40)])
        with self.assertRaises(ValueError):
            c.motion(15,100,dict(start=0,release=90),[(0,'캐',2,7)])
        with self.assertRaises(ValueError):
            c.motion(15,100,dict(start=0,release=90),[(0,'캐',35,40),(1,'캐',45,55)])
