import unittest
import numpy as np
from tone098 import play, key, RATE, PER_FRAME


def power(y,lo,hi):
    spectrum=abs(np.fft.rfft(y[:,0]))
    freq=np.fft.rfftfreq(len(y),1/RATE)
    return sum(spectrum[(freq>=lo)&(freq<hi)]**2)


class PianoComparison(unittest.TestCase):
    def test_power_and_cutoff(self):
        dry=play('direct')
        quiet=play('quiet')
        dull=play('muffled')
        self.assertEqual(dry.shape,(66*PER_FRAME,2))
        np.testing.assert_allclose(quiet,dry*.46,rtol=1e-6)
        self.assertGreater(power(dull,200,400)/power(quiet,200,400),.97)
        self.assertLess(power(dull,2100,5000)/power(quiet,2100,5000),.045)
        np.testing.assert_array_equal(quiet[:,0],quiet[:,1])

    def test_pan_and_continuity(self):
        for hz in [130.81,261.6256,1046.5]:
            for u in (0,1.8/4.2,1):
                out=play('door',hz,54,u=u)
                rms=np.sqrt((out**2).mean(axis=0))
                if u==0:
                    self.assertGreater(rms[1],2*rms[0])
                elif u==1:
                    self.assertGreater(rms[0],2*rms[1])
                else:
                    np.testing.assert_allclose(rms[0],rms[1])
                self.assertLess(abs(out[[0,-1]]).max(),1e-5)

    def test_same_signal_for_comparisons(self):
        np.testing.assert_array_equal(key(261.6256),key())
        with self.assertRaises(ValueError):play('door',frames=-1)
        with self.assertRaises(ValueError):play('direct',hz=4000)
