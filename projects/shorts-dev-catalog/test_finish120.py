"""#120. Metadata, synthetic pixels and mocked streams only. No media or launch."""
from contextlib import nullcontext
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch, sentinel

import numpy as np

import finish120 as f
from test_clock120 import simulated,fake_record


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = f.clock120.takes_plan()
        selection = simulated(cls.plan)
        with fake_record(selection):
            cls.job,_,_ = f.clock120.build(selection)
        cls.copy = f.read(f.P/'trials/120-copy-v1.json')

    def test_real_text_pins_and_native_game_clock(self):
        for name,pin in f.TOOLS.items():
            self.assertEqual(f.sha(f.game.binding.local(f.P/name,f.P)),pin,name)
        self.assertEqual(f.encoder.PINS,f.PINS)
        self.assertEqual(f.compose120._validate(self.job),self.plan)
        with patch.object(f.game,'Reader',side_effect=AssertionError('No media')):
            doc,poster,windows = f.metadata(self.job,f.COPY)
        self.assertEqual(doc,self.copy)
        self.assertEqual(poster,json.loads(json.dumps(poster)))
        self.assertIsNone(poster['frame'])
        self.assertTrue(poster['independent'])
        self.assertEqual((poster['shot'],poster['window'],poster['sourceFrame'],poster['pts']),
                         ('G1','G1a',9581,159684))
        self.assertEqual(poster['viewport'],[420,0,1080,1080])
        self.assertEqual([w['window'] for w in windows],['G1a','G2b'])
        for window in windows:
            pts = [p for c in self.job['cues'] if c['shot']==window['shot'] for p in c['sourcePts']]
            self.assertEqual(window['viewport'],poster['viewport'])
            self.assertEqual(window['scale'],'1/1000')
            self.assertEqual(window['firstPts'],pts[0])
            self.assertEqual({b-a for a,b in zip(pts,pts[1:]+[window['endPts']])},{16,17})
            cut, = self.plan['gameShots'][window['shot']]['cuts']
            j = cut['pts'].index(pts[0])
            self.assertEqual(cut['pts'][j:j+len(pts)+1],pts+[window['endPts']])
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
                doc['ko']['description'] = doc['ko']['description'].replace('Lazy 4k','')
            else:
                doc['publicUseConfirmed'] = True
            with self.subTest(bad=bad),patch.object(f,'read',side_effect=[self.plan,doc,
                    f.read(f.P/'trials/120-lead.json')]):
                self.assertRaises(ValueError,f.metadata,self.job,f.COPY)
        cue = self.job['cues'][26]
        for key,val in [('sourcePts',cue['sourcePts'][1:]),('viewport',[420,0,960,960]),
                        ('window','G2a'),('sourceAudio',True),('sourceFrame',26539)]:
            job = deepcopy(self.job)
            job['cues'][26][key] = val
            self.assertRaises(ValueError,f._window,job,self.plan,9581)
        job = deepcopy(self.job)
        job['cues'][1]['sourcePts'][1] += 1
        self.assertRaises(ValueError,f._window,job,self.plan,9581)

    def test_cover_has_its_own_reader(self):
        poster,_ = f._window(self.job,self.plan,9581)
        reader = Mock(seen=set(),return_value=Mock(mode='RGB',size=(1080,1080)))
        with patch.object(f.game,'Reader',return_value=reader) as factory:
            self.assertRaises(ValueError,f._cover_panel,dict(poster,frame=10))
            factory.assert_not_called()
            f._cover_panel(poster)
            key = ('G1',159684)
            rows, = factory.call_args.args
            self.assertEqual(list(rows),[key])
            self.assertEqual(rows[key]['viewport'],(420,0,1500,1080))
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
        panel[y+50:y+100,x+80+i*400:x+320+i*400] = 205
    stack[332:360,220:860] = 245
    stack[1972:2049,256:752] = 255
    return stack


class Layout(unittest.TestCase):
    def test_two_camera_placements(self):
        body=f.compose120
        src = Mock(mode='RGB',size=(1080,1080))
        with patch.object(body.Image,'new') as canvas,patch.object(body.ImageDraw,'Draw') as draw, \
                patch.object(body.art,'font'):
            pen = draw.return_value
            pen.textbbox.return_value=(0,0,200,40)
            body.panel(src,['a','b'])
            canvas.assert_called_once_with('RGB',(1080,1080),body.art.INK)
            tile = canvas.return_value
            self.assertEqual([a.args[1] for a in tile.paste.call_args_list],[(0,54),(0,594)])
            self.assertEqual([a.args[0] for a in src.crop.call_args_list],[
                (0,27,1080,513),(0,567,1080,1053)])
            tile.resize.assert_called_once_with((984,984),f.Image.Resampling.LANCZOS)
            self.assertEqual(f.CELLS,((0,49,984,443),(0,541,984,443)))

    def test_no_cell_can_be_flat_or_swapped(self):
        stack = dummy_stack()
        cue = dict(id=54,shot='D14',clockFrames=[60])
        stats = f._compare(stack[:1920],stack,cue,False,{})
        self.assertEqual(set(stats),f.METRICS)
        self.assertAlmostEqual(stats['correlation'],1)
        self.assertEqual(stats['error'],0)
        for x,y,w,h in f.CELLS:
            flat = stack.copy()
            flat[f.SQUARE][y:y+h,x:x+w] = 0
            self.assertRaisesRegex(ValueError,'Flat',f._compare,flat[:1920],flat,cue,False,{})
            moved = stack[:1920].copy()
            moved[f.SQUARE][y:y+h,x:x+w] = stack[f.SQUARE][1033-y-h:1033-y,x:x+w]
            self.assertRaises(ValueError,f._compare,moved,stack,cue,False,{})
            damaged = stack[:1920].copy()
            damaged[f.SQUARE][y-37:y-32,x+153:x+158] = 0
            self.assertRaises(ValueError,f._compare,damaged,stack,cue,False,{})

    def test_caption_and_token_controls(self):
        stack = dummy_stack()
        full = stack[:1920].copy()
        for i,shot in [(14,'D4'),(45,'D11'),(53,'D13'),(54,'D14'),(68,'D17')]:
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
        for shot,i in [('G1',1),('G2',26)]:
            c = dict(id=i,shot=shot,sourcePts=[159684])
            full = stack[:1920].copy()
            f._compare(full,stack,c,False,f.compose120.REACTIONS)
            full[333:338,246:251] = 0
            self.assertRaises(ValueError,f._compare,full,stack,c,False,f.compose120.REACTIONS)
        self.assertRaises(ValueError,f._compare,stack[:1920],stack,dict(c,clockFrames=[1]),False,{})


class Streams(unittest.TestCase):
    def fake(self,frames,seen):
        job = dict(n=120,frames=3,gameFrames=2,cues=[
            dict(id=1,start=0,count=2,sourcePts=[159684,159700],captionStart=1,captionEnd=2),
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
