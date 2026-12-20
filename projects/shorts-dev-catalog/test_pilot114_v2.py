"""CPU-only 114 verification regressions. No editor, PNG decoding or disk writes."""
from contextlib import ExitStack
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import pilot114_v2 as v2
import score114 as score
from test_pilot114 import synthetic


class ExistingCapture(unittest.TestCase):
    def test_coverage_accumulates_across_both_panels(self):
        rows = list(score.pilot())
        trace = [panel for i,row in enumerate(rows) for panel in synthetic(i,row)]
        checks,flags = v2.inspect_trace(rows,trace)
        self.assertEqual(len(checks),142)
        self.assertEqual(flags,[])
        # Keep all three native pixel totals consistent while hiding the white dot.
        for panel in trace[-2:]:
            for offset in (0,9,18):
                panel['tagMask'][offset] += panel['tagMask'][offset+5]-1
                panel['tagMask'][offset+5] = 1
            panel['visible'][0] += panel['visible'][5]-3
            panel['visible'][5] = 3
        _,flags = v2.inspect_trace(rows,trace)
        self.assertEqual(flags,[[141,j,'White centre small',3] for j in range(2)])
        with self.assertRaises(ValueError):
            v2.inspect_trace(rows,trace[:-1])
        trace[-1]['camera'] = 'tank'
        with self.assertRaises(ValueError):
            v2.inspect_trace(rows,trace)

    def test_brightness_threshold_keeps_existing_flags(self):
        flags = [[2,0,'Low contrast',4]]
        self.assertEqual(v2.lamp_separation({0:[13,22],1:[104,87]},flags),65)
        self.assertEqual(len(flags),1)
        self.assertEqual(v2.lamp_separation({0:[13,22],1:[104,86.99]},flags),64.99)
        self.assertEqual(flags[-1],['Insufficient lit/unlit lamp separation',64.99])
        with self.assertRaises(ValueError):
            v2.lamp_separation({0:[22],1:[]},flags)

    def test_verification_writes_only_versioned_review_files_and_holds_flags(self):
        rows = [score.pose(5,t) for t in (59,60)]
        trace = [panel for i,row in enumerate(rows) for panel in synthetic(i,row)]
        blob = b'frame stub'
        digest = v2.original.digest(blob)
        png = MagicMock()
        png.__enter__.return_value = SimpleNamespace(size=(1080,1080),format='PNG',convert=MagicMock())
        with ExitStack() as stack:
            def mock(obj,name,**options):
                return stack.enter_context(patch.object(obj,name,**options))
            mock(v2,'COUNT',new=2)
            mock(v2,'prepare',return_value=({'count':2},[],trace))
            mock(v2,'sha',return_value=digest)
            mock(v2.Path,'read_bytes',return_value=blob)
            mock(v2.Image,'open',return_value=png)
            mock(v2.ImageStat,'Stat',return_value=SimpleNamespace(stddev=[8]))
            mock(score,'pilot',return_value=rows)
            mock(score,'KEYS',new=((5,59),(5,60)))
            mock(v2.guide,'panel')
            mock(v2.guide,'contact_sheet')
            mock(v2.checks114,'read_lamps',side_effect=[[[0,20]],[[1,100]],[[0,20]],[[1,80]]])
            write = mock(v2.original,'write_once')
            record = mock(v2.original,'record')
            mock(v2.original,'capture',side_effect=AssertionError('No recapture'))
            mock(v2,'print',create=True)
            dest,report = v2.verify()
            self.assertEqual(dest,v2.original.root/'tank114-725054557941cc80-v2-check.json')
            self.assertEqual({call.args[0] for call in write.call_args_list},
                             {v2.original.root/(v2.PREFIX+'-'+k+'.png')
                              for k in ('sheet-00','guide-ko','guide-en')})
            self.assertEqual(report['frames'],{'00000.png':digest,'00001.png':digest})
            self.assertEqual(report['flags'],[])
            self.assertFalse(any(report[k] for k in ('visualReview','humanApproved','finalCapture','gameplayReviewed')))
            with self.assertRaises(ValueError):
                v2.verify()
            self.assertEqual(record.call_args.args[1]['flags'],[['Insufficient lit/unlit lamp separation',60]])


if __name__=='__main__':
    unittest.main()
