"""Read-only tests for the TABS narration proposal. No lock, production or media."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import bind119 as b


class TabsBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft = b.read(b.prep.LESSON)
        cls.raw = b.read(b.RAW)
        cls.note,cls.ending,cls.logs = b.observation(cls.draft)
        cls.revised = dict(cls.draft,lines=b.reviewed_lines(cls.draft,cls.ending))
        cls.mapping = b.states.build()

    def test_metadata_preview(self):
        original = Path.open
        def text_only(path,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(path.suffix,('.py','.txt','.json','.jsonl','.runs','.meta','.cs','.shader','.uproject'))
            return original(path,mode,*args,**kwargs)
        with patch.object(Path,'open',text_only), patch.object(b,'reserve') as acquire, \
             patch.object(b.obs,'prepare',side_effect=AssertionError('pre-lock only')), \
             patch.object(b.obs,'pending',side_effect=AssertionError('pre-lock only')):
            docs = b.build()
            files = b.inventory()
        acquire.assert_not_called()
        plan,pilot,trial,link = docs[b.PLAN],docs[b.PILOT],docs[b.TRIAL],docs[b.LINK]
        self.assertEqual(docs,{k:json.loads(b.data(v)) for k,v in docs.items()})
        self.assertEqual(b.signature(plan),pilot['planSha'])
        self.assertEqual(b.signature(pilot),trial['pilotSha'])
        self.assertEqual(b.signature(link),trial['sha256'])
        self.assertEqual(link['originalPlan'],self.raw['inputs']['plan'])
        self.assertEqual(plan['lines'],self.revised['lines'])
        self.assertEqual(plan['endingSource']['proposed'],self.ending['proposed'])
        self.assertEqual(plan['endingSource']['reason'],self.ending['reason'])
        self.assertFalse(plan['endingSource']['captionTimingVerified'])
        self.assertEqual(len(b.paragraphs(plan)),18)
        self.assertEqual(link['pending']['poses'],1169)
        self.assertEqual(len(trial['extra']),3)
        self.assertIn('landing-323-',trial['extra'][-1]['path'])
        self.assertNotIn('한 사람',plan['refmap']['B73'][-1])
        self.assertEqual(pilot['physicsFlags'],self.raw['observed']['flags'])
        self.assertFalse(any(plan[k] for k in ('fullListening','sourceAudio','guideVerified','voiceTimed',
                         'finalCapture','continuousPlayback','humanApproved','coverSelected','publicUseConfirmed')))
        for folder in (b.ARCHIVE,b.GAME):
            self.assertEqual(files[folder/'game.mp4'],self.note['source'])
        self.assertTrue(all(p.is_file() for p in files))
        self.assertEqual(sum(p.suffix=='.png' for p in files),228)

    def test_archive_clock_is_not_the_copy_path(self):
        self.assertEqual(len(self.logs),4)
        for log,_ in self.logs.values():
            self.assertEqual(Path(log['sourcePath']),b.ARCHIVE/'game.mp4')
            self.assertNotEqual(Path(log['sourcePath']),b.GAME/'game.mp4')

    def test_english_only_shortened_for_ending(self):
        rows = self.revised['lines']
        self.assertEqual(rows[:65],self.draft['lines'][:65])
        self.assertEqual([x['en'] for x in rows[65:]],['See the legs?','Different directions.'])
        self.assertLess(sum(len(x['en']) for x in rows[65:]),36)
        for row,original in zip(rows[65:],self.ending['proposed'],strict=True):
            self.assertEqual(dict(row,en=original['en']),original)
        with self.assertRaises(ValueError):
            b.paragraphs(dict(self.draft,lines=rows[:65]+self.ending['proposed']))

    def test_no_unseen_contact_or_script_drift(self):
        with self.assertRaises(ValueError):
            b.paragraphs(self.draft)
        plan = self.revised
        self.assertEqual(b.paragraphs(plan)[-1]['text'],'쓰러진 병사들, 다리 방향이 다르죠?')
        for idx in (0,38,51,65,66):
            wrong = deepcopy(plan)
            wrong['lines'][idx]['en'] = 'What lands first?'
            with self.assertRaises(ValueError):
                b.paragraphs(wrong)

    def test_native_ranges(self):
        shots = b.games(self.revised,self.note,self.ending,self.logs)
        for key,start,end,frame in [('G1',18102,18454,18197),('G2',8512,8818,8650),('G3',18968,19122,19012)]:
            cut, = shots[key]['cuts']
            anchor, = shots[key]['anchors']
            self.assertEqual(cut['sourceFrames'],[start,end])
            self.assertEqual(cut['pts'],list(range(start*1001,end*1001,1001)))
            self.assertEqual(anchor['sourcePts'],frame*1001)
            self.assertEqual(cut['timeBase'],[1,60000])
        end = shots['G3']
        cut, = end['cuts']
        self.assertEqual([cut['first'],cut['stop'],cut['frames']],[86,240,154])
        self.assertEqual(cut['viewport'],[540,0,900,900])
        self.assertEqual(end['anchors'][0]['id'],67)
        self.assertEqual(end['comparisonFrame'],19012)
        self.assertFalse(end['firstContactVisible'] or end['trackSingleSoldier'] or end['pointers'])

    def test_changed_clock_or_sample_rejected(self):
        wrong = deepcopy(self.ending)
        wrong['candidate']['samples'][1]['crop'] = 'f'*64
        with self.assertRaises(ValueError):
            b.games(self.revised,self.note,wrong,self.logs)
        row = self.logs[(b.D/self.ending['studies'][1]['proof']).parent][0]['shots']['G3']
        pts = row['pts'].copy()
        pts[239] += 1001
        with patch.dict(row,pts=pts), self.assertRaises(ValueError):
            b.games(self.revised,self.note,self.ending,self.logs)

    def test_replay_has_unfilmed_contacts_and_two_preserved_warnings(self):
        groups = b.parts(self.draft,self.raw,self.mapping)
        self.assertEqual({k:r['pickups'] for k,r in groups.items() if r['pickups']},
                         {'D2':[6],'D8':[33],'D9':[48,55]})
        self.assertEqual(groups['D9']['physicsTicks'][8:10],[35,36])
        with patch.dict(self.raw['observed'],flags=[]), self.assertRaises(ValueError):
            b.parts(self.draft,self.raw,self.mapping)
        with patch.dict(self.raw['observed'],shoulderFirstMotion={'3':5}), self.assertRaises(ValueError):
            b.parts(self.draft,self.raw,self.mapping)
        with patch.dict(self.mapping,landmarks=[]), self.assertRaises(ValueError):
            b.parts(self.draft,self.raw,self.mapping)


if __name__=='__main__':
    unittest.main()
