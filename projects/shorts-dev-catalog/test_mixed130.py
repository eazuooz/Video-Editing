"""Entirely synthetic. No media files, reservations, inference or disk output."""
import copy
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import mixed130 as m


def fixture():
    # 21 uninterrupted 600 ms takes with two extra native samples apiece.
    job = dict(n=130,plan=m.PLAN,shots=[],cues=[])
    size = 28802
    for i,k in enumerate(m.IDS):
        start = size*i
        end = start+size
        ids = []
        for j in range(3 if i<18 else 2):
            ident = len(job['cues'])+1
            ids.append(ident)
            a = start+9600*j
            job['cues'].append(dict(id=ident,take=k,shot=k,ko='가나다'[j],
                                    start48=a,end48=a+4800))
        job['shots'].append(dict(id=k,shot=k,start48=start,end48=end,cues=ids,
                                 start=(start+799)//800,count=(end+799)//800-(start+799)//800))
    job.update(samples48=end,frames=(end+799)//800)
    return job


class Readback(unittest.TestCase):
    def setUp(self):
        self.job = fixture()
        self.row = dict(m.spans(self.job)[1],audio='h',voiceOverResidual=12.)
        self.summary = dict(scene='m002',expected='',recognized='가 나 다',audio_sha256='h',
                            acousticChecks=dict(sampleRate=24000,duration=self.row['samples']/24000,
                                                endingHeuristicPassed=True))
        self.raw = dict(scene='m002',text='가 나 다',audio_sha256='h',
                        words=[dict(text=t,timestamp=[i/5,(2*i+1)/10]) for i,t in enumerate('가나다')])

    def recognize(self):
        return m.recognition(self.job,self.row,self.summary,self.raw)

    def test_metadata(self):
        proof = dict(n=130,plan=m.PLAN,frames=self.job['frames'],samples48=self.job['samples48'],
                     encoded='h',localReviewOnly=True,humanApproved=False,
                     files={'clean.mp4':'a','captioned.mp4':'b'})
        m.identity(proof,self.job,'h')
        for key,value in dict(n=113,plan='bad',encoded='old',frames=1,samples48=0,files={},
                              humanApproved=True,localReviewOnly=False).items():
            with self.subTest(key),self.assertRaises(ValueError):
                m.identity(dict(proof,**{key:value}),self.job,'h')

    def test_preserve_native_clock(self):
        rows = m.spans(self.job)
        self.assertEqual(sum(r['samples'] for r in rows)*2,self.job['samples48'])
        self.assertNotEqual(self.job['frames']*800,self.job['samples48'])
        self.assertEqual(rows[-1]['endSample']*2,self.job['samples48'])
        self.assertEqual(rows[-1]['cues'],[59,60])
        self.assertEqual(self.row['startSample'],14401)

    def test_bind_exact_assembly(self):
        job = dict(self.job,voice='voice',audit='audit',pcmSha='pcm',gate=dict(listened=True))
        def pin(value):
            return m.digest(m.cut130.encode(value))
        sub = [{'id':1,'text':'가'}]
        meta = dict(n=130,plan=m.PLAN,voice='voice',audit='audit',pcm='pcm',
                    frameCount=job['frames'],clock=pin(job),music=m.sound.MUSIC,
                    localReviewOnly=True,humanApproved=False,subtitles=pin(sub))
        root = m.ROOT/('edition-'+pin(meta)[:20])
        store = {'inputs.json':meta,'timeline.json':job,'listening.json':job['gate'],'subtitles.json':sub}
        with patch.object(m,'canonical',side_effect=lambda p:p),\
             patch.object(m,'read',side_effect=lambda p:store[p.name]):
            m.edition(root,job)
            for name in ['timeline.json','subtitles.json','listening.json']:
                with self.subTest(name),patch.dict(store,{name:{}}),self.assertRaises(ValueError):
                    m.edition(root,job)
            with self.assertRaises(ValueError):
                m.edition(m.ROOT/'edition-00000000000000000000',job)

    def test_missing_or_shifted(self):
        for name,bad in [('end48',28801),('start48',1),('cues',[2,3]),('id','s02')]:
            wrong = copy.deepcopy(self.job)
            wrong['shots'][0][name] = bad
            with self.subTest(name),self.assertRaises(ValueError):
                m.spans(wrong)

    def test_word_edges(self):
        r = self.recognize()
        self.assertEqual(r['holds'],[])
        self.assertEqual([c['id'] for c in r['matches']],[4,5,6])
        self.assertEqual(r['matches'][0]['start48'],28802)
        self.assertEqual(r['matches'][-1]['delta48'],[0,0])

    def test_no_approximate_words(self):
        for change in [dict(score=.799),dict(timestamp=[0,0]),dict(timestamp=[.25,.2]),
                       dict(timestamp=[None,None]),dict(text='카')]:
            with self.subTest(change):
                self.raw['words'][0] = dict(dict(text='가',timestamp=[0,.1]),**change)
                self.assertTrue(self.recognize()['holds'])
                self.assertFalse(self.recognize()['matches'])

    def test_no_splitting_one_word_into_three_cues(self):
        self.raw['words'] = [dict(text='가나다',timestamp=[0,.5])]
        self.assertTrue(self.recognize()['holds'])
        self.assertEqual(self.recognize()['matches'],[])

    def test_blind_input(self):
        script,config = m.mix103.blind(Path('example'),range(1,22))
        self.assertEqual([s['lines'] for s in script['scenes']],[['']]*21)
        self.assertEqual(config['tts']['filenameStem'],'mix')
        for key,bad in [('expected','가'),('scene','m003'),('audio_sha256','h1')]:
            with self.subTest(key),self.assertRaises(ValueError):
                m.recognition(self.job,self.row,dict(self.summary,**{key:bad}),self.raw)

    def test_flags_do_not_change_words(self):
        self.summary['acousticChecks']['endingHeuristicPassed'] = False
        self.row['voiceOverResidual'] = -1
        r = self.recognize()
        self.assertEqual(r['holds'],['tail','voiceBelowResidual'])
        self.assertEqual(len(r['matches']),3)

    def test_report_uses_line_numbers_and_physical_joins(self):
        records = [dict(r,audio='h',voiceOverResidual=10.) for r in m.spans(self.job)]
        files = {}
        summaries = []
        for r in records:
            scene = r['scene']
            s = self.raw['words'][:len(r['cues'])]
            text = ' '.join(w['text'] for w in s)
            files[scene+'.json'] = dict(self.raw,scene=scene,text=text,words=s)
            summaries.append(dict(self.summary,scene=scene,recognized=text))
        files['mix.asr-review.json'] = dict(scenes=summaries,sceneCount=21,complete=True)
        job = dict(self.job,voice='voice',audit='audit')
        meta = dict(manifest='m',runner='r',model='k',decoded='d')
        stats = dict(review=[],joins=[dict(flag=True,before='s20',after='s21')])
        with patch.object(m,'canonical',side_effect=lambda p:p),patch.object(m,'sha',return_value='h'),\
             patch.object(m,'read',side_effect=lambda p:files[p.name]):
            def audit():
                return m.report(Path('mock'),job,meta,{},records,stats)
            result = audit()
            self.assertEqual(result['mapped'],m.LINES)
            self.assertEqual(result['listenAgain'],[57,58,59,60])
            self.assertFalse(result['humanListening'] or result['accepted'])
            files['m001.json']['words'] = []
            result = audit()
            self.assertFalse(result['allBoundaries'])
            self.assertEqual(result['listenAgain'],[1,2,3,57,58,59,60])
            files['mix.asr-review.json']['complete'] = False
            with self.assertRaises(ValueError):
                audit()

    def test_guard_protects_foreign_lease(self):
        guard = MagicMock()
        lease = dict(token='foreign',phase='asr')
        with patch.object(m.blind.voice,'scope'),patch.object(m,'read',return_value=lease),\
             patch.object(m.subprocess,'run') as command:
            with self.assertRaises(ValueError):
                m.ownership(guard,'own')
            command.assert_not_called()

    def test_21_take_levels_and_20_transitions(self):
        rng = np.random.default_rng(9)
        wave = rng.integers(-4000,4000,self.job['samples48'],dtype='<i2')
        mixed = wave.copy()
        mixed[:28802] //= 2
        rows,stats = m.measure(self.job,wave.tobytes(),m.for_asr(mixed.tobytes()))
        self.assertEqual(len(rows),21)
        self.assertEqual(len(stats['joins']),20)
        self.assertEqual([j['cue'] for j in stats['joins'] if j['flag']],[4])
        self.assertEqual(stats['joins'][0]['sample48'],28802)
        self.assertEqual(len(stats['downmix']),21)
        with self.assertRaises(ValueError):
            m.measure(self.job,wave.tobytes(),m.for_asr((-mixed).tobytes()))

    def test_packet_tail(self):
        media = MagicMock()
        rate = Fraction(1,48000)
        media.streams.audio = [SimpleNamespace(codec_context=SimpleNamespace(name='aac',sample_rate=48000),
                              layout=SimpleNamespace(channels=[0,1]),duration=1800,time_base=rate)]
        def block(pos):
            return SimpleNamespace(pts=pos,time_base=rate,samples=1024,
                                   to_ndarray=lambda: np.full((2,1024),.1))
        with patch.object(m.av,'open') as op:
            op.return_value.__enter__.return_value = media
            media.decode.return_value = [block(0),block(1024)]
            data,count = m.decode('dummy',1800)
            self.assertEqual((len(data),count),(1800,2048))
            for packets in ([block(0)],[block(0),block(1025)],[block(0),block(1024),block(2048)]):
                media.decode.return_value = packets
                with self.assertRaises(ValueError):
                    m.decode('dummy',1800)

    def test_recheck_does_not_reserve_or_write(self):
        paths = [MagicMock() for _ in range(5)]
        target = MagicMock()
        with patch.object(m,'locations',return_value=paths),patch.object(m,'canonical',return_value=target),\
             patch.object(m,'reserve') as reserve,patch.object(m,'save') as save,\
             patch.object(m,'process',return_value=dict(listenAgain=[4],mapped=[],allBoundaries=False)) as p,\
             patch.object(m,'sha',return_value='h'),patch('builtins.print'):
            target.is_file.return_value = False
            with self.assertRaises(ValueError):
                m.run('key')
            target.is_file.return_value = True
            self.assertEqual(m.run('key',True),3)
            p.assert_called_once_with('key',paths)
            reserve.assert_not_called()
            save.assert_not_called()

    def test_block_partial_job_before_resources(self):
        paths = [MagicMock() for _ in range(5)]
        with patch.object(m,'locations',return_value=paths),patch.object(m,'canonical') as checked,\
             patch.object(m,'reserve') as reserve:
            checked.return_value.is_file.return_value = False
            paths[3].exists.return_value = True
            with self.assertRaises(ValueError):
                m.run('key',True)
            reserve.assert_not_called()


if __name__=='__main__':
    unittest.main()
