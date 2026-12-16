import unittest
from notes098 import *


class Playback(unittest.TestCase):
    def cue(self,i):
        return dict(id=i,shot='D',start=0,count=63+tail(i),lead=3,samples=24000)

    def test_no_collision(self):
        for i in DEMO:
            c=self.cue(i)
            fx,bed,rows=audition([c])
            self.assertFalse(np.any(fx[:70*800]))
            self.assertEqual(len(rows),len(DEMO[i]))
            self.assertTrue(np.all(bed[:64*800]==1.))
            self.assertLess(abs(fx).max(),.6)
            self.assertTrue(np.all(bed[-3*800:]==1.))
            for row in rows:
                k=row['offset']
                self.assertAlmostEqual(float(bed[k*800]),.12,places=5)
                self.assertTrue(np.any(abs(fx[k*800:(k+10)*800])>.02))
            for bad in ({'lead':4},{'samples':24001},{'count':c['count']-1},{'shot':'G2'}):
                with self.assertRaises(ValueError):
                    events({**c,**bad})

    def test_endpoints_and_apparent_travel(self):
        powers=[]
        for i in [57,60,61,62,63,66]:
            r,=events(self.cue(i))
            l,h=np.sum(note(r)**2,axis=0)
            powers.append(10*np.log10(h/l))
        self.assertTrue(all(a>b for a,b in zip(powers,powers[1:])))
        self.assertGreater(powers[0],10.)
        self.assertLess(powers[-1],-20.)
        a,b=events(self.cue(69))
        self.assertTrue(np.array_equal(note(a),note(events(self.cue(3))[0])))
        self.assertTrue(np.array_equal(note(b),note(events(self.cue(66))[0])))

    def test_direction_distance_and_tone_separate(self):
        def sound(i):return note(events(self.cue(i))[0])
        self.assertTrue(np.array_equal(sound(8),sound(11)))
        self.assertTrue(np.allclose(sound(15),sound(8)*.46,atol=1e-7))
        self.assertAlmostEqual(float(np.mean(sound(48)**2)/np.mean(sound(8)**2)),1.,places=5)
        self.assertTrue(np.allclose(sound(53),sound(48)*path().level,atol=1e-7))
        self.assertFalse(np.allclose(sound(53),sound(57)))
        self.assertTrue(np.array_equal(sound(15),note(events(self.cue(21))[0])))
        self.assertTrue(np.array_equal(sound(18),note(events(self.cue(21))[1])))
        for a,b in ((15,18),(53,57)):
            def bands(i):
                wave=sound(i)
                spectrum=abs(np.fft.rfft(wave[:,1]))**2
                f=np.fft.rfftfreq(len(wave),1/48000)
                return spectrum[f>2000].sum()/spectrum[f<500].sum()
            self.assertLess(bands(b),.05*bands(a))
