"""Pinned text records and in-memory clocks only. No media, resource or subprocess work."""
from itertools import groupby
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sound119 as s
from heard130 import encode


def fixture():
    # Tiny synthetic samples exercise rounding, not real recordings or playback.
    p = s.read(s.P/'plans/119.json')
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
        kept[key] = dict(id=key,shot=name,sha256=pin,samples=cursor-start,file=f'native/{key}.wav',
                         asrSamples=(cursor-start)//2)
    pcm = bytes(range(4))*(cursor//2)
    gate = dict(n=119,plan=s.PLAN,audit='2'*64,voice='3'*64,listen='4'*64,listened=True,acceptedRaw=True,
                holds=[],resolutions=[],reviewed=list(range(1,68)),humanApproved=False)
    job = dict(n=119,plan=s.PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               samples48=cursor,rate=48000,pcmSha=s.digest(pcm),fps=60,frames=s.frame(cursor),
               cues=cues,shots=shots,paddingSamples=0,localReviewOnly=True,humanApproved=False,sourceAudio=False)
    return job,pcm,(kept,dict(pcmSha=job['pcmSha'],samples48=cursor,reviewedFlags={}))


class TABS(unittest.TestCase):
    def test_original_voice_inventory_profile_and_readback(self):
        j,_,(kept,note) = fixture()
        base = s.voice.base
        profile = dict(profile=base.PROFILE,driver=base.DRIVER,reference=base.REF,referenceText=base.WORDS)
        plan,pilot,trial = s.voice.PINS[119]
        scenes = s.binding.paragraphs(s.read(s.P/'plans/119.json'))
        req = dict(n=119,planSha=plan,pilotSha=pilot,trial=trial,story=s.binding.DRAFT,
                   scenes=scenes,adapter=s.TOOLS['voice119.py'],channel=profile)
        files = {'native/takes.json':b'{}','asr/job.json':b'{}','asr/voice.asr-review.json':b'{}'}
        note.update(job=s.digest(files['asr/job.json']),firstSourceSHA={k:s.digest(k.encode()) for k in kept})
        sha,raw = s.sha,s.Path.read_bytes
        for wrong in (False,True):
            if wrong:
                profile['reference']='0'*64
            files['request.json'] = encode(req)
            fingerprint = s.voice.digest(req)
            root = s.A/'119'/('vox-'+fingerprint[:16])
            source = dict(n=119,nativeRate=48000,asrRate=24000,items=list(kept.values()),
                          fingerprint=fingerprint,inputSha=s.digest(files['request.json']),
                          takesSha=s.digest(files['native/takes.json']))
            files['result.json'] = encode(source)
            note['voice'] = s.digest(files['result.json'])
            audit = dict(n=119,driver=s.TOOLS['readback119.py'],voice=note['voice'],plan=plan,
                         jobSha=note['job'],reportSha=s.digest(files['asr/voice.asr-review.json']),
                         items=[dict(id=k,clip=0,asrSha=pin) for k,pin in note['firstSourceSHA'].items()])
            files['asr/audit.json'] = encode(audit)
            note['audit'] = s.digest(files['asr/audit.json'])
            def data(p):
                return files[p.relative_to(root).as_posix()] if p.is_relative_to(root) else raw(p)
            with (patch.object(s.Path,'read_bytes',data),
                  patch.object(s,'sha',side_effect=lambda p:s.digest(data(p)) if p.is_relative_to(root) else sha(p))):
                if wrong:
                    with self.assertRaisesRegex(ValueError,'Wrong narration'):
                        s._book(root,note)
                else:
                    self.assertEqual(s._book(root,note),kept)

    def test_channel_policy_and_credit_endings(self):
        s._policy()
        self.assertEqual(s.M.name,'Nimbus-Eveningland.mp3')
        self.assertIs(s.pilot_ranges,s.prior.pilot_ranges)
        self.assertIs(s.mix_filters,s.prior.mix_filters)
        self.assertNotIn(119,s.prior.PINS)
        doc = s.read(s.P/'trials/130-copy-v1.json')
        s.check_credits(doc)
        for language in ('ko','en'):
            for bad in ('',s.CREDITS[language]+'\n#extra',s.CREDITS[language].replace('13','12')):
                with self.assertRaises(ValueError):
                    s.check_credits({**doc,language:dict(description='TABS\n\n'+bad)})

    def test_checked_readback_and_exact_words(self):
        j,pcm,(kept,note) = fixture()
        edits = {k:encode(dict(shot=k)) for k in kept}
        evidence = [dict(id=k,shot=r['shot'],activeMedianDb=-15,secondMinusFirst=0,drops=[],
                         clip=0,tailOk=True,holds=[],longGaps=[],samples48=r['samples'],
                         firstActiveMs=0,lastActiveMs=r['samples']/48,blindAsrSha=k,asrSha=s.digest(edits[k]))
                    for k,r in kept.items()]
        joins = s.clock.compare(evidence)
        note.update(joins=joins,heard={},firstSourceSHA={k:k for k in kept})
        chosen = dict(n=119,items=list(kept.values()),origins={k:'0'*64 for k in kept})
        report = dict(n=119,plan=s.PLAN,items=evidence,joins=joins,wordChanges={},
                      listen=j['gate']['listen'],mapped=s.CUES)
        rows = chosen,report,edits
        j['voice'] = j['gate']['voice'] = s.digest(encode(chosen))
        j['audit'] = j['gate']['audit'] = s.digest(encode(report))
        read,sha = s.read,s.sha
        with (patch.object(s,'_takes',return_value=(kept,note)),
              patch.object(s,'read',side_effect=lambda path:note if path==s.P/s.RECEIPT else read(path)),
              patch.object(s,'sha',side_effect=lambda path:j['gate']['listen'] if path==s.P/s.RECEIPT else sha(path))):
            self.assertEqual(len(s.check_selection(j,rows,pcm)),18)
            with self.assertRaises(ValueError):
                s.check_selection(j,(chosen,report,dict(edits,s12=b'other')),pcm)
            report['items'][3]['secondMinusFirst']=-5.1
            j['audit']=j['gate']['audit']=s.digest(encode(report))
            with self.assertRaises(ValueError):
                s.check_selection(j,rows,pcm)

    def test_required_listening_pin_and_native_origin(self):
        j,pcm,(kept,note) = fixture()
        note.update(n=119,plan=s.PLAN,allCueIds=s.CUES,fullRawListening=True,acceptedRaw=True,
                    localReviewOnly=True,humanApproved=False,voice='f'*64,comments=['test']*18,
                    joins=[dict(holds=[],deltaDb=0,naturalGapMs=90)]*17)
        key = s.digest(encode(note))
        gate = dict(j['gate'],listen=key,voice=s.digest(encode(dict(n=119,items=list(kept.values()),
                    origins={k:note['voice'] for k in kept}))))
        cut = SimpleNamespace(__file__=s.P/'voice_cut119.py',PIN=key,LISTEN=s.P/s.RECEIPT)
        with (patch.dict(sys.modules,voice_cut119=cut),patch.object(s.Path,'is_file',return_value=True),
              patch.object(s.Path,'read_bytes',return_value=encode(note)),
              patch.object(s.Path,'glob',return_value=[s.A/'119/vox-fake']),
              patch.object(s,'_book',return_value=kept)):
            self.assertEqual(s._takes(gate),(kept,note))
            for name in ('listen','voice'):
                with self.assertRaises(ValueError):
                    s._takes(dict(gate,**{name:'0'*64}))
            cut.PIN = '0'*64
            with self.assertRaises(ValueError):
                s._takes(gate)

    def test_native_pilot_centred_on_second_game(self):
        n = 48000
        j = dict(samples48=114*n,shots=[dict(shot=name,start48=start*n,end48=end*n)
                  for name,start,end in [('G1',0,3),('D1',3,72),('G2',72,76),('D11',76,111),('G3',111,114)]])
        p = s.pilot_ranges(j)
        self.assertEqual(p['ranges48'],[[0,720000],[3192000,3912000],[4752000,5472000]])
        self.assertEqual(p['joins48'],[n*3,n*72,n*76,n*111])
        self.assertTrue(p['plannedOnly'])
        self.assertFalse(p['sourceAudio'])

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
            for change in [dict(listened=False),dict(acceptedRaw=False),dict(holds=['tail']),dict(listen='short'),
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
