"""Text and geometry only. No PNG loading, reservation or proof writing."""
import unittest
from unittest.mock import patch

import preview_support119 as study


class SupportPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(study.native,'read_frame',side_effect=AssertionError), \
             patch.object(study.support,'panel',side_effect=AssertionError):
            cls.inputs = study.proposal()[0]
        cls.samples = cls.inputs['samples']
        print('119 study key',study.digest(cls.inputs))

    def test_bilingual_panels(self):
        self.assertEqual([r['shot'] for r in self.samples],['D8']*12+['D9']*12)
        self.assertEqual([r['slot'] for r in self.samples],list(range(12))*2)
        self.assertEqual({r['cue'] for r in self.samples},set(range(32,43)))
        self.assertTrue(self.inputs['simulatedWords'])
        self.assertFalse(self.inputs['voiceTimed'] or self.inputs['humanApproved'])
        for r in self.samples:
            ko,en = (r['guides'][lang] for lang in ('ko','en'))
            self.assertEqual(ko['rings'],en['rings'])
            self.assertEqual(ko['bracket'],en['bracket'])
            self.assertNotEqual(ko['labels'],en['labels'])
            self.assertEqual(r['physicsTick'],ko['time'])
            self.assertRegex(r['sha'],r'^[0-9a-f]{64}$')

    def test_support_not_proximity(self):
        rows = self.samples
        self.assertEqual((rows[3]['bank'],rows[3]['frame']),('new',576))
        self.assertEqual(rows[5]['sha'],rows[6]['sha'])
        self.assertFalse(rows[5]['guides']['ko']['bracket'])
        self.assertTrue(rows[6]['guides']['ko']['bracket'])
        def hits(j):
            return [[p['item'] for p in col] for col in rows[j]['guides']['ko']['rings']]
        self.assertEqual(hits(2),[[],[]])
        self.assertEqual(hits(3),[[0,1],[0]])
        self.assertEqual(hits(10),[[0,1],[0,1]])
        self.assertEqual([hits(j) for j in [14,16,18,20,23]],
                         [[[9],[9]],[[12],[12]],[[11],[]],[[11],[11]],[[0],[0]]])
        self.assertEqual([rows[j]['frame'] for j in [18,20]],[631,637])

    def test_changed_key_stops_before_guard(self):
        with patch.object(study,'guard',side_effect=AssertionError), \
             patch.object(study.native.cap,'scope',side_effect=AssertionError), \
             self.assertRaisesRegex(ValueError,'study key'):
            study.verify('0'*64)


if __name__=='__main__':
    unittest.main()
