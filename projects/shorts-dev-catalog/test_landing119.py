from fractions import Fraction
import unittest
from unittest.mock import patch

import landing119 as lab


class Landing(unittest.TestCase):
    def test_source_and_separation(self):
        seen = set()
        with patch.object(lab, 'reserve',side_effect=AssertionError),patch.object(lab.source,'pending'):
            for sec in lab.SCOUT:
                doc = lab.candidate(sec)
                cut = doc['cut']
                self.assertFalse(doc['selectedForEdit'])
                self.assertEqual(cut['cues'],[66,67])
                self.assertEqual(cut['viewport'][2:],[900,900])
                self.assertEqual(doc['priorObservation'],lab.ORIGINAL)
                self.assertFalse(seen.intersection(cut['pts']))
                seen.update(cut['pts'])
                base = Fraction(*doc['clock']['timeBase'])
                self.assertTrue(all(Fraction(cut['start'])<=t*base<cut['end'] for t in cut['pts']))
                self.assertTrue(all(not any(Fraction(str(s['start']))<=t*base<Fraction(str(s['end']))
                                            for t in cut['pts']) for s in doc['requests'].values()))
                self.assertTrue(lab.target(doc).name.startswith(f'landing-{sec}-'))

    def test_unknown_and_unverified_refused(self):
        with patch.object(lab, 'reserve',side_effect=AssertionError),patch.object(lab.source,'pending'):
            with self.assertRaises(ValueError):
                lab.candidate(541)
            with self.assertRaises(ValueError):
                lab.observe(131,'0000')


if __name__=='__main__':
    unittest.main()
