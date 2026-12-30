"""Regression samples from the reviewed pilot, no new Unity run."""
from copy import deepcopy
import unittest

from series import Q, W, read, sha
import inspect121
import inspect_labs as common


class MarbleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stem = common.labs.PILOT[121]
        cls.folder = W/stem
        cls.pilot = read(Q/'121'/(stem+'-check.json'))
        src = cls.pilot
        cls.rows = common._rows(cls.folder.with_suffix('.jsonl'),src['inputs']['score'])
        cls.logs = common._rows(cls.folder/'trace.jsonl',src['native']['trace.jsonl'])

    def test_before_and_after_seam(self):
        for i in (0,67,170,248):
            with self.subTest(i=i):
                image,pin = common.read_frame(self.folder,i)
                self.assertEqual(pin,self.pilot['frames'][f'{i:05}.png'])
                metrics = inspect121.assess(i,image,self.rows[i],[self.logs[i]])
                self.assertEqual(metrics,{k:self.pilot['checks'][i][k] for k in metrics})

    def test_wrong_tally_and_axis(self):
        i = 170
        image,_ = common.read_frame(self.folder,i)
        altered = deepcopy(self.logs[i])
        altered['observed'] = None
        with self.assertRaises(ValueError):
            inspect121.assess(i,image,self.rows[i],[altered])
        image.putpixel((12,95),(0,0,0))
        with self.assertRaises(ValueError):
            inspect121.assess(i,image,self.rows[i],[self.logs[i]])

    def test_wrong_scope(self):
        with self.assertRaises(ValueError):
            common.opened(119,'4d4ce42ec777309d','0'*64)
        with self.assertRaises(ValueError):
            common.opened(121,common.labs.PILOT[121][-16:],'0'*64)
        with self.assertRaises(ValueError):
            common.read_frame(self.folder,-1)


if __name__=='__main__':
    unittest.main()
