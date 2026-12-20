"""The source times below are real. Cue lengths in the fixture are synthetic."""
from copy import deepcopy
import unittest

import cue106
import flight106
import rush106 as rush
from test_cue106 import fixture


class Rush(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args=fixture()
        cls.plan,cls.limits=args[0],args[-1]
        cls.job,_=cue106.build(*args)
        cls.rows=rush.layout(cls.plan,cls.job,cls.limits)

    def test_no_clock_reset(self):
        self.assertEqual(len(self.rows),762)
        for name,total in flight106.TOTALS.items():
            selected=[r for r in self.rows if r['shot']==name]
            self.assertEqual([r['sourceIndex']for r in selected],list(range(total)))
            self.assertEqual([r['frame']for r in selected],list(range(selected[0]['frame'],selected[-1]['frame']+1)))
            self.assertEqual([r['sourcePts']for r in selected],self.limits['shots'][name]['pts'])
        self.assertEqual(self.rows[0]['frame'],0)
        self.assertLess(self.rows[180]['sourcePts'],self.rows[0]['sourcePts'])
        self.assertLess(self.rows[330]['sourcePts'],self.rows[180]['sourcePts'])
        self.assertTrue(all(r['file']==f"{r['frame']:06}.jpg" for r in self.rows))

    def test_repeat_belongs_to_input(self):
        a,b=self.rows[79:81]
        self.assertNotEqual(a['sourcePts'],b['sourcePts'])
        self.assertNotEqual(a['file'],b['file'])
        pix=self.limits['shots']['G1']['pixels']
        self.assertEqual(pix[79],pix[80])
        job=deepcopy(self.job)
        c=next(c for c in job['cues'] if c['id']==b['id'])
        c['sourcePts'][80-c['sourceOffset']]=a['sourcePts']
        with self.assertRaises(ValueError):rush.layout(self.plan,job,self.limits)

    def test_pointer_windows(self):
        traces={'G1':[*range(48),*range(84,140)],'G2':[],'G3':list(range(72,156))}
        for name,expected in traces.items():
            pts=[r['sourceIndex'] for r in self.rows if r['shot']==name]
            shot=self.limits['shots'][name]
            self.assertEqual([j for j in pts if rush.guides.active(name,shot,j)],expected)
        self.assertEqual(len(rush.guides.evidence()['sheets']),9)

    def test_reject_wrong_timing(self):
        for index,k,v in [(56,'sourceOffset',0),(34,'sourceAudio',True),(1,'scale','1/60'),
                          (2,'start',0),(57,'crossfade',1),(40,'id',15)]:
            job=deepcopy(self.job)
            job['cues'][index][k]=v
            with self.subTest(field=k),self.assertRaises(ValueError):
                rush.layout(self.plan,job,self.limits)

    def test_reject_other_version(self):
        with self.assertRaises(ValueError):rush.layout(dict(self.plan,status='draft'),self.job,self.limits)
        with self.assertRaises(ValueError):rush.layout(self.plan,dict(self.job,engineFrames=300),self.limits)
        with self.assertRaises(ValueError):rush.layout(dict(self.plan,clip='another'),self.job,self.limits)
        plan=deepcopy(self.plan)
        plan['gameShots']['G3']['cuts'][0]['viewport'][0]+=1
        with self.assertRaises(ValueError):rush.layout(plan,self.job,self.limits)

    def test_source(self):
        study,log=rush.original()
        self.assertEqual(study['frameReview']['count'],len(self.rows))
        self.assertEqual(log,self.limits)
        self.assertFalse(study['publicUseConfirmed'])
