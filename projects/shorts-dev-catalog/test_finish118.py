"""Text pins, synthetic timelines and arrays only. No media or reservation."""
from contextlib import nullcontext
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch, sentinel

import numpy as np

import finish118 as f
from sound118 import MUSIC, CREDITS
from test_game118 import timeline


def copy_for(plan):
    source = plan['gameShots']['G1']['credit']
    note = 'VoxCPM2 CC BY '+source['author']+' '+source['url']+'\n'+plan['reference']['url']
    doc = dict(n=118,plan=f.PLAN,coverSourceFrame=12984,localReviewOnly=True,music=MUSIC,
               publicUseConfirmed=False,approved=False,uploaded=False)
    for lang,key in [('ko','title'),('en','titleEn')]:
        doc[lang] = dict(title=plan[key],description=note+'\n\n'+CREDITS[lang])
    return doc


class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = f.game._read(f.game.binding.PLAN,f.PLAN)
        cls.job = timeline(cls.plan)

    def metadata(self,doc):
        with patch.object(f,'sha',side_effect=[f.PLAN,'2'*64]), \
                patch.object(f,'read',side_effect=[self.plan,doc]):
            return f.metadata(self.job,'2'*64)

    def test_pins_contiguous_crops_and_independent_still(self):
        self.assertTrue(all(f.sha(f.P/k)==pin for k,pin in f.TOOLS.items()))
        self.assertEqual(f.PLAN,f.compose118.PLAN)
        with patch.object(f.game,'Reader',side_effect=AssertionError('No external media')):
            doc,poster,windows = self.metadata(copy_for(self.plan))
        self.assertEqual(poster,json.loads(json.dumps(poster)))
        self.assertIsNone(poster['frame'])
        self.assertEqual(poster['sourceFrame'],12984)
        self.assertEqual(poster['pts'],12996984)
        self.assertEqual(poster['crop'],self.plan['coverCandidate']['rgbSha'])
        self.assertEqual(poster['viewport'],[500,232,778,778])
        self.assertEqual(poster['window'],'G1b')
        self.assertLessEqual(windows[0]['endPts'],poster['pts'])
        self.assertEqual([w['window'] for w in windows],['G1b','G2b','G3b'])
        for edit,x in zip(windows,(500,480,500),strict=True):
            pts = [p for c in self.job['cues'] if c['shot']==edit['shot'] for p in c['sourcePts']]
            self.assertEqual(edit['viewport'],[x,232,778,778])
            self.assertEqual(edit['scale'],'1/60000')
            self.assertEqual(pts,list(range(edit['firstPts'],edit['endPts'],1001)))
        self.assertFalse(doc['approved'])

    def test_wrong_credit_cover_crop_or_sequence(self):
        for what in ('wrong poster','revised title','missing credit','public'):
            doc = copy_for(self.plan)
            if what=='wrong poster':
                doc['coverSourceFrame'] = 12772
            elif what=='revised title':
                doc['ko']['title'] += '!'
            elif what=='missing credit':
                doc['en']['description'] += 'more'
            else:
                doc['publicUseConfirmed'] = True
            with self.subTest(what=what):
                self.assertRaises(ValueError,self.metadata,doc)
        for edit in ('gap','crop','window','step','source audio'):
            job = deepcopy(self.job)
            cue = job['cues'][29]
            if edit=='gap':
                cue['sourcePts'][0] -= 1001
            elif edit=='crop':
                cue['viewport'][0] = 500
            elif edit=='window':
                cue['window'] = 'G2'
            elif edit=='step':
                cue['sourcePts'][1] = cue['sourcePts'][0]+256
            else:
                cue['sourceAudio'] = True
            with self.subTest(edit=edit):
                self.assertRaises(ValueError,f._window,job,self.plan,12984)

    def test_cover_reader_only_one_key_and_no_timeline_frame(self):
        poster,_ = f._window(self.job,self.plan,12984)
        reader = Mock(seen=set(),return_value=Mock(mode='RGB',size=(1080,1080)))
        with patch.object(f.game,'Reader',return_value=reader) as factory:
            self.assertRaises(ValueError,f._cover_panel,dict(poster,frame=10))
            factory.assert_not_called()
            f._cover_panel(poster)
            key = ('G1',12984*1001)
            rows, = factory.call_args.args
            self.assertEqual(list(rows),[key])
            self.assertEqual(rows[key]['viewport'],(500,232,1278,1010))
            self.assertEqual(rows[key]['crop'],poster['crop'])
            reader.assert_called_once_with(*key)
            reader.return_value.resize.assert_called_once_with((984,984),f.Image.Resampling.LANCZOS)
            reader.close.assert_called_once()
            reader.seen.add(10)
            self.assertRaises(ValueError,f._cover_panel,poster)
            self.assertEqual(reader.close.call_count,2)

    def test_one_field_without_fake_lower_camera(self):
        # Flat lower half. This is a valid single desk with a dark note area.
        stack = np.zeros((2160,1080,3),np.uint8)
        stack[f.SQUARE][:360,120:580] = 235
        full = stack[:1920].copy()
        cue = dict(id=31,shot='D8')
        stats = f._compare(full,stack,cue,False,{})
        self.assertEqual(set(stats),f.METRICS)
        self.assertAlmostEqual(stats['correlation'],1)
        self.assertEqual(stats['error'],0)
        # A lost cell in the middle or lower detail windows matters even if
        # it is too small to change the overall view correlation.
        for x,y in ((0,0),(325,503),(411,824),(974,974)):
            changed = full.copy()
            changed[f.SQUARE][y:y+10,x:x+10] = 255
            self.assertRaisesRegex(ValueError,'stroke',f._compare,changed,stack,cue,False,{})
        self.assertRaises(ValueError,f._compare,full,stack,cue,True,{})
        stack[1920+52:1920+129,256:752] = 255
        full[1480:1720] = stack[1920:2160]
        f._compare(full,stack,cue,True,{})
        self.assertRaises(ValueError,f._compare,full,stack,cue,False,{})

    def test_clarification_and_flashback(self):
        stack = np.zeros((2160,1080,3),np.uint8)
        stack[f.SQUARE][100:130,200:700] = 250
        for top in (316,365,1430):
            frame = stack[:1920].copy()
            frame[top:top+17,240:300] = 255
            self.assertRaises(ValueError,f._compare,frame,stack,dict(id=67,shot='G3'),False,{})


class Streams(unittest.TestCase):
    def fake(self,frames,seen):
        job = dict(n=118,frames=3,gameFrames=2,cues=[
            dict(id=1,start=0,count=2,sourcePts=[1001,2002],captionStart=1,captionEnd=2),
            dict(id=2,start=2,count=1,captionStart=2,captionEnd=3)])
        app = Mock()
        app.editor.return_value = nullcontext((sentinel.reel,Mock(seen=seen)))
        bundle = (None,None,job,None,None,Path('qa'),None,Path('dest'))
        encoder = Mock()
        encoder.stacks.return_value = [(j,job['cues'][int(j==2)],0) for j in range(3)]
        def stream(media,count):
            return (Mock() for _ in range(frames))
        with patch.dict('sys.modules',{'encode118':encoder}), \
                patch.object(f.av,'open',return_value=nullcontext(None)), \
                patch.object(f.check,'stream_frames',side_effect=stream), \
                patch.object(f,'check_clock') as clock, \
                patch.object(f,'_compare',return_value=dict.fromkeys(f.METRICS,1.)) as check, \
                patch.object(f,'_sample',return_value={'phone':'a'}) as save, \
                patch.object(f,'_cover_panel',return_value=sentinel.still) as poster:
            rec,images,still = f._decode(app,bundle,{1:'a'},sentinel.cover)
            self.assertEqual(images,{'phone':'a'})
            self.assertIs(still,sentinel.still)
            self.assertEqual(clock.call_count,6)
            self.assertEqual([r.args[3] for r in check.call_args_list],[False,False,False,True,False,True])
            self.assertEqual(rec['1']['visible'],1)
            self.assertEqual(rec['2']['clean']['error'],[1.,2])
            save.assert_called_once()
            poster.assert_called_once_with(sentinel.cover)

    def test_both_cuts_and_no_poster_in_coverage(self):
        self.fake(3,{0,1})
        for count,seen in [(2,{0,1}),(4,{0,1}),(3,{0,1,2}),(3,{0})]:
            self.assertRaises(ValueError,self.fake,count,seen)

    def test_no_relaunch_even_if_ticket_is_symlink(self):
        encoder = Mock()
        with patch.dict('sys.modules',{'encode118':encoder}), \
                patch.object(Path,'exists',return_value=False),patch.object(Path,'is_symlink',return_value=True):
            self.assertRaisesRegex(ValueError,'prior decode',f._fresh,Path('qa'),Path('dest'))


if __name__=='__main__':
    unittest.main()
