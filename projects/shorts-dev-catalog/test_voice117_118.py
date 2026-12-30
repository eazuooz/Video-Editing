"""Both narration proposals. Text-only, without a channel model, file writes or leases."""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import voice117_118 as v


class WholeShots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans,cls.records = {},{}
        for n in (117,118):
            b = v.binding(n)
            docs = b.build()
            plan = cls.plans[n] = docs[b.PLAN]
            cls.records[n] = dict(n=n,planSha=b.signature(plan),pilotSha=b.signature(docs[b.PILOT]),
                                  trial=b.signature(docs[b.TRIAL]),story=plan['story'],
                                  scenes=b.paragraphs(plan),channel=dict(id='voxcpm2-yamyam-v1',
                                  sampleRate=48000,profile=v.base.PROFILE,driver=v.base.DRIVER))

    def test_metadata_and_whole_shots(self):
        self.assertEqual(v.shared.LOCKS.keys(),{115,116})
        for n,count,total in [(117,71,19),(118,67,18)]:
            b = v.binding(n)
            record,plan = self.records[n],self.plans[n]
            with (patch.object(v.Path,'is_file',return_value=True),
                  patch.object(b,'inspect_locked',return_value=record),
                  patch.object(v,'read',side_effect=lambda p:plan if p==b.PLAN else v.shared.read(p)),
                  patch.object(v.base,'channel',return_value=dict(profile=v.base.PROFILE,driver=v.base.DRIVER))):
                doc = v.inspect(n)
            self.assertEqual(doc['adapter'],v.sha(v.DRIVER))
            self.assertEqual(doc['bindingSha'],v.sha(v.Path(b.__file__)))
            self.assertEqual(doc['shared'],v.sha(v.Path(v.shared.__file__)))
            self.assertEqual([c['id'] for s in doc['scenes'] for c in s['cues']],list(range(1,count+1)))
            native = b.HOME/('vox-'+v.digest(doc)[:16])/'native'
            jobs = v.jobs(doc,native)
            self.assertEqual(len(jobs),total)
            for i,(key,text,path) in enumerate(jobs,1):
                self.assertEqual((key,path),(f's{i:02}',native/f's{i:02}.wav'))
                shot = doc['scenes'][i-1]['shot']
                self.assertEqual(text,' '.join(c['ko'].strip() for c in plan['lines'] if c['shot']==shot))
        self.assertEqual(self.records[118]['scenes'][8]['text'],'선을 따라가 볼까요? 연에서 점 하나를 놓치면요?')

    def test_scope_and_identity(self):
        for arg in (115,116,119,120,117.0,'118',True):
            with self.assertRaises(ValueError):
                v.binding(arg)
        for n in v.LOCKS:
            doc,plan = self.records[n],self.plans[n]
            v.validate(doc,plan)
            with self.assertRaises(ValueError):
                v.validate(doc,self.plans[235-n])
            for key in ('pilotSha','trial','story'):
                with self.assertRaises(ValueError):
                    v.validate(dict(doc,**{key:'0'*64}),plan)
            for field in ('ko','en','shot','tick'):
                bad = deepcopy(doc)
                bad['scenes'][1]['cues'][0][field] = 'new'
                with self.assertRaises(ValueError):
                    v.validate(bad,plan)
            for fields in [dict(publicUseConfirmed=True),dict(scriptLocked=False),dict(status='draft')]:
                changed = dict(plan,**fields)
                with self.assertRaises(ValueError):
                    v.validate(dict(doc,planSha=v.binding(n).signature(changed)),changed)

    def test_reject_wrong_destination_and_prior_job(self):
        for n,doc in self.records.items():
            bad = deepcopy(doc)
            bad['scenes'][0]['id'] = '../s01'
            with self.assertRaises(ValueError):
                v.jobs(bad,v.destination(bad)/'native')
            with self.assertRaises(ValueError):
                v.jobs(doc,v.binding(235-n).HOME/'native')
            with patch.object(v,'verify') as verify,patch.object(v,'guard') as guard:
                with self.assertRaises(ValueError):
                    v.once('stale',doc)
                with patch.object(v.Path,'exists',return_value=True),self.assertRaises(ValueError):
                    v.once(v.digest(doc),doc)
                verify.assert_not_called()
                guard.assert_not_called()

    def test_stage_never_writes_over_existing_result(self):
        doc = self.records[117]
        path = v.destination(doc)
        fake = SimpleNamespace(CONFIG=v.read(v.VOX/'voice.json'),__file__=v.VOX/'channel_voice.py')
        with (patch.object(v,'inspect',return_value=doc),patch.object(v.shared,'stage') as write,
              patch.object(v,'read',side_effect=lambda p:doc if p.name=='request.json' else fake.CONFIG),
              patch.object(v.Path,'exists',return_value=True)):
            with self.assertRaises(ValueError):
                v.stage(doc,path,fake,[])
            write.assert_not_called()


if __name__=='__main__':
    unittest.main()
