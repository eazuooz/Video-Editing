import unittest

import match106 as m


class ListeningCopy(unittest.TestCase):
    def test_cue_and_audio_binding(self):
        data=bytes(480000)+b'aa'
        digest=m.pickup.raw.digest
        heard=dict(samples=240001,betweenTakes=6000,pcm=digest(data),
                   slices=[digest(data[:-2]),digest(data[-2:])])
        spec=dict(voice='r1',plan='p1',listen=[0,10],playback=heard)
        mon=dict(voice='r1',plan='p1',starts=[0,10],betweenTakes=6000)
        m.compare(spec,mon,data)
        for patch in (dict(starts=[0]),dict(betweenTakes=7200),dict(voice='r2'),dict(plan='p2')):
            with self.assertRaises(ValueError):
                m.compare(spec,dict(mon,**patch),data)
        with self.assertRaises(ValueError):
            m.compare(spec,mon,data[:-1]+b'b')
        with self.assertRaises(ValueError):
            m.compare(dict(spec,playback=dict(heard,slices=heard['slices'][:1])),mon,data)

    def test_actual_listened_evidence(self):
        self.assertEqual(m.sha(m.AUDITION),m.SHA)
        doc=m.read(m.AUDITION)
        self.assertEqual(doc['playback']['samples'],doc['samples']+61*6000)
        self.assertEqual(doc['reviewed'],list(range(1,63)))
        self.assertEqual(doc['otherTakes']+len(doc['lines']),62)
        self.assertIn('29',doc['lines'])
        self.assertFalse(doc['acceptedRaw'])
