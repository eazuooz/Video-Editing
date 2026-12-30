"""Read-only trial configuration checks. Never starts an engine."""
from unittest import TestCase, main
from unittest.mock import patch
import json
import revision_pilots as p

class TrialInputs(TestCase):
    def test_hourglass(self):
        key,doc,code,files=p.prepare(115)
        self.assertEqual(doc['count'],54)
        self.assertEqual(doc['shots'],['D12'])
        self.assertEqual(set(code),{'Hourglass115.cs','Drop115.cs'})
        self.assertIn(b'DROP115_KEY',code['Drop115.cs'])
        self.assertIn(b'/drop115-',code['Drop115.cs'])
        self.assertEqual(set(files),{'.txt','.jsonl'})
        self.assertEqual(p.job_dir(115,key).name,'drop115-'+key)
        self.assertEqual(doc['code']['Hourglass115.cs'],p.sha(p.P/'Hourglass115.cs.txt'))

    def test_grass(self):
        key,doc,code,files=p.prepare(116)
        rows=[json.loads(x) for x in files['.jsonl'].splitlines()]
        self.assertEqual(len(rows),37)
        self.assertEqual({x['shot'] for x in rows},{'D1','D3','D5','D9','D11','D12'})
        self.assertEqual(len({(x['shot'],x['tick']) for x in rows}),len(rows))
        self.assertEqual(p.job_dir(116,key).name,'field116-v2-'+key)
        self.assertIn(b'REED116_V2_KEY',code['ReedLab116V2.cs'])
        self.assertIn(b'field116-v2-',code['ReedLab116V2.cs'])
        self.assertEqual(len(files['.f32']),256*8*4)
        self.assertFalse(doc['finalCapture'])
        self.assertTrue(doc['localReviewOnly'])

    def test_wrong_key(self):
        with patch.object(p,'reserve',side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,'Edited input'):
                p.capture(115,'0'*16)

    def test_prior_worker(self):
        class Busy:
            class LEASE:
                @staticmethod
                def exists():return True
        with patch.object(p,'guard',return_value=Busy()),patch.object(p,'reserve',side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,'No free resource window'):
                p.capture(115,p.prepare(115)[0])

if __name__=='__main__':main()
