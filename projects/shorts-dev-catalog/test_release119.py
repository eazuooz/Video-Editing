"""Offline JSON, synthetic speech marks and in-memory playback checks only."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import release119 as r
from test_clock119 import simulated, clock


class Release119(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        q = Path('fixture/edition')
        cls.ed = SimpleNamespace(plan=r.binding.PLAN,key='a'*20,qa=q,receipt=q/'receipt',
                                 viewer=q/'viewer',copy=q/'copy')
        cls.plan = clock.takes_plan()
        with patch.object(clock,'native',side_effect=lambda data,item:data):
            cls.job = clock.build(simulated(cls.plan))[0]
        cls.proof = dict(files={f:'a'*64 for f in r.FILES},
                         images={f'decoded-{k}-{i:04}.jpg':'b'*64 for i in (0,cls.job['frames']-1)
                                 for k in ('phone','full')},edits=['G1','G2','G3'])
        with patch.object(r.compose119.Native,'read',side_effect=AssertionError('PNG read')):
            cls.checked = r.compose119.resolve()
            with patch.object(r.compose119,'resolve',return_value=cls.checked):
                cls.physics = r._physics(cls.plan,cls.job)

    def test_verified_reference_and_scout(self):
        self.assertRaises(ValueError,r._edition,118,self.ed.key)
        pins = r._source_study(self.plan)
        self.assertEqual(pins['plans/119.json'],r.PLAN)
        self.assertEqual(pins['gameSource'],self.plan['gameShots']['G3']['sha256'])
        self.assertEqual(pins['endingStudy'],r.PREP['landing-323-b7f2b49e419fdfaa/frames.json'])
        self.assertEqual(len(pins['referenceSheet']),64)
        self.assertRaises(ValueError,r._source_study,dict(self.plan,code='B72'))
        self.assertRaises(ValueError,r._source_study,dict(self.plan,sourceAudio=True))
        with patch.dict(r.SOURCE_PINS,{'ticks119.py':'0'*64}):
            self.assertRaises(ValueError,r._source_study,self.plan)

    def test_required_issued_inputs(self):
        pins = {k:r.SOURCE_PINS.get(k,'f'*64) for k in r.REQUIRED}
        job = self.job
        meta = dict(n=119,plan=r.PLAN,programs=pins,voice=job['voice'],audit=job['audit'],
                    clock=r.sha_bytes(job),pcm=job['pcmSha'],frameCount=job['frames'],
                    localReviewOnly=True,humanApproved=False)
        def check(meta):
            return r._programs(meta,job,r.sha_bytes(meta),meta['programs'])
        # Only this isolated test simulates the future file hashes.
        with patch.object(r,'sha',side_effect=lambda p:pins[p.relative_to(r.P).as_posix()]):
            self.assertEqual(check(meta),pins)
            self.assertRaises(ValueError,check,dict(meta,pcm='wrong'))
            for key in r.REQUIRED:
                reduced = dict(pins)
                del reduced[key]
                self.assertRaises(ValueError,check,dict(meta,programs=reduced))
            bad = dict(meta,programs={**pins,'clock_pick119.py':'0'*64})
            self.assertRaises(ValueError,check,bad)

    def test_synthetic_clock_against_archived_camera_traces(self):
        physics = self.physics
        self.assertEqual(physics['nativeImages'],888)
        self.assertEqual(physics['imageManifest'],'045a5ded0f21b807a5b40b2149964e8aa53ed46b4be1db03b1632e3ccfa99aba')
        self.assertEqual(len(physics['assetHashes']),4)
        self.assertEqual([physics['steps'][i-1]['cutFrames'] for i in (8,9,12)],
                         [[1432,1784],[1784,2031],[2401,2569]])
        self.assertEqual([s['shot'] for s in physics['steps']],[f'D{i}' for i in range(1,16)])
        self.assertEqual(len(physics['originalPhysicsFlags']),2)
        self.assertEqual([(x['physicsTick'],x['source']) for x in physics['landmarks'] if x['cue']==52],
                         [(1,['pilot',157]),(5,['pilot',161])])

    def test_missing_first_response_and_wrong_trial(self):
        with patch.object(r.compose119,'resolve',return_value=self.checked):
            bad = deepcopy(self.job)
            c = bad['cues'][51]
            c['clockFrames'][c['anchorFrame']-c['start']] = 30
            self.assertRaises(ValueError,r._physics,self.plan,bad)
            different = deepcopy(self.plan)
            different['experiments'][7]['engine'] = 'Other'
            self.assertRaises(ValueError,r._physics,different,self.job)
            bad = deepcopy(self.plan)
            bad['guideEvidence']['landmarks'][0]['positions'] = [61]
            self.assertRaises(ValueError,r._physics,bad,self.job)

    def test_cut_and_source_mapping(self):
        first = dict(referenceDuration=34.5,referenceMap=[
            dict(ref=[0,16.28],cues=[1,30],sourceMeaning='hinge',revision='elbow'),
            dict(ref=[16.28,34.5],cues=[31,67],sourceMeaning='contact',revision='steps')])
        rows = r._mapping(self.plan,self.job,first)
        join = self.job['cues'][30]['start']
        self.assertEqual([w['cutFrames'] for w in rows],[[0,join],[join,self.job['frames']]])
        first['referenceMap'][-1]['ref'][1] = 34.5745
        self.assertRaises(ValueError,r._mapping,self.plan,self.job,first)
        first['referenceMap'][-1]['ref'][1] = 34.5
        first['referenceMap'][-1]['cues'] = [31,66]
        self.assertRaises(ValueError,r._mapping,self.plan,self.job,first)

    def test_audio_rows_and_join_clock(self):
        rows = r.mixed.spans(self.job)
        joins = [dict(before=a['take'],after=b['take'],sample48=2*b['startSample'],
                      cue=b['cues'][0],flag=False,db=1) for a,b in zip(rows,rows[1:])]
        audit = dict(records=[dict(item,voiceOverResidual=2,holds=[]) for item in rows],
                     levels=dict(joins=joins,review=[]),listenAgain=[])
        log = dict(observations=[row['take'] for row in rows])
        r._audio_rows(self.job,audit,log)
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,dict(observations=log['observations'][:-1]))
        audit['records'][2]['holds'].append('tail')
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)
        audit['listenAgain'] = rows[2]['cues']
        r._audio_rows(self.job,audit,log)
        joins[-1]['sample48'] += 2
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)
        joins[-1]['sample48'] -= 2
        joins[0]['db'] = -3
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)

    def test_listening_tails(self):
        pcm = bytes(range(24))
        def segment(a,b):
            return dict(start=a,end=b,sha256=sha256(pcm[2*a:2*b]).hexdigest())
        r._windows(pcm,[segment(0,7),segment(5,12)])
        self.assertRaises(ValueError,r._windows,pcm,[segment(0,5),segment(6,12)])
        self.assertRaises(ValueError,r._windows,pcm,[segment(0,11)])

    def documents(self,**change):
        evidence = {k:'c'*64 for chunk in r.DEPENDENCIES for k in chunk}
        policy = r.read(r.dashboard.R/'shared/publishing/video-production-control.json')['endToEndReviewPolicy']
        viewer = dict(viewerQuestion='different falls?',answer='support',limitations='isolated samples',
                      tests=[dict(expect='foot',seen='step')],observedFrames=[0,self.job['frames']-1],
                      continuousReferencePlayback=False,checks={k:'policy fixture' for k in policy['checks']})
        viewer.update(change)
        passed = [dict(observations='check',actions='fix',recheck='compare') for _ in range(3)]
        passed[0].update(referenceDuration=34.5,referenceMap=[
            dict(ref=[0,34.5],cues=[1,67],sourceMeaning='line',revision='test')])
        playback = dict(decoded=self.job['frames'],callbacks=self.job['frames'],dropped=0,rate=1,outputMuted=True,sha256='c'*64)
        q = self.ed.qa
        metadata = {self.ed.plan:self.plan, self.ed.copy:dict(ko=dict(title='test')),
                    q/'levels.json':dict(final={}),q/'english.json':dict(corrections={})}
        with patch.object(r,'read',side_effect=metadata.__getitem__),patch.object(r,'_cuts'), \
                patch.object(r,'_physics',return_value=self.physics):
            return r._documents(self.ed,self.proof,self.job,playback,evidence,viewer,passed,
                                'fixture','verified samples','inspected cards')

    def test_three_local_reviews(self):
        docs = self.documents()
        q = self.ed.qa
        self.assertEqual(len(docs),5)
        self.assertEqual(docs[q/'pass-1.json']['sourceLabel'],'B73')
        self.assertEqual(docs[q/'pass-2.json']['physics'],self.physics)
        receipt = docs[self.ed.receipt]
        self.assertFalse(any(receipt[k] for k in ('humanApproved','publicUseConfirmed','uploaded','releaseApproved')))
        for i,stage in enumerate(r.STAGES,1):
            report = docs[q/f'pass-{i}.json']
            self.assertEqual(report['checkId'],stage)
            self.assertEqual(r.sha_bytes(report),receipt['reviews'][i-1]['evidenceSha'])
        self.assertRaises(ValueError,self.documents,observedFrames=[0,63])
        self.assertRaises(ValueError,self.documents,continuousReferencePlayback=True)
        self.assertRaises(ValueError,self.documents,humanApproved=True)
        self.assertRaises(ValueError,self.documents,holds=['unresolved'])


if __name__=='__main__':
    unittest.main()
