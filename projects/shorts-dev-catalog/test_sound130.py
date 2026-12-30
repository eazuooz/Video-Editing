import unittest
import sound130 as sound
import test_clock130 as fixtures


class Voice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        item=fixtures.Clock()
        item.setUpClass()
        cls.source=item

    def setUp(self):
        self.source.setUp()
        self.job,_,self.pcm=self.source.run_clock()

    def test_sound_clock(self):
        sources=sound.check_voice(self.job,self.pcm)
        self.assertEqual(sources[-1]['end48']*2,len(self.pcm))
        self.assertEqual(len(sources),21)
        self.assertNotEqual(sources[-1]['end48'],self.job['frames']*800)

    def test_reject_extra_or_missing_pcm(self):
        for alt in [self.pcm[2:],self.pcm+b'\0\0',self.pcm[::-1]]:
            with self.assertRaises(ValueError):
                sound.check_voice(self.job,alt)

    def test_reject_offset(self):
        self.job['shots'][2]['start48']-=1
        with self.assertRaises(ValueError):
            sound.check_voice(self.job,self.pcm)

    def test_no_unheard_input(self):
        self.job['gate']['listened']=False
        with self.assertRaises(ValueError):
            sound.check_voice(self.job,self.pcm)


if __name__=='__main__':
    unittest.main()
