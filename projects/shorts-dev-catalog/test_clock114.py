import copy
import unittest

import clock114 as c
import film114 as f
import score114 as score


class TankTiming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=c.recordings()
        cls.job,cls.rows,_=c.build(*cls.inputs)

    def test_complete(self):
        self.assertEqual(self.job['frames'],6005)
        self.assertEqual(self.job['engineFrames'],5685)
        self.assertEqual(self.job['nativeImages'],1663)
        self.assertEqual(self.job['gameFrames'],320)
        self.assertEqual(self.job['finalClearFrames'],13)
        self.assertEqual(sum(r['silence']+r['samples'] for r in self.job['cues']),6005*400)

    def test_every_word(self):
        for row in self.job['cues']:
            self.assertGreaterEqual(row['edges']['start'],row['lead'])
            self.assertLessEqual(row['edges']['release'],row['count'])
            self.assertGreaterEqual(row['silence'],400*row['lead'])
            if row['id'] in c.LAND:
                mark=row['changes']
                self.assertEqual(row['clockFrames'][mark['frame']],mark['tick'])
                self.assertEqual(row['clockFrames'][mark['frame']-1],mark['tick']-1)

    def test_missing_syllable(self):
        seq=copy.deepcopy(self.inputs)
        for w in seq[3][36]['words']:
            w['text']='물'
        with self.assertRaises(ValueError):
            c.build(*seq)

    def test_footage(self):
        for key in c.CUTS:
            pts=c.field(self.inputs[0],key)
            self.assertEqual(pts[::2],pts[1::2])
            self.assertEqual(len(set(pts)),len(pts)//2)
            bad=copy.deepcopy(self.inputs[0])
            bad['gameShots'][key]['cuts'][0]['pts'][19]+=1
            with self.assertRaises(ValueError):
                c.field(bad,key)

    def test_lamp(self):
        for i,depth in [(5,1),(43,1),(45,2),(47,2)]:
            packet=self.job['cues'][i-1]
            marks=packet['changes']
            states=[score.state(self.rows[r]) for _,_,r in packet['views']]
            n=marks['frame']
            self.assertEqual(states[n-1]['score'],0)
            self.assertEqual((states[n]['score'],states[n]['picture']),(1,depth))

    def test_no_double_capture(self):
        trial=list(score.pilot())
        pending,index=f.separate(self.rows,trial)
        self.assertEqual(len(pending),1521)
        self.assertEqual(len(trial),142)
        self.assertEqual([{'film':pending,'pilot':trial}[src][j]for src,j in index],self.rows)
        with self.assertRaises(ValueError):
            f.separate(self.rows,trial+trial[:1])
        with self.assertRaises(ValueError):
            f.separate(self.rows[1:],trial)


if __name__=='__main__':
    unittest.main()
