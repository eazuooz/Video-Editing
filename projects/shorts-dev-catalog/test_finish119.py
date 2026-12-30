"""#119. Metadata, synthetic pixels and mocked streams only. No media or launch."""
from contextlib import nullcontext
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch, sentinel

import numpy as np

import finish119 as f
import guide_body119 as body
from test_clock119 import simulated


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = f.clock119.takes_plan()
        with patch.object(f.clock119,'native',side_effect=lambda data,item:data):
            cls.job,_,_ = f.clock119.build(simulated(cls.plan))
        cls.copy = f.read(f.P/'trials/119-copy-v1.json')

    def test_real_text_pins_and_native_game_clock(self):
        for name,pin in f.TOOLS.items():
            self.assertEqual(f.sha(f.game.binding.local(f.P/name,f.P)),pin,name)
        self.assertEqual(f.encoder.PINS,f.PINS)
        self.assertEqual(f.compose119._validate(self.job),self.plan)
        with patch.object(f.game,'Reader',side_effect=AssertionError('No media')):
            doc,poster,windows = f.metadata(self.job,f.COPY)
        self.assertEqual(doc,self.copy)
        self.assertEqual(poster,json.loads(json.dumps(poster)))
        self.assertIsNone(poster['frame'])
        self.assertTrue(poster['independent'])
        self.assertEqual((poster['shot'],poster['sourceFrame'],poster['pts']),('G2',8662,8670662))
        self.assertEqual(poster['crop'],self.plan['coverCandidate']['rgbSha'])
        self.assertEqual(poster['viewport'],[585,0,984,984])
        self.assertEqual([w['window'] for w in windows],['G1','G2','G3'])
        for edit,(x,w) in zip(windows,[(605,984),(585,984),(540,900)],strict=True):
            pts = [p for c in self.job['cues'] if c['shot']==edit['shot'] for p in c['sourcePts']]
            self.assertEqual(edit['viewport'],[x,0,w,w])
            self.assertEqual(edit['scale'],'1/60000')
            self.assertEqual(pts,list(range(edit['firstPts'],edit['endPts'],1001)))
        self.assertTrue(18968*1001<=windows[-1]['firstPts']<windows[-1]['endPts']<=19122*1001)
        self.assertFalse(doc['approved'])

    def test_wrong_copy_cover_or_footage(self):
        self.assertRaises(ValueError,f.metadata,self.job,'a'*64)
        for bad in ('poster','title','music','public','source'):
            doc = deepcopy(self.copy)
            if bad=='poster':
                doc['coverSourceFrame'] = 8650
            elif bad=='title':
                doc['ko']['title'] += '!'
            elif bad=='music':
                doc['en']['description'] += 'more'
            elif bad=='source':
                doc['ko']['description'] = doc['ko']['description'].replace('No Copyright Gameplay','')
            else:
                doc['publicUseConfirmed'] = True
            with self.subTest(bad=bad),patch.object(f,'read',side_effect=[self.plan,doc]):
                self.assertRaises(ValueError,f.metadata,self.job,f.COPY)
        cue = self.job['cues'][-1]
        for key,val in [('sourcePts',cue['sourcePts'][1:]),('viewport',[585,0,984,984]),
                        ('window','G2'),('sourceAudio',True),('sourceFrame',32380)]:
            job = deepcopy(self.job)
            job['cues'][-1][key] = val
            self.assertRaises(ValueError,f._window,job,self.plan,8662)

    def test_cover_has_its_own_reader(self):
        poster,_ = f._window(self.job,self.plan,8662)
        reader = Mock(seen=set(),return_value=Mock(mode='RGB',size=(1080,1080)))
        with patch.object(f.game,'Reader',return_value=reader) as factory:
            self.assertRaises(ValueError,f._cover_panel,dict(poster,frame=10))
            factory.assert_not_called()
            f._cover_panel(poster)
            key = ('G2',8662*1001)
            rows, = factory.call_args.args
            self.assertEqual(list(rows),[key])
            self.assertEqual(rows[key]['viewport'],(585,0,1569,984))
            self.assertEqual(rows[key]['crop'],poster['crop'])
            reader.assert_called_once_with(*key)
            reader.return_value.resize.assert_called_once_with((984,984),f.Image.Resampling.LANCZOS)
            reader.close.assert_called_once()
            reader.seen.add(10)
            self.assertRaises(ValueError,f._cover_panel,poster)
            self.assertEqual(reader.close.call_count,2)


def dummy_stack():
    stack = np.zeros((2160,1080,3),np.uint8)
    panel = stack[f.SQUARE]
    for i,(x,y,w,h) in enumerate(f.CELLS):
        panel[y-42:y-19,x+130:x+300] = 210
        panel[y+50:y+100,x+80+i*20:x+280] = 205
    stack[332:360,220:860] = 245
    stack[1972:2049,256:752] = 255
    return stack


class Layout(unittest.TestCase):
    def test_actual_layout_without_rendering(self):
        # Check both panel implementations by recording crop and placement
        # commands. The D7 lower cells receive diagrams, not extra crops.
        for arm,i in [(False,31),(True,18),(True,52)]:
            src = Mock(mode='RGB',size=(1080,1080))
            names = ['left','right','metric 1','metric 2']
            guide = dict(labels=names,arm=arm,marks=[[('section',0)],[('section',1)]])
            with patch.object(body,'describe',return_value=guide), \
                    patch.object(body,'_draw') as diagram,patch.object(body.arm119,'mark') as mark, \
                    patch.object(body.arm119,'labels',return_value=names), \
                    patch.object(body.Image,'new') as canvas,patch.object(body.ImageDraw,'Draw'), \
                    patch.object(body,'text') as label,patch.object(body.arm119,'text') as arm_label:
                tile = body.panel(src,dict(id=i),[Mock() for _ in range(4)],{},'ko',reached=True)
            canvas.assert_called_once_with('RGB',(984,984),body.INK)
            self.assertEqual([a.args[1] for a in tile.paste.call_args_list],[(x,y) for x,y,w,h in f.CELLS])
            self.assertEqual([a.args[0] for a in src.crop.call_args_list],[
                (0,0,540,540),(540,0,1080,540),(0,540,540,1080),(540,540,1080,1080)])
            self.assertEqual([a.args[0] for a in src.crop.return_value.resize.call_args_list],[(432,432)]*4)
            self.assertEqual([a.args[1:3] for a in (arm_label if arm else label).call_args_list],
                             [(276,29),(708,29),(276,521),(708,521)])
            self.assertEqual((diagram.call_count,mark.call_count),(0,4) if arm else (2,0))

    def test_no_cell_can_be_flat_or_swapped(self):
        stack = dummy_stack()
        cue = dict(id=31,shot='D7',clockFrames=[60])
        stats = f._compare(stack[:1920],stack,cue,False,{})
        self.assertEqual(set(stats),f.METRICS)
        self.assertAlmostEqual(stats['correlation'],1)
        self.assertEqual(stats['error'],0)
        for x,y,w,h in f.CELLS:
            flat = stack.copy()
            flat[f.SQUARE][y:y+h,x:x+w] = 0
            self.assertRaisesRegex(ValueError,'Flat',f._compare,flat[:1920],flat,cue,False,{})
            moved = stack[:1920].copy()
            moved[f.SQUARE][y:y+h,x:x+w] = stack[f.SQUARE][y:y+h,984-x-w:984-x]
            self.assertRaises(ValueError,f._compare,moved,stack,cue,False,{})
            damaged = stack[:1920].copy()
            damaged[f.SQUARE][y-37:y-32,x+153:x+158] = 0
            self.assertRaises(ValueError,f._compare,damaged,stack,cue,False,{})

    def test_caption_and_arm_controls(self):
        stack = dummy_stack()
        full = stack[:1920].copy()
        for i,shot in [(18,'D4'),(52,'D12'),(34,'D8'),(41,'D9')]:
            c = dict(id=i,shot=shot,clockFrames=[2])
            f._compare(full,stack,c,False,{})
            changed = full.copy()
            changed[f.SQUARE][801:815,685:697] = 220
            self.assertRaises(ValueError,f._compare,changed,stack,c,False,{})
        self.assertRaises(ValueError,f._compare,full,stack,c,True,{})
        full[1480:1720] = stack[1920:2160]
        f._compare(full,stack,c,True,{})
        self.assertRaises(ValueError,f._compare,full,stack,c,False,{})

    def test_game_uses_the_full_square_and_its_own_question(self):
        stack = dummy_stack()
        stack[f.SQUARE][492:] = 0
        for shot,i in [('G1',1),('G2',43),('G3',67)]:
            c = dict(id=i,shot=shot,sourcePts=[1001])
            full = stack[:1920].copy()
            f._compare(full,stack,c,False,f.compose119.REACTIONS)
            full[333:338,246:251] = 0
            self.assertRaises(ValueError,f._compare,full,stack,c,False,f.compose119.REACTIONS)
        self.assertRaises(ValueError,f._compare,stack[:1920],stack,dict(c,clockFrames=[1]),False,{})


class Streams(unittest.TestCase):
    def fake(self,frames,seen):
        job = dict(n=119,frames=3,gameFrames=2,cues=[
            dict(id=1,start=0,count=2,sourcePts=[1001,2002],captionStart=1,captionEnd=2),
            dict(id=2,start=2,count=1,captionStart=2,captionEnd=3)])
        app = Mock()
        app.editor.return_value = nullcontext((sentinel.reel,Mock(seen=seen)))
        bundle = (None,None,job,None,None,Path('qa'),None,Path('dest'))
        encoder = Mock()
        encoder.stacks.return_value = [(j,job['cues'][int(j==2)],0) for j in range(3)]
        def stream(media,count):
            return (Mock() for _ in range(frames))
        with patch.object(f,'encoder',encoder), \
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
        with patch.object(Path,'exists',return_value=False),patch.object(Path,'is_symlink',return_value=True):
            self.assertRaisesRegex(ValueError,'prior decode',f._fresh,Path('qa'),Path('dest'))


if __name__=='__main__':
    unittest.main()
