"""In-memory checks only. Synthetic cue lengths are not a listening result."""
from copy import deepcopy
from pathlib import Path
import unittest

import numpy as np

import catalog_edit as cut
import cue106
import edit106 as edit
import film106
import match106
import pickup106
from test_cue106 import fixture


class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args=fixture()
        cls.plan=args[0]
        cls.job,cls.poses=cue106.build(*args)
        cls.lines=cls.plan['lines']
        cls.subs=cut.segments(cls.lines,cls.job,edit.SHORT)

    def test_question_and_caption(self):
        self.assertEqual(set(edit.QUESTIONS),{l['shot'] for l in self.lines})
        self.assertEqual(' '.join(edit.TITLE),self.plan['title'])
        self.assertEqual([s['ko'] for s in self.subs],[l['ko'] for l in self.lines])
        for l in self.lines:
            parts,z,w=cut.subtitle_lines(l['ko'],edit.BREAKS.get(l['id']))
            self.assertEqual(' '.join(parts),l['ko'])
            self.assertGreaterEqual(z,44)
            self.assertLessEqual(w,419)
        for i in (2,3,19,35,36,47,58,62):
            with self.subTest(id=i):
                tile=edit.label(self.job['cues'][i-1],self.subs[i-1])
                self.assertEqual(tile.size,(1080,2160))
                self.assertIsNone(tile.crop((0,396,1080,1380)).getbbox())
                for a,b in ((70,190),(190,290),(302,391),(1920,2160)):
                    x,_,u,_=tile.crop((0,a,1080,b)).getbbox()
                    self.assertLessEqual(abs((x+u)/2-540),8)
                clean=tile.crop((0,0,1080,1920))
                cc=cut.captioned(tile)
                self.assertIsNone(clean.crop((0,1480,1080,1720)).getbbox())
                self.assertEqual(cc.crop((0,1480,1080,1720)).tobytes(),tile.crop((0,1920,1080,2160)).tobytes())

    def test_translation_and_reading_time(self):
        patch=match106.read(match106.AUDITION)['lines']
        updated=pickup106.proposal(self.plan,patch)['lines']
        self.assertEqual(set(edit.SHORT),{s['en'] for s in self.lines+updated})
        revised=cut.segments(updated,self.job,edit.SHORT)
        self.assertEqual(len(revised),62)
        self.assertEqual([s['ko'] for s in revised],[s['ko'] for s in updated])
        for s,line in zip(revised,updated,strict=True):
            self.assertIn(s['en'],(line['en'],edit.SHORT[line['en']]))
        self.assertEqual(cut.english_report(revised,updated)['holds'],[s['id'] for s in revised
             if len(s['en'])>36 or len(s['en'])*60>18*(s['end']-s['start'])])
        for l,s in zip(self.lines,self.subs,strict=True):
            n=s['end']-s['start']
            val=l['en'] if len(l['en'])<=36 and len(l['en'])*60<=18*n else edit.SHORT[l['en']]
            self.assertEqual(s['en'],val)
        report=cut.english_report(self.subs,self.lines)
        self.assertEqual(report['holds'],[s['id'] for s in self.subs
             if len(s['en'])>36 or len(s['en'])*60>18*(s['end']-s['start'])])
        for lang in ('ko','en'):
            srt=cut.sidecar(self.subs,lang)
            self.assertEqual(srt.count(' --> '),62)
            self.assertIn(self.subs[-1][lang]+'\n',srt)
        for field in ('ko','en'):
            lines=deepcopy(self.lines)
            lines[1][field]=''
            with self.assertRaises(ValueError):cut.segments(lines,self.job,edit.SHORT)
        for k,v in [('shot','D9'),('start',77),('count',0),('id',61)]:
            j=deepcopy(self.job)
            j['cues'][0][k]=v
            with self.assertRaises(ValueError):cut.segments(self.lines,j,edit.SHORT)

    def test_motion_samples(self):
        film106.check_clock(self.job,self.poses)
        points=edit.samples(self.job['cues'])
        self.assertEqual(points,sorted(points))
        self.assertEqual(len(set(n for _,n in points)),len(points))
        area=0
        for c in self.job['cues']:
            visible={n-c['start'] for i,n in points if i==c['id']}
            self.assertEqual((min(visible),max(visible)),(0,c['count']-1))
            if 'sourcePts' in c:
                self.assertEqual(len(visible),c['count'])
                area+=len(visible)
            else:
                for shot,j,index in c['views']:
                    pose=self.poses[index]
                    self.assertEqual((pose['id'],pose['tick'],pose['lastTick']),(c['id'],j,c['count']-1))
        self.assertEqual(area,762)

    def test_both_video_streams(self):
        args=cut.encode_args(Path('D:/sample'),Path('D:/sample/master.m4a'))
        self.assertEqual(args.count('-bsf:v'),2)
        self.assertEqual(args.count('1:a:0'),2)
        self.assertEqual(args.count('copy'),2)
        graph=args[args.index('-filter_complex')+1]
        self.assertIn('crop=1080:1920:0:0',graph)
        self.assertIn('overlay=x=0:y=1480',graph)
        self.assertIn('out_color_matrix=bt709',graph)
        self.assertIn('setparams=range=tv',graph)
        self.assertEqual(args[args.index('-framerate')+1],'60')
        for item in ('captioned.mp4','clean.mp4'):
            self.assertIn(str(Path('D:/sample')/item),args)

    def test_whole_samples(self):
        target=np.zeros(self.job['frames']*400,dtype=np.float32)
        end=0
        for c in self.job['cues']:
            x=np.full(c['samples'],.14,dtype=np.float32)
            row=cut.place_take(target,c,x)
            self.assertEqual(row['startSample'],400*(c['start']+c['lead']))
            self.assertEqual(row['endSample']-row['startSample'],len(x))
            self.assertGreaterEqual(row['startSample'],end)
            self.assertEqual(np.count_nonzero(target[end:row['startSample']]),0)
            end=row['endSample']
        self.assertEqual(np.count_nonzero(target),sum(c['samples'] for c in self.job['cues']))
        with self.assertRaises(ValueError):
            cut.place_take(target,c,x[:-1])
