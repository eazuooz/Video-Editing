"""Check edition clocks and identifiers in memory. No reads of audio, leases or external jobs."""
from itertools import groupby
import unittest
from unittest.mock import patch

import revised_sound as sound


def fixture(n):
    plan = sound.read(sound.P/f'plans/{n}.json')
    groups = groupby(plan['lines'], key=lambda v: v['shot'])
    at = 0
    cues, shots = [], []
    for i, (name, block) in enumerate(groups, 1):
        key, start, ids = f's{i:02}', at, []
        for c in block:
            ids.append(c['id'])
            cues.append(dict(c, take=key, start48=at+10, end48=at+1560))
            at += 1602
        shots.append(dict(id=key, shot=name, start48=start, end48=at, start=sound.frame(start),
                          count=sound.frame(at)-sound.frame(start), sha256=sound.digest(key.encode()), cues=ids))
    pcm = bytes(range(4))*(at//2)
    gate = dict(n=n, plan=sound.PINS[n], voice='a'*64, audit='b'*64, listened=True, acceptedRaw=True,
                holds=[], reviewed=[c['id'] for c in cues])
    job = dict(n=n, plan=gate['plan'], voice=gate['voice'], audit=gate['audit'], gate=gate, cues=cues, shots=shots,
               fps=60, frames=sound.frame(at), samples48=at, pcmSha=sound.digest(pcm), rate=48000,
               sourceAudio=False, humanApproved=False, localReviewOnly=True, paddingSamples=0)
    return job, pcm


class Sound(unittest.TestCase):
    def test_previous_policy_and_bilingual_credits(self):
        sound._policy()
        doc = sound.read(sound.P/'trials/130-copy-v1.json')
        for lang in ('ko', 'en'):
            suffix = sound.CREDITS[lang]
            for edited in ('', suffix+'\n#extra', suffix+'\n\n'+suffix, suffix.replace('13', '15')):
                with self.subTest(lang=lang, edited=edited), self.assertRaises(ValueError):
                    sound.check_credits({**doc, lang: {'description':'Example\n\n'+edited}})
        with self.assertRaises(ValueError):
            sound.check_credits(dict(doc, music='b'*64))

    def test_native_end_and_every_take(self):
        for n, count, lines in [(115,15,47), (116,16,51)]:
            j, pcm = fixture(n)
            rows = sound.check_voice(j, pcm)
            self.assertEqual((len(rows),len(j['cues'])), (count,lines))
            self.assertEqual(rows[-1]['end48']*2, len(pcm))
            self.assertNotEqual(rows[-1]['end48'], j['frames']*800)
            for row in rows:
                self.assertEqual(row['pcm'], sound.digest(pcm[2*row['start48']:2*row['end48']]))

    def test_pcm_and_gate_cannot_drift(self):
        j, pcm = fixture(115)
        for changed in [pcm+b'\0\0', pcm[2:], pcm[::-1]]:
            with self.assertRaises(ValueError):
                sound.check_voice(j, changed)
        for change in [dict(sourceAudio=True), dict(localReviewOnly=False), dict(rate=24000),
                       dict(paddingSamples=800), dict(fps=30), dict(voice='0'*64), dict(n=116)]:
            with self.assertRaises(ValueError):
                sound.check_voice(dict(j, **change), pcm)
        for change in [dict(listened=False), dict(acceptedRaw=False), dict(holds=['tail']),
                       dict(reviewed=j['gate']['reviewed'][:-1]), dict(audit='4'*64)]:
            with self.assertRaises(ValueError):
                sound.check_voice(dict(j, gate=dict(j['gate'], **change)), pcm)

    def test_changed_shot_or_take(self):
        for group, change in [('shots',dict(start48=1)), ('shots',dict(count=5)), ('shots',dict(cues=[4])),
                              ('cues',dict(take='s11')), ('cues',dict(sourceAudio=True)), ('cues',dict(start48=0))]:
            j, pcm = fixture(116)
            j[group][1].update(change)
            with self.assertRaises(ValueError):
                sound.check_voice(j, pcm)

    def test_comparison_spans_cover_entry_game_and_fade(self):
        j, _ = fixture(116)
        self.assertEqual(sound.pilot_ranges(j)['ranges48'], [[0, j['samples48']]])
        rate = 48000
        j.update(samples48=96*rate, shots=[dict(shot='G1', start48=0, end48=4*rate),
                                         dict(shot='D1', start48=4*rate, end48=51*rate),
                                         dict(shot='G2', start48=51*rate, end48=54*rate),
                                         dict(shot='D2', start48=54*rate, end48=96*rate)])
        entry, middle, end = sound.pilot_ranges(j)['ranges48']
        self.assertEqual((entry[0], end[1]), (0, 96*rate))
        self.assertTrue(middle[0] < 51*rate < 54*rate < middle[1])
        self.assertEqual(sum(b-a for a,b in (entry, middle, end)), 45*rate)

    def test_level_and_filter_invariants(self):
        levels = dict(gainDb=2., musicGainDb=-18., narration={'input_i':'-18'}, background={'input_i':'-14'},
                      final={'input_i':'-16.5','input_tp':'-1.5'}, correction=0., musicStart=13, fadeIn=.18,
                      fadeOut=.75, voicePadding=0, voiceStretch=False, musicDucked=True, localReviewOnly=True,
                      sourceAudio=False, musicLicense=sound.LICENSE, musicCredits=sound.CREDITS,
                      masterPackets='SHA256='+'2'*64)
        sound._levels(levels)
        for changed in [dict(final={'input_i':'-16','input_tp':'-1.49'}), dict(gainDb=1.), dict(voicePadding=1),
                        dict(musicDucked=False), dict(voiceStretch=True), dict(musicStart=0), dict(musicCredits={})]:
            with self.assertRaises(ValueError):
                sound._levels(dict(levels, **changed))
        chain = sound.mix_filters(200010,2,-18)
        self.assertIn('[bg][key]sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350', chain)
        self.assertIn('[vo][duck]amix=inputs=2:normalize=0,atrim=end_sample=200010', chain)

    def test_wrong_edition_or_clock(self):
        j, _ = fixture(115)
        key = 'e'*20
        root = sound.A/'115'/key
        qa = sound.Q/'115'/('edition-'+key)
        meta = dict(n=115, plan=j['plan'], voice=j['voice'], audit=j['audit'], music=sound.MUSIC,
                    pcm=j['pcmSha'], frameCount=j['frames'], localReviewOnly=True, humanApproved=False, clock='f'*64)
        files = {qa/'inputs.json':meta, qa/'timeline.json':j, qa/'listening.json':j['gate']}
        hashes = {qa/'inputs.json': 'e'*64, qa/'timeline.json':'f'*64}
        def logical(path):
            return qa/path.name
        with patch.object(sound, 'sha', lambda p:hashes[logical(p)]), patch.object(sound, 'read', lambda p: files[logical(p)]):
            self.assertEqual(sound._edition(root, qa, j), 'e'*64)
            self.assertEqual(sound._edition(root.resolve(), qa.resolve(), j), 'e'*64)
            with self.assertRaises(ValueError):
                sound._edition(sound.A/'116'/key, qa, j)
            hashes[qa/'timeline.json'] = '0'*64
            with self.assertRaises(ValueError):
                sound._edition(root, qa, j)


if __name__ == '__main__':
    unittest.main()
