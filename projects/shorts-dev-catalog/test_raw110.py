import unittest
from copy import deepcopy

import raw110 as r
from series import P,Q,read,sha


class AtticVoice(unittest.TestCase):
    def test_launch(self):
        plan,config=r.launch()
        self.assertEqual(len(plan['lines']),59)
        self.assertEqual(config['engine'],read(r.ROOT/'voice-start-1.json')['engine'])

    def test_reject_missing_listen_or_release(self):
        flags={'5':['words']}
        doc=dict(n=110,plan=r.PLAN,retakes=[],revisions=[],reused=0,holds=[],flags=flags,
                 acceptedRaw=True,listened=True,mixedListening=False,notes=['test'],additionalChecks=[5])
        r.validate(doc,flags)
        for k,v in [('acceptedRaw',False),('flags',{}),('additionalChecks',[]),('listened',False),
                    ('plan','other'),('retakes',[5]),('reused',False),('humanApproved',True),
                    ('uploaded',True),('notes',[]),('holds',['unfinished'])]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                r.validate(dict(doc,**{k:v}),flags)

    def test_original_blind_fixture(self):
        # This earlier unmodified script has both ignored and flagged examples.
        gate=read(P/'trials/106-original-listening.json')
        path=P/'drafts/106-voice-1.json'
        plan=r.raw.checked(path,gate['plan'])
        proof=r.raw.checked(Q/'106'/('voice-'+gate['plan']+'.json'),gate['voice'])
        audit,words,pcm,flags=r.raw.blind(106,gate,plan,proof)
        self.assertEqual(len(words),62)
        self.assertTrue(flags)
        self.assertEqual(flags,gate['flags'])
        self.assertEqual(sum(map(len,pcm)),gate['samples']*2)
        for field,value in [('shot','wrong'),('file','110-a.wav'),('samples',0),('id',True)]:
            changed=deepcopy(proof)
            changed['items'][0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):
                r.raw.blind(106,gate,plan,changed)
        with self.assertRaises(ValueError):
            r.raw.blind(110,gate,plan,proof)

    def test_listening_reel_identity(self):
        gate=read(P/'trials/106-voice-gate.json')
        plan=r.raw.checked(P/'plans/106.json',gate['plan'])
        proof=r.raw.checked(Q/'106'/('voice-'+gate['plan']+'.json'),gate['voice'])
        _,_,pcm,flags=r.raw.blind(106,gate,plan,proof)
        self.assertEqual(flags,gate['flags'])
        monitor=r.raw.verify_copy(106,gate,proof,pcm)
        self.assertEqual(monitor['monitor'],gate['rawMonitor'])
        with self.assertRaises(ValueError):
            r.raw.verify_copy(106,gate,proof,pcm[::-1])
