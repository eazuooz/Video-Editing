import unittest
from unittest.mock import patch

from test_flight110 import fixture
import rush110 as r


class SilentShots(unittest.TestCase):
    def test_marker_ranges_and_clock(self):
        shots=r.read(r.flight.LOG)['shots']
        cut=fixture()
        rows=r.layout(cut,shots)
        self.assertEqual(len(rows),564)
        for name,a,b in [('G1',90,165),('G2',52,202)]:
            group=[x for x in rows if x['shot']==name]
            self.assertEqual([x['sourcePts'] for x in group],shots[name]['pts'])
            self.assertEqual([x['sourceIndex'] for x in group if x['marked']],list(range(a,b+1)))
            self.assertEqual(group[-1]['frame']-group[0]['frame']+1,len(group))

    def test_source_drift_and_wrong_offset(self):
        shots=r.read(r.flight.LOG)['shots']
        cut=fixture()
        for field,val in [('sourceOffset',1),('sourceAudio',True),('scale','1/1000')]:
            bad=fixture()
            bad['cues'][30][field]=val
            with self.subTest(field=field),self.assertRaises(ValueError):
                r.layout(bad,shots)
        shots['G2']['pts'][0]+=1
        with self.assertRaises(ValueError):r.layout(cut,shots)

    def test_no_run_on_other_scope(self):
        with patch.object(r.queue,'scope_check',return_value=[]),patch.object(r,'reserve') as claim:
            with self.assertRaises(ValueError): r.render()
            claim.assert_not_called()
