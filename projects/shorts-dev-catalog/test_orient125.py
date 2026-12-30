"""Walker orientation. Text pins and artificial byte/coordinate tests only."""
from collections import defaultdict
from pathlib import Path
import unittest
from unittest.mock import patch

import orient125 as check
from test_pilot125 import sample


WHITE, CORAL, BASE = (229,243,247),(255,121,83),(21,35,56)
AMBER, BACK = (255,214,84),(23,48,74)


def fixture(row,lower):
    """Small synthetic pixel map keyed by sample coordinates. No asset or font."""
    pts = defaultdict(lambda:BACK)
    def band(x,y,r,a,b,color):
        for u in range(round(x)-r,round(x)+r+1):
            for v in range(round(y)+a,round(y)+b+1):
                pts[u,v] = color
    band(*check.roof(row),4,-4,4,AMBER)
    m = lower['marks']
    if lower['kind']=='plan':
        for i in range(6):
            band(m[26+2*i],540+m[27+2*i],6,-6,6,BASE)
    else:
        x,y = m[4],540+m[5]
        scale = 1080/{'triangle':130,'toe':78,'edge':66}[lower['kind']]
        color = WHITE if lower['state']['legs'][0]['contact'] else CORAL
        band(x,y,int(2*scale),-round(2.8*scale),-round(1.7*scale),color)
        band(x,y,int(2*scale),-round(1.65*scale),0,BASE)
        if lower['kind']=='triangle':
            for k in (0,2):
                band(m[k],540+m[k+1],6,-6,6,WHITE)
    return pts


class TestOrientation(unittest.TestCase):
    def test_two_distinct_panels(self):
        rows = [bytes(range(i,i+6)) for i in range(0,36,6)]
        raw = b''.join(rows)
        fixed = check.flip_rows(raw,2,3)
        self.assertEqual(fixed,b''.join(rows[i] for i in (2,1,0,5,4,3)))
        self.assertEqual(raw,check.flip_rows(fixed,2,3))
        with self.assertRaisesRegex(ValueError,'RGB24'):
            check.flip_rows(raw[:-1],2,3)

    def test_every_nominal_pose(self):
        total = 0
        for j,row in enumerate(check.score.pilot()):
            lower = sample(row,j)[1]
            pts = fixture(row,lower)
            hits,flags = check.landmarks(pts,row,lower)
            self.assertEqual(flags,[],j)
            self.assertEqual('cap' in hits,lower['kind']!='plan')
            total += 'cap' in hits
            self.assertTrue(all(0<=x<1080 and 0<=y<1080 for x,y in pts),j)
        self.assertEqual(total,116)

    def test_prior_false_positive_and_inverted_upper(self):
        row = list(check.score.pilot())[108]
        lower = sample(row,108)[1]
        self.assertEqual(row['view'],12)
        pts = fixture(row,lower)
        mirror = defaultdict(lambda:BACK)
        for (x,y),color in pts.items():
            mirror[x,540*(y//540)+539-y%540] = color
        info,flags = check.landmarks(mirror,row,lower)
        self.assertEqual(info['cap']['longestBand'],0)
        self.assertEqual([p for p,_ in flags],[0,1,1])

    def test_paint_without_base_wrong_color_and_absent_joint(self):
        for j in (12,60,93,114,132,145):
            row = list(check.score.pilot())[j]
            lower = sample(row,j)[1]
            pts = fixture(row,lower)
            for k in list(pts):
                if pts[k]==BASE:
                    pts[k] = BACK
            self.assertEqual(check.cap_profile(pts,lower)['longestBand'],0)
            pts = fixture(row,lower)
            leg = lower['state']['legs'][0]
            leg['contact'] = not leg['contact']
            self.assertEqual(check.cap_profile(pts,lower)['longestBand'],0)
        row = check.score.pose(30,30)
        lower = sample(row)[1]
        hits,flags = check.landmarks(defaultdict(lambda:BACK),row,lower)
        self.assertEqual(hits['planJointHits'],[0]*6)
        self.assertIn((1,'Check overhead joints'),flags)

    def test_proposal_no_media_no_worker(self):
        with patch.object(check.old,'_frame',side_effect=AssertionError), \
             patch.object(check.old,'guard',side_effect=AssertionError), \
             patch.object(check.old,'reserve',side_effect=AssertionError), \
             patch.object(check,'scope',side_effect=AssertionError):
            key,spec = check.proposal()
            self.assertRegex(key,r'^[0-9a-f]{16}$')
            self.assertEqual(spec['priorReport'],check.REPORT)
            self.assertEqual(spec['findings'],check.FINDINGS)
            with self.assertRaisesRegex(ValueError,'proposal key'):
                check.verify('no')
            for pin in ('FINDINGS','REPORT'):
                with patch.object(check,pin,'0'*64), self.assertRaisesRegex(ValueError,'Stale'):
                    check.proposal()

    def test_preserve_old_and_partial_results(self):
        status = dict(remaining=[125],newReady=[])
        with patch.object(check,'read',return_value=status), patch.object(check,'sha',return_value=check.old.SIBLING), \
             patch.object(check.old,'excluded',return_value=[]),patch.object(check.old,'production_order',return_value=[125]), \
             patch.object(Path,'exists',return_value=False),patch.object(Path,'is_symlink',return_value=False), \
             patch.object(Path,'resolve',lambda p:p),patch.object(Path,'glob') as listing:
            listing.side_effect = [[check.PRIOR],[], [], [check.PRIOR],[Path('partial')]]
            check.scope()
            with self.assertRaisesRegex(ValueError,'partial'):
                check.scope()
            with self.assertRaisesRegex(ValueError,'partial'):
                check.scope()
            status['remaining'] = []
            with self.assertRaisesRegex(ValueError,'Registered'):
                check.scope()


if __name__=='__main__':
    unittest.main()
