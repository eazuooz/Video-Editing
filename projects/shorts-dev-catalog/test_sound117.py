"""Pinned text records and in-memory clocks only. No media, resource or subprocess work."""
from itertools import groupby
import unittest
from unittest.mock import patch

import sound117 as s
from heard130 import encode


def fixture():
    # Tiny synthetic samples exercise rounding, not real recordings or playback.
    p = s.read(s.P/'plans/117.json')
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
    gate = dict(n=117,plan=s.PLAN,audit=s.AUDIT,voice=s.VOICE,listen=s.LISTEN,listened=True,acceptedRaw=True,
                holds=[],reviewed=list(range(1,72)),humanApproved=False)
    job = dict(n=117,plan=s.PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               samples48=cursor,rate=48000,pcmSha=s.digest(pcm),fps=60,frames=s.frame(cursor),
               cues=cues,shots=shots,paddingSamples=0,localReviewOnly=True,humanApproved=False,sourceAudio=False)
    return job,pcm,(kept,dict(pcmSha=job['pcmSha'],samples48=cursor))


class ForzaSound(unittest.TestCase):
    def test_channel_policy_and_credit_endings(self):
        s._policy()
        self.assertEqual(s.M.name,'Nimbus-Eveningland.mp3')
        self.assertIs(s.pilot_ranges,s.prior.pilot_ranges)
        self.assertIs(s.mix_filters,s.prior.mix_filters)
        self.assertNotIn(117,s.prior.PINS)
        doc = s.read(s.P/'trials/130-copy-v1.json')
        s.check_credits(doc)
        for language in ('ko','en'):
            for bad in ('',s.CREDITS[language]+'\n#extra',s.CREDITS[language].replace('13','12')):
                with self.assertRaises(ValueError):
                    s.check_credits({**doc,language:dict(description='Forza\n\n'+bad)})

    def test_pinned_retained_readings(self):
        kept,note = s._takes()
        original = s._book('vox-675826d214d74106',s.NATIVE)
        self.assertEqual(set(kept),set(original))
        self.assertEqual([k for k,v in kept.items() if original[k]!=v],['s12','s16'])
        self.assertEqual(kept['s16'],s._book('pickup-829bca2361a1f20b',s.PICKUP)['s16'])
        self.assertNotEqual(kept['s12'],s._book('pickup-829bca2361a1f20b',s.PICKUP)['s12'])
        self.assertEqual(note['samples48'],5890080)
        self.assertEqual(s.frame(note['samples48']),7363)
        origins = {k:note['selected'][k]['result'] if k in note['selected'] else s.NATIVE for k in kept}
        self.assertEqual(s.digest(encode(dict(n=117,items=list(kept.values()),origins=origins))),s.VOICE)
        self.assertEqual(note['pcmSha'],'8ee40b80508fb574cb4c0760e27322d38be42436ac6303d88d0396bb17e327f9')
        with self.assertRaises(ValueError):
            s._book('vox-675826d214d74106',s.PICKUP)

    def test_exact_native_endpoint_and_19_take_digests(self):
        j,pcm,source = fixture()
        with patch.object(s,'_takes',return_value=source):
            parts = s.check_voice(j,pcm)
        self.assertEqual((len(parts),len(j['cues'])),(19,71))
        self.assertEqual(parts[-1]['end48']*2,len(pcm))
        self.assertLess(j['samples48'],800*j['frames'])
        for r in parts:
            self.assertEqual(r['pcm'],s.digest(pcm[2*r['start48']:2*r['end48']]))
        self.assertEqual(s.pilot_ranges(j)['ranges48'],[[0,j['samples48']]])

    def test_refuse_missing_listening_or_changed_voice(self):
        j,pcm,source = fixture()
        with patch.object(s,'_takes',return_value=source):
            for change in [dict(listened=False),dict(acceptedRaw=False),dict(holds=['tail']),dict(listen='a'*64),
                           dict(voice='c'*64),dict(audit='d'*64),dict(reviewed=list(range(1,71)))]:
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

    def test_reject_replaced_s12_or_s16_and_wrong_cues(self):
        for block,index,change in [('shots',11,dict(sha256='0'*64)),('shots',11,dict(sha256='1'*64)),
                                   ('shots',15,dict(sha256='f'*64)),('shots',0,dict(file='replacement.wav')),
                                   ('shots',1,dict(start48=0)),('shots',1,dict(count=7)),
                                   ('cues',0,dict(sourceAudio=True)),('cues',4,dict(ko='다른 대사')),
                                   ('cues',2,dict(take='s06')),('cues',5,dict(start48=0))]:
            j,pcm,source = fixture()
            j[block][index].update(change)
            with self.subTest(change=change),patch.object(s,'_takes',return_value=source),self.assertRaises(ValueError):
                s.check_voice(j,pcm)

    def test_entry_g2_and_fade_windows(self):
        rate = s.RATE
        spans = s.pilot_ranges(dict(samples48=123*rate,shots=[
            dict(shot='G1',start48=0,end48=3*rate),dict(shot='D1',start48=3*rate,end48=50*rate),
            dict(shot='G2',start48=50*rate,end48=53*rate),dict(shot='D7',start48=53*rate,end48=123*rate)]))
        first,middle,end = spans['ranges48']
        self.assertEqual((first[0],end[1]),(0,123*rate))
        self.assertTrue(middle[0]<50*rate<53*rate<middle[1])
        self.assertEqual(spans['joins48'],[3*rate,50*rate,53*rate])
        self.assertTrue(spans['plannedOnly'])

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
