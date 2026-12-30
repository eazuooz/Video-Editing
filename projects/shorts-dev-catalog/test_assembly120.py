"""Input and preview selection tests. Text evidence and synthetic takes only."""
from copy import deepcopy
from unittest.mock import patch
import unittest

import assembly120 as a
from test_clock120 import simulated, fake_record, clock


def sample_meta(job):
    programs = dict(a.PINS)
    programs.update({'assembly120.py':'a'*64, 'voice_cut120.py':'c'*64,
                     a.sound.RECEIPT:job['gate']['listen']})
    return dict(n=120,plan=job['plan'],clock=a.digest(a.encode(job)),programs=programs,
                voice=job['voice'],audit=job['audit'],pcm=job['pcmSha'],frameCount=job['frames'],
                music=a.sound.MUSIC,native=a.view.NATIVE,localReviewOnly=True,humanApproved=False)


class TetrisAssembly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        selection = simulated(clock.takes_plan())
        with fake_record(selection):
            cls.job,cls.rows,cls.pcm = clock.build(selection)
        cls.samples = a.Assembly().samples(cls.job)

    def test_sources_and_unissued_inputs(self):
        a._sources()
        self.assertEqual(set(a.PROGRAMS)-set(a.PINS),
                         {'assembly120.py','voice_cut120.py',a.sound.RECEIPT})
        with patch.object(a.Path,'glob',return_value=iter(())):
            with self.assertRaisesRegex(ValueError,'one issued'):
                a.issued()
            with self.assertRaisesRegex(ValueError,'one issued'):
                getattr(a,'CLOCK')
        with patch.object(a,'_sources'),patch.object(a.Path,'is_file',return_value=False):
            with self.assertRaisesRegex(ValueError,'Missing selected'):
                a._programs()

    def test_clock_and_selected_hash_are_both_required(self):
        job = deepcopy(self.job)
        meta = sample_meta(job)
        pin = a.digest(a.encode(meta))
        programs = dict(meta['programs'])
        self.assertEqual(a._binding(meta,job,pin,programs),(pin,meta['clock']))
        for key in ('voice_cut120.py',a.sound.RECEIPT,'clock120.py'):
            with self.assertRaises(ValueError):
                a._binding(meta,job,pin,{**programs,key:'4'*64})
        job['gate']['holds'] = ['unreviewed']
        with self.assertRaises(ValueError):
            a._binding(meta,job,pin,programs)
        changed = sample_meta(job)
        with self.assertRaises(ValueError):
            a._binding(changed,job,a.digest(a.encode(changed)),programs)

    def test_resource_or_wrong_episode_is_blocked_before_reader(self):
        with self.assertRaises(ValueError):
            a.Assembly(119)
        with self.assertRaises(ValueError):
            a._paths('abcd')
        with patch.object(a.game,'Reader',side_effect=AssertionError('reader started')):
            with self.assertRaisesRegex(ValueError,'reservation'):
                with a.Assembly().editor(self.job,self.rows):
                    self.fail()

    def test_words_game_and_labels(self):
        self.assertEqual(self.samples,sorted(set(self.samples)))
        self.assertEqual((self.samples[0],self.samples[-1]),(0,self.job['frames']-1))
        self.assertTrue(a.writer._timing(self.job)<=set(self.samples))
        for c in self.job['cues']:
            self.assertIn(c['start'],self.samples)
            self.assertIn(c['start']+c['count']-1,self.samples)
            for m in c.get('events',()):
                self.assertIn(m['frame']-1,self.samples)
                self.assertIn(m['frame'],self.samples)
                self.assertEqual(clock.motion.resolve(c,m['frame'])[:2],(c['id'],m['tick']))
        for i in (14,45,53,54,68):
            c = self.job['cues'][i-1]
            first,second = c['events']
            self.assertLess(first['frame'],second['frame'])
        self.assertEqual(first['tick'],second['tick'])
        for lang in ('ko','en'):
            before = clock.motion.resolve(c,second['frame']-1,lang)
            after = clock.motion.resolve(c,second['frame'],lang)
            self.assertEqual(before[:2],after[:2])
            self.assertNotEqual(before[2],after[2])
        broken = deepcopy(self.job)
        broken['cues'][-1]['events'].pop()
        with self.assertRaises(ValueError):
            a.Assembly().samples(broken)

    def test_all_five_turns(self):
        for i,n in ((8,1),(34,1),(42,1),(47,2)):
            c = self.job['cues'][i-1]
            before = False
            flips = 0
            for j,t in enumerate(c['clockFrames']):
                at = c['start']+j
                dim = any(p['kind']=='token' and p['tint']==a.score.DIM
                          for p in a.score.scene(i,t,0)['items'])
                if dim!=before:
                    self.assertIn(at-1,self.samples)
                    self.assertIn(at,self.samples)
                    flips += int(dim)
                    before = dim
            self.assertEqual(flips,n)
        with self.assertRaisesRegex(ValueError,'shuffle'):
            list(a._shuffles(dict(id=47,start=10,clockFrames=[0,15,30,60])))

    def test_semantic_transitions_and_hold(self):
        c = self.job['cues'][10]
        return_frame = c['start']+next(j for j,t in enumerate(c['clockFrames']) if t>=30)
        self.assertTrue({return_frame-1,return_frame}<=set(self.samples))
        with self.assertRaisesRegex(ValueError,'Premature'):
            list(a._landmarks(dict(self.job['cues'][38],clockFrames=[0,30])))
        for i in (40,58,60,62,63,64):
            c = self.job['cues'][i-1]
            at = c['anchorFrame']
            self.assertTrue({at-1,at}<=set(self.samples))
            prior = next(r for r in self.job['cues'] if r['start']<=at-1<r['start']+r['count'])
            before = clock.motion.resolve(prior,at-1)
            after = clock.motion.resolve(c,at)
            self.assertEqual(after[:2],(i,c['tick']))
            if i in (40,62,63):
                self.assertEqual(before[:2],(i-1,29 if i==40 else 60))
            if i==64:
                self.assertNotEqual(before[2],after[2])

    def test_captions_keep_measured_edges_and_reject_fast_english(self):
        with self.assertRaisesRegex(ValueError,'Review English'):
            a.captions(self.job)
        # This timing is only a caption fixture. The real inputs cannot be padded.
        job = deepcopy(self.job)
        job['frames'] = 68*150
        for i,c in enumerate(job['cues']):
            c['captionStart'],c['captionEnd'] = i*150,i*150+120
            c['start48'],c['end48'] = c['captionStart']*800,c['captionEnd']*800
        sub,en = a.captions(job)
        self.assertEqual(len(sub),68)
        self.assertEqual(en['holds'],[])
        self.assertEqual(sub[-1]['ko'],job['cues'][-1]['ko'])
        self.assertIn('13',sub[-1]['en'])
        self.assertIn('3.78',sub[54]['en'])
        job['cues'][3]['captionEnd'] += 1
        with self.assertRaisesRegex(ValueError,'word edge'):
            a.captions(job)


if __name__=='__main__':
    unittest.main()
