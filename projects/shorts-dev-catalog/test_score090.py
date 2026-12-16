"""Check the teaching cases using the actual shot clock."""
import unittest
import score090 as s


def moment(v,time):
    lo,hi=s.SCENES[v-1]
    d=time*(hi+1-lo)
    i=min(hi,lo+int(d))
    return s.pose(i,round((d+lo-i)*s.TICKS[i]))


class TestWindShots(unittest.TestCase):
    def test_separate_mask_and_range(self):
        self.assertEqual(moment(29,1)['bpush'],moment(29,1)['ypush'])
        self.assertGreater(moment(29,1)['bpush'],0)
        self.assertEqual(moment(37,1)['bpush'],0)
        self.assertEqual(moment(37,1)['ypush'],moment(29,1)['ypush'])
        self.assertTrue(all(p[0]>0 for p in s.markers(moment(7,.5),1)[1:]))

    def test_wheat(self):
        self.assertEqual(len(set(moment(16,.26)['bends'])),1)
        self.assertAlmostEqual(moment(21,.2)['bends'][0],moment(21,.7)['bends'][4])
        self.assertGreater(moment(21,.2)['bends'][0],.9)
        self.assertEqual(moment(21,.2)['bends'][4],0)
        self.assertEqual(sorted(s.SHUFFLED),[s.delay(x) for x in s.ROOTS])

    def test_corner_weights(self):
        for i in range(121):
            row=moment(46,i/120)
            vals=row['corners']
            self.assertEqual(len(vals),20)
            self.assertAlmostEqual(sum(vals[4::5]),1)
            for j in (0,1):
                self.assertAlmostEqual(sum(x*w for x,w in zip(vals[2+j::5],vals[4::5],strict=True)),row['vector'][j])

    def test_wall_change(self):
        new=moment(47,1)['wallZ']
        crosses=[z for x,z in s.PATHS[0] if abs(x)<.1]
        self.assertTrue(crosses and min(crosses)>1)
        self.assertTrue(all(abs(z-new)<1 for z in crosses))
        self.assertEqual(moment(48,0)['wallZ'],0)
        self.assertEqual(moment(40,1)['flow'],moment(41,0)['flow'])
        self.assertEqual(moment(41,1)['flow'],moment(42,1)['flow'])

    def test_frustum(self):
        self.assertEqual(set(s.VIEWS),set(range(1,83))-{1,14,25,40,53,72})
        for i,last in s.TICKS.items():
            for tick in range(last+1):
                state=s.pose(i,tick)
                for k,cam in enumerate([state['above'],state['below']]):
                    for p in s.markers(state,k):
                        x,y=s.project(cam,p,k)
                        self.assertTrue(52<x<1028 and 52<y-540*k<488)
