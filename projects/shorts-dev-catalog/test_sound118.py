"""Pinned text records and in-memory clocks only. No media, resource or subprocess work."""
from itertools import groupby
import unittest
from unittest.mock import patch

import sound118 as s
from heard130 import encode


def fixture():
    # Tiny synthetic samples exercise rounding, not real recordings or playback.
    p = s.read(s.P/'plans/118.json')
    cursor,cues,shots,kept = 0,[],[],{}
    for j,(name,group) in enumerate(groupby(p['lines'],key=lambda c:c['shot']),1):
        key,start,ids = f's{j:02}',cursor,[]
        for line in group:
            ids.append(line['id'])
            cues.append(dict(line,take=key,start48=cursor+20,end48=cursor+1560))
            cursor += 1602
        pin = s.digest(key.encode())
        shots.append(dict(id=key,file=f'native/{key}.wav',shot=name,sha256=pin,cues=ids,
                          start48=start,end48=cursor,start=s.frame(start),count=s.frame(cursor)-s.frame(start)))
        kept[key] = dict(shot=name,sha256=pin,samples=cursor-start)
    pcm = bytes(range(4))*(cursor//2)
    gate = dict(n=118,plan=s.PLAN,audit=s.AUDIT,voice=s.VOICE,listen=s.LISTEN,listened=True,acceptedRaw=True,
                holds=[],resolutions=[],reviewed=list(range(1,68)),humanApproved=False)
    job = dict(n=118,plan=s.PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               samples48=cursor,rate=48000,pcmSha=s.digest(pcm),fps=60,frames=s.frame(cursor),
               cues=cues,shots=shots,paddingSamples=0,localReviewOnly=True,humanApproved=False,sourceAudio=False)
    return job,pcm,(kept,dict(pcmSha=job['pcmSha'],samples48=cursor,reviewedFlags={}))


class DrawingDeskSound(unittest.TestCase):
    def test_channel_policy_and_credit_endings(self):
        s._policy()
        self.assertEqual(s.M.name,'Nimbus-Eveningland.mp3')
        self.assertIs(s.pilot_ranges,s.prior.pilot_ranges)
        self.assertIs(s.mix_filters,s.prior.mix_filters)
        self.assertNotIn(118,s.prior.PINS)
        doc = s.read(s.P/'trials/130-copy-v1.json')
        s.check_credits(doc)
        for language in ('ko','en'):
            for bad in ('',s.CREDITS[language]+'\n#extra',s.CREDITS[language].replace('13','12')):
                with self.assertRaises(ValueError):
                    s.check_credits({**doc,language:dict(description='skribbl.io\n\n'+bad)})

    def test_pinned_originals_and_listening(self):
        rows,note = s._takes()
        self.assertEqual(rows,s._book())
        self.assertEqual(s.sha(s.P/'plans/118.json'),s.PLAN)
        self.assertEqual(note['samples48'],6011520)
        self.assertEqual(s.frame(note['samples48']),7515)
        self.assertEqual(note['pcmSha'],'d1fc4b9b82c2c4fcfd5ef513ea926b9b1599b0a9e96bf725769c93e12232d3a3')
        origins = {k:s.NATIVE for k in rows}
        self.assertEqual(s.digest(encode(dict(n=118,items=list(rows.values()),origins=origins))),s.VOICE)
        for key in ('LISTEN','NATIVE','BLIND'):
            with patch.object(s,key,'0'*64),self.assertRaises(ValueError):
                s._takes()

    def test_native_g2_pilot_and_join_points(self):
        cursor,blocks = 0,[]
        for item in s._book().values():
            end = cursor + item['samples']
            blocks.append(dict(shot=item['shot'],start48=cursor,end48=end))
            cursor = end
        plan = s.pilot_ranges(dict(samples48=cursor,shots=blocks))
        self.assertEqual(plan['ranges48'],[[0,720000],[2173440,2893440],[5291520,6011520]])
        self.assertEqual(plan['joins48'],[145920,284160,583680,2472000,2594880,2879040,5436480,5865600])
        self.assertTrue(plan['plannedOnly'])
        self.assertFalse(plan['sourceAudio'])

    def test_exact_native_endpoint_and_18_take_digests(self):
        j,pcm,source = fixture()
        with patch.object(s,'_takes',return_value=source):
            parts = s.check_voice(j,pcm)
        self.assertEqual((len(parts),len(j['cues'])),(18,67))
        self.assertEqual(parts[-1]['end48']*2,len(pcm))
        self.assertLess(j['samples48'],800*j['frames'])
        for r in parts:
            self.assertEqual(r['pcm'],s.digest(pcm[2*r['start48']:2*r['end48']]))
        self.assertEqual(s.pilot_ranges(j)['ranges48'],[[0,j['samples48']]])

    def test_refuse_missing_listening_or_changed_voice(self):
        j,pcm,source = fixture()
        with patch.object(s,'_takes',return_value=source):
            for change in [dict(listened=False),dict(acceptedRaw=False),dict(holds=['tail']),dict(listen='a'*64),
                           dict(voice='c'*64),dict(audit='d'*64),dict(reviewed=list(range(1,67))),
                           dict(resolutions=[dict(verified=False)]),
                           dict(resolutions=[dict(verified=True,shot='s01',flag='tail',evidence='false')])]:
                with self.subTest(change=change),self.assertRaises(ValueError):
                    s.check_voice(dict(j,gate=dict(j['gate'],**change)),pcm)
            for change in [dict(n=116),dict(plan='e'*64),dict(sourceAudio=True),dict(humanApproved=True),
                           dict(localReviewOnly=False),dict(paddingSamples=1),dict(rate=24000),dict(fps=30)]:
                with self.subTest(change=change),self.assertRaises(ValueError):
                    s.check_voice(dict(j,**change),pcm)
            for changed in (pcm[2:],pcm+b'\0\0',pcm[::-1]):
                with self.assertRaises(ValueError):
                    s.check_voice(j,changed)
            with self.assertRaisesRegex(ValueError,'listened native PCM'):
                s.check_voice(dict(j,pcmSha=s.digest(pcm[::-1])),pcm[::-1])

    def test_reject_substituted_takes_and_wrong_cues(self):
        for block,index,change in [('shots',2,dict(sha256='0'*64)),('shots',17,dict(sha256='1'*64)),
                                   ('shots',0,dict(file='replacement.wav')),
                                   ('shots',1,dict(start48=0)),('shots',1,dict(count=7)),
                                   ('cues',0,dict(sourceAudio=True)),('cues',4,dict(ko='다른 대사')),
                                   ('cues',2,dict(take='s06')),('cues',5,dict(start48=0))]:
            j,pcm,source = fixture()
            j[block][index].update(change)
            with self.subTest(change=change),patch.object(s,'_takes',return_value=source),self.assertRaises(ValueError):
                s.check_voice(j,pcm)

    def test_no_mix_without_its_worker(self):
        with patch.object(s,'guard') as guard, patch.object(s,'read',return_value={'phase':'mix-117'}):
            guard.return_value.LEASE = 'mock'
            with self.assertRaisesRegex(ValueError,'Lost local mix owner'):
                s._owner()()

    def test_locked_mix_recipe(self):
        chain = s.mix_filters(576000,2,-18)
        self.assertIn('sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350',chain)
        self.assertIn('[vo][duck]amix=inputs=2:normalize=0,atrim=end_sample=576000',chain)
        levels = dict(gainDb=2.,musicGainDb=-18.,narration={'input_i':'-18'},background={'input_i':'-14'},
                      final={'input_i':'-16.5','input_tp':'-1.5'},correction=0.,musicStart=13,fadeIn=.18,
                      fadeOut=.75,voicePadding=0,voiceStretch=False,musicDucked=True,localReviewOnly=True,
                      sourceAudio=False,musicLicense=s.LICENSE,musicCredits=s.CREDITS,masterPackets='SHA256='+'2'*64)
        s._levels(levels)
        for change in [dict(final={'input_i':'-16','input_tp':'-1.49'}),dict(voiceStretch=True),
                       dict(musicStart=0),dict(musicDucked=False),dict(musicCredits={})]:
            with self.assertRaises(ValueError):
                s._levels(dict(levels,**change))


if __name__=='__main__':
    unittest.main()
