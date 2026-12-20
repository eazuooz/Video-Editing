import unittest
from unittest.mock import patch

import assembly103
import lesson103
import paired103 as p


class ReviewConditions(unittest.TestCase):
    def test_no_fallback_to_original_chapter(self):
        self.assertEqual(p.STEPS[0][0],'edit103_terms.py')
        self.assertEqual(p.STEPS[1][0],'verify103_terms.py')
        self.assertEqual(p.STEPS[-1][0],'compare103_terms.py')
        self.assertEqual(p.STEPS[3][0],'mix103.py')
        self.assertEqual(len({k for k,v in p.STEPS}),6)
        self.assertEqual(sum(last-first+1 for first,last,_,_ in lesson103.CAPTIONS),20)

    def test_no_unsigned_previews(self):
        for folder in (assembly103.ROOT/'edition-012',assembly103.ROOT/'terms'/'edition-012'):
            with self.assertRaises(AssertionError):
                p.checked(folder,'unused')
        with self.assertRaises(AssertionError),patch.object(p,'sha',return_value='a'*64):
            p.checked(assembly103.ROOT/'terms'/'edition-012','b'*64)

    def test_prevent_incomplete_review(self):
        qa = assembly103.ROOT/'terms'/'edition-012'
        sample = dict(teachingSource='f'*64,holds=['missing chapter'],humanApproved=False)
        with patch.object(p,'sha',return_value='f'*64),patch.object(p,'read',return_value=sample):
            with self.assertRaises(AssertionError):
                p.checked(qa,'f'*64)
            sample.update(holds=[],humanApproved=True)
            with self.assertRaises(AssertionError):
                p.checked(qa,'f'*64)

    def test_no_claim_of_full_listening(self):
        sample = dict(joins=[{}]*54,readings=[{}]*55,humanListening=False)
        with patch.object(p,'read',return_value=sample):
            p.check_result(assembly103.ROOT,None,4)
            sample['humanListening']=True
            with self.assertRaises(AssertionError):
                p.check_result(assembly103.ROOT,None,4)
