"""No model, recordings, subprocesses, persistent files or GPU lease."""
import os
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np

import voice130 as v


class Tests(unittest.TestCase):
    def setUp(self):
        self.lines = v.read(v.field.STORY)['lines']

    def test_shot_order_and_complete_bilingual_rows(self):
        groups = v.paragraphs(self.lines)
        expected = ['G1',*(f'D{n}' for n in range(1,11)),'G2',*(f'D{n}' for n in range(11,19)),'G3']
        self.assertEqual([s['shot'] for s in groups],expected)
        self.assertEqual([len(s['cues']) for s in groups],[2,*([3]*10),2,*([3]*8),2])
        self.assertEqual([r for s in groups for r in s['cues']],self.lines)
        self.assertEqual([r['id'] for s in groups for r in s['cues']],list(range(1,61)))
        for s in groups:
            self.assertEqual(s['text'],' '.join(r['ko'] for r in s['cues']))
            self.assertTrue(all(r['en'] for r in s['cues']))
            self.assertFalse({'start','end','wordTimes'} & s.keys())

    def test_omission_reordering_and_wrong_shot(self):
        for lines in (self.lines[:-1],self.lines[::-1],self.lines[:1]+self.lines[:-1]):
            with self.assertRaisesRegex(ValueError,'order'):
                v.paragraphs(lines)
        self.lines[2]['shot'] = 'G1'
        with self.assertRaisesRegex(ValueError,'order'):
            v.paragraphs(self.lines)

    def test_pronunciation_and_translation(self):
        for key,value in (('ko','CS2'),('ko','3칸'),('en',' '),('en',self.lines[0]['ko'])):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError,'pronunciation'):
                v.paragraphs([{**self.lines[0],key:value},*self.lines[1:]])

    def test_changed_words_or_missing_lock_cannot_start(self):
        old = v.digest(v.paragraphs(self.lines))
        self.lines[0]['en'] += '!'
        changed = v.paragraphs(self.lines)
        self.assertNotEqual(old,v.digest(changed))
        with patch.object(v,'verify_sources') as verify, patch.object(v,'guard') as guard:
            for request in (None,changed):
                with self.assertRaisesRegex(ValueError,'fingerprint'):
                    v.once(old,request)
            verify.assert_not_called()
            guard.assert_not_called()

    def test_48k_to_24k_exact_duration_phase_no_gain(self):
        pcm = np.rint(9000*np.sin(np.arange(4800)*2*np.pi*450/48000)).astype('<i2')
        out = np.frombuffer(v.for_asr(pcm.tobytes()),'<i2')
        self.assertEqual(len(out)*2,len(pcm))
        self.assertLess(np.max(np.abs(out[20:-20]-pcm[::2][20:-20])),16)
        for x in ([0,0],[1],[1,-32768],[32767,0],[]):
            with self.assertRaisesRegex(ValueError,'native'):
                v.for_asr(np.array(x,dtype='<i2').tobytes())

    def test_foreign_lease_or_reused_pid(self):
        g = SimpleNamespace(LEASE='lease',alive=Mock(return_value=False))
        record = dict(project=v.P.name,state='tts_running',token='mine',coordinator=dict(pid=os.getpid(),createTime=1))
        with patch.object(v,'read',return_value=record):
            for token in ('other','mine'):
                with self.assertRaisesRegex(ValueError,'ownership'):
                    v.check_active(g,None,token)
            g.alive.assert_called_once()

    def test_channel_and_real_metadata_without_reserving(self):
        with patch.object(v,'guard') as guard:
            v.field.inputs()
            self.assertEqual(v.channel()['profile'],v.PROFILE)
            self.assertEqual(v.sha(v.RAW),v.read(v.field.STORY)['pilot'])
            guard.assert_not_called()


if __name__=='__main__':
    unittest.main()
