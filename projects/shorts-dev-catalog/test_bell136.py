import unittest
import bell136 as bell


class Listener(unittest.TestCase):
    def test_front_and_back_are_ambiguous(self):
        front,back=bell.receivers(0),bell.receivers(180)
        self.assertEqual(front['samplesLR'],back['samplesLR'])
        self.assertEqual(back['leftMinusRight'],0)
        self.assertGreater(front['source'][1],0)
        self.assertLess(back['source'][1],0)

    def test_which_ear_first(self):
        scenes=bell.listening_plan()
        self.assertEqual(scenes['left']['relativeOnsets'],[0,24])
        self.assertEqual(scenes['right']['relativeOnsets'],[24,0])
        self.assertEqual(scenes['right']['leftMinusRight']/bell.RATE,.0005)
        for angle in range(-180,181):
            self.assertLessEqual(abs(bell.receivers(angle)['leftMinusRight']),24)

    def test_arrival(self):
        for m,t in [(34.3,6),(343,60)]:
            self.assertFalse(bell.wavefront(m,t-1)['audibleOnsetReached'])
            self.assertTrue(bell.wavefront(m,t)['audibleOnsetReached'])
            self.assertEqual(bell.wavefront(m,t)['onset'],t*800)
        self.assertEqual(bell.distance_model(400)['samples'],55977)

    def test_reference_and_model_attenuation(self):
        d=bell.distance_model
        self.assertAlmostEqual(d(400)['physicalDb'],-52.0412,places=4)
        self.assertAlmostEqual(d(343)['physicalDb']-d(34.3)['physicalDb'],-20)
        self.assertAlmostEqual(d(343)['designedDb']-d(34.3)['designedDb'],-8)
        self.assertEqual(d(1)['physicalDb'],0)
        self.assertEqual(d(10000)['designedDb'],-24)

    def test_limits(self):
        for bad in [0,-1,float('inf'),float('nan')]:
            with self.assertRaises(ValueError):bell.distance_model(bad)
        for bad in [True,-1,1.5]:
            with self.assertRaises(ValueError):bell.wavefront(34.3,bad)
        with self.assertRaises(ValueError):bell.receivers(float('nan'))


if __name__=='__main__':
    unittest.main()
