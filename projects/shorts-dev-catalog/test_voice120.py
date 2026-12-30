"""Catalog #120 metadata and worker boundaries, no audio, lease or GPU."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import voice120 as v


class TokenVoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = v.b
        docs = b.build()
        cls.plan = docs[b.PLAN]
        cls.record = dict(n=120,planSha=b.signature(cls.plan),pilotSha=b.signature(docs[b.PILOT]),
                          trial=b.signature(docs[b.TRIAL]),story=b.tokens.DRAFT,
                          channel=b.voice_profile(),scenes=b.paragraphs(cls.plan))

    def test_whole_shots(self):
        with patch.object(v.b,'inspect_locked',return_value=self.record), patch.object(v,'read',return_value=self.plan):
            doc = v.inspect()
        self.assertNotIn(120,v.shared.LOCKS)
        self.assertEqual(doc['channel']['profile'],self.record['channel']['profile'])
        native = v.b.HOME/'mock/native'
        jobs = v.jobs(doc,native)
        self.assertEqual(len(jobs),19)
        self.assertEqual([x for s in doc['scenes'] for x in s['cues']],self.plan['lines'])
        for j,(name,text,path) in enumerate(jobs,1):
            self.assertEqual(name,f's{j:02}')
            self.assertEqual(path,native/(name+'.wav'))
            shot = doc['scenes'][j-1]['shot']
            self.assertEqual(text,' '.join(x['ko'] for x in self.plan['lines'] if x['shot']==shot))
        self.assertEqual([len(doc['scenes'][i]['cues']) for i in (0,7)],[3,2])

    def test_text_markers_and_order(self):
        for field in ('ko','en','spokenKo','shot','tick'):
            record = deepcopy(self.record)
            record['scenes'][1]['cues'][0][field] = 'changed'
            with self.assertRaises(ValueError):
                v.validate(record,self.plan)
        scenes = self.record['scenes']
        for bad in (scenes[:-1],scenes[::-1],[scenes[0]]+scenes[:-1]):
            with self.assertRaises(ValueError):
                v.validate(dict(self.record,scenes=bad),self.plan)

    def test_rehashed_draft_is_not_a_lock(self):
        for fields in (dict(status='draft'),dict(approvedForNarration=False),dict(publicUseConfirmed=True)):
            plan = dict(self.plan,**fields)
            with self.assertRaises(ValueError):
                v.validate(dict(self.record,planSha=v.b.signature(plan)),plan)

    def test_reject_before_resource_checks(self):
        with patch.object(v,'verify') as verify, patch.object(v,'guard') as guard:
            with self.assertRaises(ValueError):
                v.once('wrong',self.record)
            with patch.object(v.Path,'exists',return_value=True), self.assertRaises(ValueError):
                v.once(v.digest(self.record),self.record)
            with self.assertRaises(ValueError):
                v.binding(116)
            verify.assert_not_called()
            guard.assert_not_called()


if __name__=='__main__':
    unittest.main()
