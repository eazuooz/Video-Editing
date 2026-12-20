import unittest

import assembly106 as assembly
import film106_v2 as film
import paired106
import revised106 as rev
from series import P,read,sha


class Revised(unittest.TestCase):
    def test_actual_first_audition(self):
        spec=rev.checked(rev.match106.AUDITION,rev.match106.SHA)
        path=rev.pickup.OLD if rev.pickup.OLD.exists() else rev.raw.PLAN
        old=rev.checked(path,rev.pickup.PLAN)
        self.assertEqual(spec['newPlan'],paired106.PLAN)
        proposal=rev.pickup.proposal(old,spec['lines'])
        self.assertEqual(paired106.PLAN,rev.pickup.first.digest(rev.pickup.first.serialized(proposal)))
        self.assertEqual(old['gameShots'],proposal['gameShots'])
        self.assertEqual(old['experiments'],proposal['experiments'])
        self.assertEqual([i['shot'] for i in proposal['lines']],[i['shot'] for i in old['lines']])
        self.assertEqual(len(spec['lines']),14)
        self.assertEqual(len(proposal['lines']),62)
        for r in proposal['lines']:
            text=r['ko']
            rows,z,_=assembly.cut.subtitle_lines(text,assembly.edit.BREAKS.get(r['id']))
            self.assertGreaterEqual(z,46)
            self.assertEqual(' '.join(rows),text)
            self.assertLessEqual(len(assembly.edit.SHORT.get(r['en'],r['en'])),36)

    def test_reuse_needs_both_audio_and_word_identity(self):
        audit=dict(files={'asr/c001.json':'words'})
        old=[dict(id=i,shot='D1',sha256='first',textSha='text') for i in (1,2)]
        new=[old[0],dict(old[1],sha256='second',textSha='other')]
        self.assertEqual(rev.reuse(old,new,[2],audit,audit),{'c001':'words'})
        for altered in ([dict(old[0],sha256='changed'),new[1]],old,
                        [old[0],dict(new[1],shot='D2')],[old[0],dict(new[1],textSha='text')]):
            with self.assertRaises((ValueError,AssertionError,RuntimeError)):
                rev.reuse(old,altered,[2],audit,audit)
        with self.assertRaises((ValueError,AssertionError,RuntimeError)):
            rev.reuse(old,new,[2],audit,dict(files={'asr/c001.json':'other'}))

    def test_capture_includes_unchanged_and_revised_sources(self):
        self.assertEqual(assembly.STEPS[0],('film106_v2.py',''))
        self.assertIs(assembly.edit.film,film)
        self.assertIs(assembly.raw,rev)
        self.assertTrue({'film106.py','film106_v2.py','revised106.py','rawcheck106.py','pickup106.py',
                         'trials/106-voice-edit-1.json','drafts/106-voice-1.json'}<=set(assembly.PROGRAMS))
        self.assertTrue(all(sha(P/k)==h for k,h in read(rev.raw.SOURCE)['programs'].items()))
        paired106.final_audio.sources()


if __name__=='__main__':
    unittest.main()
