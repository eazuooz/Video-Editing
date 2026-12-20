import unittest
import carry170 as m


class Stars(unittest.TestCase):
    def test_decode(self):
        for v in range(256):
            bits=m.lamps(v)
            self.assertEqual(bits,list(map(int,format(v,'08b')[::-1])))
            self.assertEqual(m.number(bits),v)
        self.assertEqual(m.report()['patterns'],256)

    def test_states(self):
        for v in range(256):
            for mode in ('wrap','stop','extend'):
                r=m.increment(v,mode)
                expected={'wrap':(v+1)%256,'stop':min(v+1,255),'extend':v+1}
                self.assertEqual((r['saved'],r['reward']),(expected[mode],0))
                self.assertEqual(r['carry'],int(v==255 and mode!='stop'))
                for i,(a,b) in enumerate(zip(r['path'],r['path'][1:])):
                    self.assertEqual([j for j in range(8) if a[j]!=b[j]],[i])

    def test_award_before_overflow(self):
        for v in range(100):
            r=m.increment(v,'award')
            self.assertEqual((r['reward'],r['saved']),divmod(v+1,100))
            self.assertEqual(r['carry'],0)

    def test_latch(self):
        for v in (0,7,99,254,255):
            for mode in m.MODES:
                if mode=='award' and v>=100:
                    continue
                event=m.increment(v,mode)
                for t in range(181):
                    f=m.frame(v,mode,t)
                    self.assertEqual(f['visible'],v if t<126 else event['saved'])
                    if f['latched']:
                        self.assertEqual(f['visible'],f['lampSum']+256*f['ninth'])
                    self.assertEqual(f['outgoing'],int(116<=t<126)*event['carry'])
        self.assertEqual([m.frame(7,'wrap',t)['lampSum'] for t in (45,46,56,66,76)],[7,6,4,0,8])

    def test_decrement(self):
        for n in range(256):
            self.assertEqual(m.loop_count(n),n or 256)
            self.assertEqual(m.loop_count(n,True),n)

    def test_invalid(self):
        for x in (True,-1,256,1.0):
            with self.assertRaises(ValueError):m.lamps(x)
        for bits in [[0]*7,[0]*9,[0]*7+[2]]:
            with self.assertRaises(ValueError):m.number(bits)
        for v,mode in [(100,'award'),(1,'reset')]:
            with self.assertRaises(ValueError):m.increment(v,mode)
        for t in (-1,181,4.2):
            with self.assertRaises(ValueError):m.frame(2,'wrap',t)
