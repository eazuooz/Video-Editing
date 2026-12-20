"""Regression tests for 119 V3, reading the retained records only."""
import json
import unittest
from copy import deepcopy

import numpy as np
from PIL import Image

import checks119 as checks
import checks119_v3 as audit
import pilot119_v3 as pilot


def vec(seq):
    return dict(zip('xyz',map(float,seq)))


class Refit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=pilot.baseline()
        cls.cameras=[json.loads(line) for line in
                     (pilot.BASE/'trace.jsonl').read_text('utf-8-sig').splitlines()]
        cls.meta,cls.runs=checks.read_trials(pilot.BASE)

    def test_preserve_motion_and_objections(self):
        actual=json.loads(json.dumps(checks.summary(self.meta,self.runs),allow_nan=False))
        self.assertEqual(actual,self.old['observed'])
        self.assertEqual(len(actual['flags']),2)
        self.assertEqual(actual['shoulderFirstMotion']['shoulder'],actual['shoulderFirstMotion']['3'])
        self.assertEqual(actual['shoulderFirstMotion']['3'],1)
        self.assertEqual(len(self.meta),18)
        self.assertEqual(sum(t['skin'] for t in self.cameras),235)

    def test_read_only_driver(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertNotEqual(key,'df76aad4a9adc55d')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['solverRerun'])
        self.assertEqual(cfg['count'],208)
        self.assertEqual(set(cfg['unity']),{'Outfit119V3.cs','ImpactLab119V3.cs'})
        self.assertEqual(self.old['inputs']['assets'],cfg['assets'])
        self.assertEqual(self.old['inputs']['shader'],cfg['shader'])
        self.assertEqual(settings,pilot.BASE.with_suffix('.txt').read_bytes())
        self.assertEqual(data,pilot.BASE.with_suffix('.jsonl').read_bytes())
        cs=pilot.script('ImpactLab119V3.cs').read_text('utf8')
        self.assertNotIn('Physics.Simulate',cs)
        self.assertIn(pilot.BASE.as_posix()+'/',cs)
        self.assertIn('namespace Yamyam119V3',cs)
        self.assertIn(pilot.PREFIX,cs)
        with self.assertRaises(ValueError):
            pilot.script('Outfit119.cs')

    def test_bad_old_photos_originally_passed_quadrant_check(self):
        for i,j in ((13,0),(13,1),(52,1),(133,0),(133,1)):
            file=pilot.BASE/f'{i:05}.png'
            self.assertEqual(pilot.sha(file),self.old['frames'][file.name])
            with Image.open(file) as image:
                pixels=np.asarray(image.convert('RGB'))
            self.assertGreater(min(checks.coverage(pixels)),450)
            q=pixels[:540,j*540:(j+1)*540]
            vis=audit.appearance(q,[0,0,540,540],200)
            self.assertGreater(vis['edge'],2000,(i,j,vis))
            records=self.cameras[4*i:4*i+4]
            with self.assertRaises(ValueError):
                audit.matched(records[j],records[j+2])

    def test_head_scale(self):
        old=self.old['sourceGeometry']
        size=np.array([78.515,67.096,79.17])*old['factor']
        self.assertGreater(size[1],1.17)
        entry=dict(old,headSize=vec(size),headScale=vec(audit.HEAD/size),
                   fitLeg=.8,bindLeg=.8/old['factor'],headWeightError=0.)
        audit.asset(entry,old)
        for edit in (dict(headScale=vec([1,1,1])),dict(headWeightError=.01),dict(points=1)):
            with self.assertRaises(ValueError):
                audit.asset(dict(entry,**edit),old)

    def test_independent_fit_bounds_and_alignment(self):
        # Use one real V2 pose as the input to a synthetic validation record.
        # This exercises the checks without fabricating a native render receipt.
        top=deepcopy(self.cameras[52])
        parts=self.runs[top['trial']][top['time']]['pieces']
        p=checks.vec(parts[2]['p'])
        start=2*checks.vec(parts[1]['p'])-checks.anchor(parts[1])
        proxy=audit.proxy(top,parts)
        centre=np.asarray(checks.project(top,p))
        radius=540/top['width']*.16
        head=np.r_[centre-radius,centre+radius]
        top['fit']=dict(proxy=proxy.tolist(),bounds=[40,40,500,500],head=head.tolist(),
                        localHeadMin=vec(-audit.HEAD/2),localHeadMax=vec(audit.HEAD/2),
                        maxDistance=(audit.LIMITS*.76).tolist(),neckGap=np.linalg.norm(p-start),
                        neckBase=vec(start),neckEnd=vec(p),headDistance=.018)
        audit.fit(top,parts)
        bottom=dict(top,panel=1,skin=False)
        audit.matched(top,bottom)
        with self.assertRaises(ValueError):
            audit.matched(top,dict(bottom,width=3.))
        for wrong in (dict(bounds=[40,0,500,500]),dict(neckGap=.24),dict(headDistance=.09),
                      dict(head=(head+20).tolist()),dict(proxy=(proxy+2).tolist()),
                      dict(maxDistance=[.09]*12+[.24]),dict(localHeadMin=vec([0.,-.16,-.169]))):
            with self.assertRaises(ValueError,msg=wrong):
                audit.fit(dict(top,fit=dict(top['fit'],**wrong)),parts)

    def test_registered_envelopes_cover_each_archived_body(self):
        # A shared XY lens fit with the physical envelopes is a lower bound
        # on the native fit, which includes the entire warped skin as well.
        seen=0
        for n in range(208):
            pair=self.cameras[4*n:4*n+2]
            if len(pair[0]['centres'])!=26:
                continue
            envelopes=[audit.proxy(q,self.runs[q['trial']][q['time']]['pieces']) for q in pair]
            lo=np.min([p[:2] for p in envelopes],axis=0)
            hi=np.max([p[2:] for p in envelopes],axis=0)
            ratio=464/np.max(hi-lo)
            for box in envelopes:
                extent=(np.reshape(box,(2,2))-.5*(lo+hi))*ratio+270
                audit.rect(extent.ravel())
                seen+=1
        self.assertGreater(seen,235)


if __name__=='__main__':
    unittest.main()
