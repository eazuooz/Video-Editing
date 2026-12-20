"""Numerical and metadata-only checks. No captures, media decoding or file writes."""
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np

import verify103 as v
from test_cue103 import fixture


class Masters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args = fixture()
        cls.plan,cls.limits = args[0],args[-1]
        cls.job,cls.rows = v.cue.build(*args)
        cls.cues = cls.job['cues']
        flight = v.e.rush103.layout(cls.plan,cls.job,cls.limits)
        cls.flight = {r['frame']:r for r in flight}

    def test_exact_clock(self):
        f = SimpleNamespace(pts=13000, time_base=Fraction(1, 60000),
                            format=SimpleNamespace(name='yuv420p'), height=1920, width=1080)
        v.check_clock(f, 13)
        for k, value in (('pts', 12999), ('pts', None), ('height', 1080), ('width', 1920),
                         ('format', SimpleNamespace(name='yuv444p'))):
            bad = SimpleNamespace(**{**vars(f), k: value})
            self.assertRaises(ValueError, v.check_clock, bad, 13)
        self.assertRaises(ValueError, v.check_clock, f, 12)

    def test_only_runtime_pins_can_bind_master_and_review(self):
        # All names, hashes and records here are synthetic, with no disk I/O.
        src = {f'{k}103.py':k for k in ('edit','guide','score')}
        pins = dict(n=103,sources=src,plan='plan',voice='voice',timing='clock',voiceGate='gate')
        doc = dict(plan='plan',source='edit',annotation='guide',simulation='score',dest='local',
                   frames=1,approved=False,aac='aac',masterPackets='packet',audio={},inputs='inputs',
                   files={name:name for name in v.ENCODED})
        review = dict(preview='preview',levels='levels',inputs='inputs',holds=[])
        sub = [dict(id=1,start=0,end=1,ko='하늘',en='Sky')]
        obj = {'encoded.json':doc,'inputs.json':pins,'103-voice-gate.json':dict(timingPath='clock'),
               'preview-check.json':review,'subtitles.json':sub,'english.json':dict(holds=[])}
        sig = {'103-voice-gate.json':'gate','103.json':'plan','inputs.json':'inputs',
               'preview.json':'preview','levels.json':'levels'}
        config = dict(qa=Path('audit'),dest=Path('local'),pins=pins,h='plan',
                      timeline=dict(frames=1,voice='voice'),plan=dict(n=103,status='locked',lines=[]),
                      source_pins=lambda:src,unchanged=lambda:None,preview_check=lambda:None,
                      verify_mix=lambda:dict(final={},aac='aac'),check_pair=lambda *args:None,
                      split=lambda:sub,english_report=lambda *args:dict(holds=[]))
        with (patch.multiple(v.e,create=True,**config),
              patch.object(v,'sha',side_effect=lambda path:sig.get(path.name,path.name)),
              patch.object(v,'read',side_effect=lambda path:obj[path.name]),
              patch.object(Path,'read_text',autospec=True,side_effect=lambda p,*a:v.e.sidecar(sub,p.stem))):
            self.assertIs(v.validate_encoded(),doc)
            for data,key,bad in [(doc,'plan','stale'),(doc,'simulation','old'),(doc,'approved',True),
                                 (doc,'aac','stale'),(doc['files'],'clean.mp4','bad'),
                                 (pins,'voice','old'),(pins,'timing','old'),(pins,'voiceGate','old'),
                                 (review,'holds',[3]),(review,'levels','other')]:
                with self.subTest(key=key),patch.dict(data,{key:bad}),self.assertRaises(ValueError):
                    v.validate_encoded()

    def test_two_language_boundaries(self):
        subs = [dict(id=1, start=0, end=1, ko='왼쪽', en='Left'),
                dict(id=2, start=1, end=60, ko='오른쪽', en='Right')]
        for lang in ('ko', 'en'):
            a, b = [row[lang] for row in subs]
            text = (f'1\n00:00:00,000 --> 00:00:00,017\n{a}\n\n'
                    f'2\n00:00:00,017 --> 00:00:01,000\n{b}\n')
            self.assertEqual(v.check_srt(text, subs, lang), 60)
            for bad in (text.replace('017', '016'), text.replace(a, b), text.split('\n\n')[0]):
                self.assertRaises(ValueError, v.check_srt, bad, subs, lang)

    def test_titles_and_attributions(self):
        # The fixture supplies the three silent windows without locking narration.
        cuts = {k:dict(g,publicApproval=False) for k,g in self.plan['gameShots'].items()}
        plan = dict(self.plan,contactStudy=v.cue.lock.STUDY_SHA,gameShots=cuts)
        ref,game,terms = v.credits(plan)
        for lang in ('ko','en'):
            name = 'description.'+lang+'.txt'
            path = v.v3/'output/01'/name
            self.assertEqual(v.sha(path), v.read(v.prev/'delivery.json')['01']['files'][name])
            template = path.read_text('utf-8-sig')
            title,desc = v.metadata_text(lang,template,plan,ref,game,terms)
            self.assertTrue(len(title) <= 100 and title.count('#') == 5)
            self.assertIn('jungletek · '+game['title']+'\n'+game['url']+'\n'+game['license'],desc)
            self.assertIn(ref['url'],desc)
            self.assertIn(terms,desc)
            self.assertTrue(desc.endswith(v.MUSIC_URL))
            self.assertNotIn('Dan Allen Gaming',desc)
            for url in plan['docs']:
                self.assertEqual(desc.count(url),1)
            self.assertRaises(ValueError,v.metadata_text,lang,template+'extra',plan,ref,game,terms)
            for k,bad in [('author','other'),('license',None),('publicUseConfirmed',True)]:
                self.assertRaises(ValueError,v.metadata_text,lang,template,plan,ref,dict(game,**{k:bad}),terms)
        with patch.dict(cuts['G3'],sourceAudio=True),self.assertRaises(ValueError):
            v.credits(plan)

    def test_315_flight_exposures_and_game_only_cover(self):
        counts = dict.fromkeys(v.cue.GAMES,0)
        marks = counts.copy()
        seen = set()
        for row in self.flight.values():
            i,name = row['id'],row['shot']
            cut = self.limits['shots'][name]
            c = self.cues[i-1]
            local = row['frame']-c['start']
            centres,targets,marked = v.game_match(row,c,local,cut,counts[name])
            self.assertEqual(centres[0],(756,144))
            self.assertLess(targets[0][-1],targets[1][-1])
            counts[name] += 1
            marks[name] += marked
            seen.add(row['sourcePts'])
        self.assertEqual(counts,v.cue.TOTALS)
        self.assertEqual(len(seen),315)
        self.assertEqual(marks,{'G1':0,'G2':180,'G3':216})
        idx,row,sub,centres,_ = v.cover_row(self.cues,self.flight,cut)
        self.assertEqual((row['shot'],row['sourcePts'],idx),('G3',21870000,self.job['frames']-120))
        self.assertIn(sub['id'],(54,55))
        self.assertEqual(centres,[(756,144),(756,660)])
        with patch.dict(row,shot='D8'),self.assertRaises(ValueError):
            v.cover_row(self.cues,self.flight,cut)

    def test_split_cannot_rewind_flight(self):
        cut = self.limits['shots']['G3']
        c = self.cues[-1]
        row = self.flight[c['start']]
        off = self.cues[-2]['count']
        _,_,marked = v.game_match(row,c,0,cut,off)
        self.assertEqual(marked,off < 216)
        for k,bad in [('sourceOffset',0),('sourceOffset',off-1),('id',53),('scale','1/1000'),
                      ('views',[]),('count',c['count']+1)]:
            self.assertRaises(ValueError,v.game_match,row,dict(c,**{k:bad}),0,cut,off)
        self.assertRaises(ValueError,v.game_match,dict(row,sourceIndex=0),c,0,cut,off)
        self.assertRaises(ValueError,v.game_match,dict(row,sourcePts=cut['pts'][0]),c,0,cut,off)
        self.assertRaises(ValueError,v.game_match,row,c,0,dict(cut,viewport=[0,0,720,720]),off)

    def test_ring_diamond_and_apertures(self):
        centres = [(36,36),(36,114)]
        pixels = np.zeros((150,72,3),np.uint8)
        pixels[113:116,35:38] = [31,58,125]
        targets = [[0,0,0],[31,58,125]]
        v.check_marks(pixels,centres,False)
        self.assertRaises(ValueError,v.check_marks,pixels,centres,True)
        pixels[15:20,31:41] = [245,244,241]
        pixels[90:96,30:42] = [255,207,82]
        v.check_marks(pixels,centres,True)
        self.assertRaises(ValueError,v.check_marks,pixels,centres,False)
        self.assertEqual(v.sample_colours(pixels,centres,targets,25),(targets,0))
        self.assertRaises(ValueError,v.sample_colours,pixels,centres,targets[::-1],25)

    def test_sky_trace_all_states_and_panel_mismatch(self):
        records = []
        self.assertEqual(len(self.rows),1971)
        for idx,r in enumerate(self.rows):
            for x,y,value in v.film103.probes(r):
                cells = [idx,r['id'],r['view'],r['tick'],y//540,x,y,*value,*value,0]
                records.append(dict(zip(v.film103.HEADER,map(str,cells),strict=True)))
        groups = v.trace_rows(records,self.rows)
        self.assertGreater(len(records),len(self.rows))
        self.assertEqual({row['view'] for row in self.rows if v.near_limb(row)}, {7})
        for state,checks in zip(self.rows,groups,strict=True):
            centres = v.locations(state,checks)
            self.assertEqual(centres[0],(492,191))
            self.assertTrue(any(y>=552 for x,y in centres))
            self.assertTrue(all(9<=x<=974 and 9<=y<=974 for x,y in centres))
            if state['view'] == 4:
                self.assertEqual(centres[len(checks)-1],(787,635))
            if state['view'] == 6:
                self.assertIn((492,683),centres)
                self.assertEqual(centres[-1][1]-centres[-2][1],492)
        for key,val in [('frame','1'),('panel','1'),('view','4'),('tick','29'),('expectedG','7')]:
            with patch.dict(records[0],{key:val}),self.assertRaises(ValueError):
                v.trace_rows(records,self.rows)
        self.assertRaises(ValueError,v.trace_rows,records[:1],self.rows[:1])
        self.assertRaises(ValueError,v.trace_rows,records[:3],self.rows[:1])
        self.assertRaises(ValueError,v.projection,1,1080)

    def test_fixed_sky_swatches_tangent_and_exit(self):
        samples = {i:v.report_state(v.score103.pose(i,t)) for i,t in v.TICKS.items()}
        self.assertEqual(len(samples),51)
        self.assertEqual({i for i,t in v.TICKS.items() if t==30},v.cue.HOLDS)
        v.check_passages(samples.__getitem__)
        for i,k,bad in [(20,'gasKmB',0),(31,'rgb',[0,0,0]),(38,'marks',['ground']),
                        (43,'rgbA',[115,163,207]),(49,'gasKmA',11.1)]:
            with patch.dict(samples[i],{k:bad}),self.assertRaises(ValueError):
                v.check_passages(samples.__getitem__)
        for i,t in v.EVENTS:
            row = v.report_state(v.score103.pose(i,t))
            v.check_event(row)
            self.assertRaises(ValueError,v.check_event,dict(row,gasKmA=-1,shown=-1))

    def test_per_take_alignment_and_silence(self):
        voice = np.sin(np.arange(2400)/4.).astype(np.float32)
        takes = [dict(id=1,startSample=0,endSample=1000,samples=1000),
                 dict(id=2,startSample=1400,endSample=2400,samples=1000)]
        mixed = voice*.25+np.cos(np.arange(2400)/10)*.01
        checked = v.compare_speech(mixed,voice,takes)
        self.assertEqual(len(checked),2)
        self.assertTrue(all(d['correlation']>.99 for d in checked))
        for wrong in (np.zeros_like(voice),np.roll(voice,12),voice[:-1]):
            self.assertRaises(ValueError,v.compare_speech,wrong,voice,takes)
        with patch.dict(takes[-1],startSample=900,endSample=1900),self.assertRaises(ValueError):
            v.compare_speech(mixed,voice,takes)

    def test_colour_and_pane_comparisons(self):
        # Tiny integer arrays exercise the same luma, RGB and correlation arithmetic.
        ref = np.arange(64*64*3, dtype=np.int16).reshape(64, 64, 3) % 256
        image = ref.astype(np.uint8)
        patches = v.patch_errors(image, ref, ref, [(32, 32), (9, 9)])
        self.assertEqual(patches, [(0., 0., 0.)]*2)
        self.assertRaises(ValueError, v.patch_errors, image, ref, ref, [(8, 9)])
        raw, luma, native = v.patch_errors(image, ref-5, ref-2, [(32, 32)])[0]
        self.assertEqual((raw, native), (5., 2.))
        self.assertAlmostEqual(luma, 5.)
        box = 0, 0, 64, 64
        err, corr = v.compare_view(image, ref, box)
        self.assertEqual(err, 0.)
        self.assertAlmostEqual(corr, 1.)
        self.assertLess(v.compare_view(255-image, ref, box)[1], 0)
        self.assertRaises(ValueError, v.compare_view, np.zeros_like(image), ref, box)
        self.assertRaises(ValueError, v.compare_view, image, ref, (20, 20, 64, 64))
        v.check_ink(image,ref)
        altered = image.copy()
        altered[0:5,0:4] = 255-altered[0:5,0:4]
        self.assertRaises(ValueError,v.check_ink,altered,ref)

    def test_missing_caption_wrong_text_or_clean_residue(self):
        blank = np.zeros((80, 160, 3), np.uint8)
        card = blank.copy()
        card[15:65, 35:125] = 250
        changed = card.copy()
        changed[26:55, 65:95] = 5
        stroke = card.copy()
        stroke[26:36, 66:72] = 5
        self.assertEqual(v.check_tile(blank, blank, False), 0)
        self.assertEqual(v.check_tile(card, card, True), 0)
        for actual, expected, shown in ((card, blank, False), (blank, card, True),
                                        (changed, card, True), (stroke, card, True)):
            self.assertRaises(ValueError, v.check_tile, actual, expected, shown)

    def test_audio_guard_synthetic_metadata(self):
        p = SimpleNamespace(pts=0, time_base=Fraction(1, 48000), samples=1024,
                            to_ndarray=lambda: np.zeros((2, 1024), dtype=np.float32))
        q = SimpleNamespace(**{**vars(p), 'pts': 1024})
        stream = SimpleNamespace(codec_context=SimpleNamespace(name='aac', sample_rate=48000),
                                 layout=SimpleNamespace(channels=[1, 2]), duration=1600,
                                 time_base=Fraction(1, 48000))
        with patch.object(v.av, 'open') as opened:
            media = opened.return_value.__enter__.return_value
            media.streams.audio = [stream]
            media.decode.return_value = [p, q]
            self.assertEqual(v.compare_audio('synthetic', 2)['decodedSamples'], 2048)
            self.assertRaises(ValueError, v.compare_audio, 'synthetic', 3)
            q.pts += 1
            self.assertRaises(ValueError, v.compare_audio, 'synthetic', 2)


if __name__ == '__main__':
    unittest.main()
