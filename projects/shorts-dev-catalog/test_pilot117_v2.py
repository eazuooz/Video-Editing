"""The fix must expose failed readings instead of stopping on the first one."""
from unittest import TestCase
from unittest.mock import patch

import pilot117_v2 as check


class ExposureReview(TestCase):
    def test_variable_numbers_of_views_keep_order_and_flags(self):
        rows = [{'lanes':[{},{}]}, {'lanes':[{}]}]
        def assess(row, frame, samples):
            return {'frame':frame}, [[frame,x,'defect'] for x in samples if x!=2]
        with patch.object(check.checks117,'assess',side_effect=assess):
            probes,flags,chunks = check.inspect_trace(rows,[1,2,3])
        self.assertEqual(probes,[{'frame':0},{'frame':1}])
        self.assertEqual(flags,[[0,1,'defect'],[1,3,'defect']])
        self.assertEqual(chunks,[[1,2],[3]])

    def test_missing_last_lane_fails(self):
        with self.assertRaises(AssertionError):
            check.inspect_trace([{'lanes':[{},{}]}],[1])
