"""Metadata tests. No source decode, fake approval, reservations or file writes."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import lock112 as lock


class BeforeVoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study,cls.draft=lock._base()
        cls.check=lock._camera(cls.study)
        raw=(lock.W/lock.STEM/'trace.jsonl').read_text('utf-8-sig')
        cls.trace=[json.loads(line) for line in raw.splitlines()]

    def test_metadata_only(self):
        original=Path.open
        def metadata(p,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(p.suffix.lower(),{'.json','.py','.txt','.jsonl'})
            return original(p,mode,*args,**kwargs)
        with patch.object(Path,'open',metadata), \
             patch.object(lock.guide,'save_overview',side_effect=AssertionError), \
             patch.object(lock.source,'run',side_effect=AssertionError), \
             patch.object(lock.source,'prepare',side_effect=AssertionError), \
             patch.object(lock.score,'reference',side_effect=AssertionError), \
             patch.object(lock,'documents',side_effect=AssertionError):
            status=lock.inventory()
        self.assertTrue(status['metadataOnly'])
        self.assertEqual(status['lines'],55)
        self.assertEqual(status['cameraRows'],258)
        self.assertEqual(status['clip'],'ytCulODDO9Q')
        self.assertEqual(status['priorClip'],'HDFGr0RhMB0')
        self.assertFalse(hasattr(lock,'lock'))
        for path in (lock.OVERVIEW,lock.LOG):
            self.assertEqual(path.relative_to(lock.ROOT).as_posix() in status['pending'],not path.is_file())

    def test_two_views_and_clock(self):
        self.assertEqual(len(self.trace),258)
        self.assertEqual(self.trace[2*61+1]['netFaces'],1)
        self.assertEqual(self.trace[2*62+1]['netFaces'],5)
        self.assertEqual(self.trace[2*103]['events'],'save B BCDE')
        self.assertEqual(self.trace[2*108]['events'],'release B CDE')
        for index,key,value in [(0,'panel',1),(7,'shown','ABCDE'),(141,'netFaces',1),
                                (206,'saved',0),(231,'kind','work'),(256,'tick',59)]:
            changed=self.trace.copy()
            changed[index]=dict(changed[index],**{key:value})
            with self.assertRaises(ValueError):
                lock._technical(self.check,changed)
        with self.assertRaises(ValueError):
            lock._technical(self.check,self.trace[:-1])

    def test_original_guide_fails_correction(self):
        # Reconstruct just the shape of the old, uncorrected overview metadata.
        frames=[]
        for i in lock.guide.KEYFRAMES:
            c=self.check['checks'][i]
            frames.append(dict(frame=i,id=c['id'],view=c['view'],tick=c['tick'],
                               sha256=self.check['frames'][f'{i:05}.png'],captions=deepcopy(c['captions'])))
        cfg=self.check['inputs']
        before=dict(check=lock.guide.CHECK_SHA,trace=lock.guide.TRACE_SHA,
                    driver=lock.sha(lock.P/'guide112_v2.py'),font=cfg['font'],
                    indices=list(lock.guide.KEYFRAMES),sampledOnly=True,visualReview=False,
                    humanApproved=False,finalCapture=False,width=375,canvas=1080,insert=984,
                    frames=frames,sheets={k:'0'*64 for k in lock.guide.LANGS})
        self.assertEqual(len(frames),28)
        self.assertEqual({f"D{r['view']}" for r in frames},lock.DEMO)
        for lang in ('ko','en'):
            with self.assertRaisesRegex(ValueError,'Stale guide'):
                lock._overview(before,self.check)
            for r in frames:
                a=r['captions'][lang]
                a[1]=a[1].replace('\u2212','-')
        lock._overview(before,self.check)
        with self.assertRaises(ValueError):
            lock._overview(dict(before,insert=1080),self.check)
        frames.reverse()
        with self.assertRaises(ValueError):
            lock._overview(before,self.check)

    def test_incomplete_evidence_never_becomes_a_plan(self):
        with patch.object(lock,'REVIEW',lock.STUDY):
            with self.assertRaisesRegex(ValueError,'Incomplete V2 review'):
                lock._review(lock.STUDY_SHA,self.study,self.draft)
        with self.assertRaisesRegex(ValueError,'full review SHA'):
            lock._pinned(lock.PROOF,lock.guide.CHECK_SHA[:16])
        with self.assertRaisesRegex(ValueError,'Changed'):
            lock._pinned(lock.PROOF,lock.STUDY_SHA)
        with patch.object(lock.source,'active'), \
             patch.object(lock,'REVIEW',lock.ROOT/'missing-for-read-only-test.json'), \
             patch.object(lock.source,'prepare',side_effect=AssertionError):
            with self.assertRaises(FileNotFoundError):
                lock.proposal(lock.STUDY_SHA)

    def test_absent_corrected_receipt_stops_before_media(self):
        missing=lock.OVERVIEW.with_name('absent-for-read-only-test.json')
        with patch.object(lock.source,'active'), \
             patch.object(lock,'_review',return_value={'guideCheck':'1'*64}), \
             patch.object(lock,'OVERVIEW',missing), \
             patch.object(lock,'_camera',return_value=self.check), \
             patch.object(lock.source,'prepare',side_effect=AssertionError):
            with self.assertRaises(FileNotFoundError):
                lock.documents(lock.STUDY_SHA)

    def test_bilingual_cue_contract(self):
        lines=self.study['proposedLines']
        self.assertEqual([r['id'] for r in lines if r['shot']=='G2'],[28,29,30])
        for i,k,v in ((0,'id',True),(5,'ko',' '),(37,'en',''),(47,'shot','G3'),(52,'shot','D12')):
            copy=deepcopy(lines)
            copy[i][k]=v
            with self.assertRaises(ValueError):
                lock._lines(copy)
        with self.assertRaises(ValueError):
            lock._lines(lines[:-1])

    def test_half_open_game_clock_without_selection(self):
        survey=lock.read(lock.ROOT/self.study['frameReview']['path'])
        windows=lock.source.requests(self.study,survey,self.draft)
        self.assertEqual(tuple(windows),('G1','G2a','G2b','G3'))
        for key,window in windows.items():
            pts=[window['anchorPts']+1001*i for i in range(-5,5)]
            row=dict(window,pts=pts,stopPts=pts[-1]+1001)
            item=dict(window=key,viewport=window['viewport'],startPts=pts[1],stopPts=pts[7],
                      confirmed=False,localScopeChecked=False)
            args=(window['shot'],item,{key:row})
            self.assertEqual(lock._interval(*args)['pts'],pts[1:7])
            with self.assertRaisesRegex(ValueError,'Unconfirmed'):
                lock._cut(*args)
            for change in (dict(window='G1+G2'),dict(stopPts=pts[7]+1),dict(startPts=True),
                           dict(viewport=[0,0,900,900]),dict(stopPts=pts[1])):
                with self.assertRaises(ValueError):
                    lock._interval(window['shot'],dict(item,**change),{key:row})
            pts[3]+=1
            with self.assertRaises(ValueError):
                lock._interval(*args)


if __name__=='__main__':
    unittest.main()
