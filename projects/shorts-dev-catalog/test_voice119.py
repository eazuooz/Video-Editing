"""TABS narration contract. Text inputs and mocks only. No model, media, worker or writes."""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import voice119 as v


class WholeShots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = v.read(v.b.PLAN)
        profile = dict(profile=v.base.PROFILE,driver=v.base.DRIVER)
        with (patch.object(v.b,'voice_profile',return_value=dict(id='voxcpm2-yamyam-v1',
                  sampleRate=48000,**profile)),patch.object(v.base,'channel',return_value=profile)):
            cls.doc = v.inspect(119)

    def test_locked_korean_order_and_ending(self):
        doc = self.doc
        self.assertEqual(doc['adapter'],v.sha(v.DRIVER))
        self.assertEqual(doc['bindingSha'],v.sha(v.Path(v.b.__file__)))
        self.assertEqual(doc['shared'],v.sha(v.Path(v.shared.__file__)))
        self.assertEqual({119:('bind119',67,18)},v.LOCKS)
        native = v.b.HOME/('vox-'+v.digest(doc)[:16])/'native'
        jobs = v.jobs(doc,native)
        self.assertEqual(len(jobs),18)
        self.assertEqual([c for s in doc['scenes'] for c in s['cues']],self.plan['lines'])
        for i,(key,text,path) in enumerate(jobs,1):
            self.assertEqual((key,path),(f's{i:02}',native/f's{i:02}.wav'))
            shot = doc['scenes'][i-1]['shot']
            self.assertEqual(text,' '.join(c['ko'] for c in self.plan['lines'] if c['shot']==shot))
        self.assertEqual(jobs[-1][1],'쓰러진 병사들, 다리 방향이 다르죠?')
        self.assertEqual([r['en'] for r in doc['scenes'][-1]['cues']],['See the legs?','Different directions.'])

    def test_scope_metadata_and_markers(self):
        for n in (117,118,120,119.0,'119',True):
            with self.assertRaises(ValueError):
                v.binding(n)
        for key in ('planSha','pilotSha','trial','story'):
            with self.assertRaises(ValueError):
                v.validate(dict(self.doc,**{key:'0'*64}),self.plan)
        for field in ('ko','en','shot','tick'):
            bad = deepcopy(self.doc)
            bad['scenes'][1]['cues'][0][field] = 'edited'
            with self.assertRaises(ValueError):
                v.validate(bad,self.plan)
        changed = dict(self.plan,publicUseConfirmed=True)
        with self.assertRaises(ValueError):
            v.validate(dict(self.doc,planSha=v.b.signature(changed)),changed)

    def test_reject_wrong_destination_or_missing_take(self):
        bad = deepcopy(self.doc)
        bad['scenes'][0]['id'] = '../s00'
        with self.assertRaises(ValueError):
            v.jobs(bad,v.destination(bad)/'native')
        bad['scenes'].pop()
        with self.assertRaises(ValueError):
            v.jobs(bad,v.destination(bad)/'native')
        with self.assertRaises(ValueError):
            v.jobs(self.doc,v.D/'audio/118/native')

    def test_stale_key_and_duplicate_start_blocked_before_verification(self):
        with patch.object(v,'verify') as verify,patch.object(v,'guard') as guard:
            with self.assertRaises(ValueError):
                v.once('stale',self.doc)
            with patch.object(v.Path,'exists',return_value=True),self.assertRaises(ValueError):
                v.once(v.digest(self.doc),self.doc)
            with (patch.object(v.Path,'exists',return_value=False),
                  patch.object(v.Path,'glob',return_value=iter([v.P/'voice-settings/119-vox-existing.json'])),
                  self.assertRaises(ValueError)):
                v.once(v.digest(self.doc),self.doc)
            verify.assert_not_called()
            guard.assert_not_called()

    def test_no_overwrite_or_restage(self):
        fake = SimpleNamespace(CONFIG=v.read(v.VOX/'voice.json'),__file__=v.VOX/'channel_voice.py')
        with (patch.object(v,'inspect',return_value=self.doc),patch.object(v.shared,'stage') as write,
              patch.object(v,'read',side_effect=lambda p:self.doc if p.name=='request.json' else fake.CONFIG),
              patch.object(v.Path,'exists',return_value=True)):
            with self.assertRaises(ValueError):
                v.stage(self.doc,v.destination(self.doc),fake,[])
            write.assert_not_called()


if __name__=='__main__':
    unittest.main()
