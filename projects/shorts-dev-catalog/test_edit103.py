"""CPU-only phone layout, sidecar, sample placement and paired master checks."""
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import edit103 as e
import layout103 as layout
import test_cue103 as fixture
from series import read


class EditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args = fixture.fixture()
        cls.plan = args[0]
        cls.lines = cls.plan['lines']
        for i,change in read(e.rush103.STUDY)['revisions'].items():
            cls.lines[int(i)-1].update(ko=change['ko'],en=change['en'])
            args[2]['items'][int(i)-1]['expected'] = change['ko']
        cls.job,_ = e.film103.cue.build(*args)
        cls.cues = cls.job['cues']
        with patch.multiple(e,create=True,plan=cls.plan,cues=cls.cues,timeline=cls.job):
            cls.segs = e.split()

    def test_title_and_sections(self):
        self.assertEqual(' '.join(layout.title),self.plan['title'])
        self.assertEqual(set(layout.sections),{l['shot'] for l in self.lines})
        self.assertEqual(len(layout.sections),11)

    def test_all_korean_captions_at_phone_width(self):
        for line in self.lines:
            with self.subTest(i=line['id']):
                parts,z,half = layout.subtitle_lines(line['id'],line['ko'])
                self.assertEqual(' '.join(parts),line['ko'])
                self.assertLessEqual(len(parts),2)
                self.assertGreaterEqual(z*375/1080,15)
                self.assertLessEqual(half,419)
                # One-column phone rendering of the typography only. No game or pilot images.
                canvas = layout.label(line,line)
                self.assertEqual(canvas.size,(1080,2160))
                self.assertIsNone(canvas.crop((0,1480,1080,1920)).getbbox())
                for lo,hi in ((70,195),(195,287),(287,395)):
                    left,top,right,bottom = canvas.crop((0,lo,1080,hi)).getbbox()
                    self.assertLessEqual(abs(left+right-1080),2)
                    self.assertGreater(left,85)
                    self.assertTrue(0<top<bottom<hi-lo)
                l,t,r,b = canvas.crop((0,1920,1080,2160)).getbbox()
                self.assertTrue(96<=l<r<984 and 0<t<b<240)
                phone = layout.captioned(canvas).resize((375,667),Image.Resampling.LANCZOS)
                tile = phone.crop((0,514,375,598)).convert('L')
                l,t,r,b = tile.point(lambda x:255 if x>40 else 0).getbbox()
                self.assertTrue(32<=l<r<=343 and 0<t<b<84)
                self.assertGreaterEqual(b-t,30)
        with self.assertRaises(ValueError):
            layout.subtitle_lines(50,'별'*70)

    def test_exact_ko_en_sidecar_times_and_short_alternatives(self):
        self.assertEqual(len(self.segs),55)
        self.assertEqual(self.segs[53]['end'],self.segs[54]['start'])
        self.assertEqual(self.segs[-1]['end'],self.job['frames'])
        self.assertEqual(e.stamp(3601),'00:01:00,017')
        for lang in ('ko','en'):
            blocks = e.sidecar(self.segs,lang).strip().split('\n\n')
            for i,(s,block) in enumerate(zip(self.segs,blocks,strict=True),1):
                self.assertEqual(block.splitlines(),[str(i),e.stamp(s['start'])+' --> '+e.stamp(s['end']),s[lang]])
        report = e.english_report(self.segs,self.lines)
        self.assertFalse(report['holds'])
        self.assertTrue({'1','2','48','50'}<=report['corrections'].keys())
        for item,line in zip(self.segs,self.lines,strict=True):
            self.assertEqual(item['ko'],line['ko'])
            self.assertLessEqual(len(item['en']),36)
            self.assertLessEqual(len(item['en'])*60,18*(item['end']-item['start']))
        self.assertEqual(self.lines[49]['en'],'Less scattered light reaches us, so the sky looks darker.')

    def test_revised_translation_preserved_and_fast_cue_reported(self):
        new = dict(self.lines[49],en='The scattered light entering the camera is fading away.')
        self.assertEqual(e.written(new,'en',60),new['en'])
        report = e.english_report([dict(id=50,start=60,end=120,en=new['en'])],[new])
        self.assertEqual(report['holds'],[50])
        self.assertEqual(report['corrections'],{})

    def test_split_game_source_does_not_restart_on_55(self):
        c = self.cues[54]
        n = c['start']
        bad = dict(id=55,shot='G3',sourcePts=c['sourcePts'][0],sourceIndex=0)
        with patch.object(e,'gameIndex',{n:bad},create=True),self.assertRaises(AssertionError):
            e.material(c,n)
        wrong = dict(bad,sourceIndex=c['sourceOffset']//2,sourcePts=c['sourcePts'][1]-3000)
        with patch.object(e,'gameIndex',{n:wrong},create=True),self.assertRaises(AssertionError):
            e.material(c,n)

    def test_material_rect_cannot_cover_captions(self):
        base = layout.label(self.lines[0],self.lines[0])
        marker = Image.new('RGB',(984,984),(9,65,119))
        with patch.object(e,'material',return_value=marker):
            image = e.compose(self.cues[0],0,base)
        self.assertEqual(image.crop((48,396,1032,1380)).tobytes(),marker.tobytes())
        self.assertEqual(image.crop((0,1920,1080,2160)).tobytes(),
                         layout.captioned(image).crop((0,1480,1080,1720)).tobytes())
        self.assertIsNone(image.crop((0,1480,1080,1720)).getbbox())


class AudioTests(unittest.TestCase):
    def test_takes_obey_pcm_boundaries_and_constant_gain(self):
        c = dict(id=17,sha256='take',start=2,count=8,lead=1,samples=1441)
        samples = np.sin(np.arange(1441)/8).astype(np.float32)*.17
        target = np.zeros(4000,np.float32)
        rec = e.place_take(target,c,samples)
        self.assertEqual((rec['startSample'],rec['endSample']),(1200,2641))
        self.assertFalse(np.any(target[:1200]))
        self.assertFalse(np.any(target[2641:]))
        np.testing.assert_allclose(target[1200:2641],samples*10**(rec['gain']/20),rtol=.0001)
        for bad in (dict(c,count=2),dict(c,lead=-1),dict(c,samples=1442)):
            with self.assertRaises(ValueError):
                e.place_take(target,bad,samples)
        with self.assertRaises(ValueError):
            e.place_take(target,c,np.zeros(1441))

    def test_one_master_with_background_only_ducking(self):
        filters = e.mix_filters(480000,4.,-16.)
        self.assertIn('[bg][key]sidechaincompress=',filters)
        self.assertIn('[vo][duck]amix=',filters)
        self.assertIn('atrim=end_sample=480000',filters)
        args = e.encode_args(Path('edition'),Path('master.m4a'))
        self.assertEqual(args.count('1:a:0'),2)
        self.assertEqual(args.count('master.m4a'),1)
        self.assertEqual([args[i+1] for i,a in enumerate(args) if a=='-c:a'],['copy','copy'])
        self.assertEqual([args[i+1] for i,a in enumerate(args) if a=='-map'],
                         ['[clean]','1:a:0','[captioned]','1:a:0'])
        self.assertIn('overlay=x=0:y=1480',args[args.index('-filter_complex')+1])

    def test_both_versions_must_match_aac_packets_loudness_and_peak(self):
        levels = dict(input_i='-16.4',input_tp='-1.6')
        signature = 'SHA256='+'a'*64
        audio = {name:dict(packets=signature,levels=levels.copy()) for name in e.VARIANTS}
        e.check_pair(levels,signature,audio)
        for name in e.VARIANTS:
            for key,value in [('input_i','-17.4'),('input_tp','-0.9'),('input_i','-inf')]:
                with patch.dict(audio[name]['levels'],{key:value}),self.assertRaises(ValueError):
                    e.check_pair(levels,signature,audio)
            with patch.dict(audio[name],packets='different'),self.assertRaises(ValueError):
                e.check_pair(levels,signature,audio)
        with self.assertRaises(ValueError):
            e.check_pair(levels,signature,{'clean':audio['clean']})


if __name__=='__main__':
    unittest.main()
