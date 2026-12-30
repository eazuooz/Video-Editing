"""CPU-only checks. No editor, decoded media, lease or output creation."""
from copy import deepcopy
from itertools import groupby
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import assembly117 as a
import test_compose117 as composition


def sample_job():
    """Synthetic word edges and exact game offsets, for exercising interfaces only."""
    plan = a.clock.takes_plan()
    job = composition.fixture(plan)
    cursor = 0
    for cue in job['cues']:
        # Give long English examples room without touching the three game windows.
        delta = cursor-cue['start']
        for name in ('start','captionStart','captionEnd','anchorFrame','firstFrame'):
            if name in cue:
                cue[name] += delta
        for name in ('start48','end48'):
            cue[name] += 800*delta
        for name in ('changes','firstChange'):
            if name in cue:
                m = cue[name]
                m['frame'] += delta
                m['words'] = [m['phrase'].replace(' ','')]
                m['start48'] += 800*delta
                m['end48'] += 800*delta
        if cue['shot'].startswith('D'):
            cue['count'] += 50
            cue['captionEnd'] += 50
            cue['end48'] += 40000
            cue['clockFrames'] = a.clock.ticks(cue)
        cursor += cue['count']
    for name,group in groupby(job['cues'],key=lambda r:r['shot']):
        if name in plan['gameShots']:
            a.clock.attach_game(list(group),plan['gameShots'][name])
    game = sum(c['count'] for c in job['cues'] if c['shot'].startswith('G'))
    job.update(frames=cursor,samples48=cursor*800-4,gameFrames=game,engineFrames=cursor-game)
    return job


class Forza(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = sample_job()
        cls.assembly = a.Assembly(117)

    def test_metadata_does_not_open_pixels(self):
        original = Path.open
        def text_or_font(path,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(path.suffix.lower(),('.py','.json','.jsonl','.txt','.cs','.ttf','.meta'))
            return original(path,mode,*args,**kwargs)
        with patch.object(Path,'open',text_or_font):
            self.assertEqual(a._sources(),'fbdfe27cd9163c1f5bfa4dea8ba82d5293a5755372ada80528c2de8d64ccbd9f')
            plan = a.compose117._validate(self.job)
            log = a.game117._records(plan)
            self.assertEqual(len(a.game117.index(self.job,plan,log)),self.job['gameFrames'])
            a.compose117.resolve()

    def test_measured_readability_stress_only(self):
        # The old pickup is not accepted. Its boundaries only stress the subtitle lengths.
        note = a.read(a.P/'trials/117-pickup-listen-v1.json')
        self.assertFalse(note['acceptedRaw'])
        lines = a.clock.takes_plan()['lines']
        offset,rows = 0,[]
        for item in note['items']:
            for row in item['cues']:
                rows.append(dict(lines[row['id']-1],captionStart=(offset+row['start48']+799)//800,
                                 captionEnd=(offset+row['end48']+799)//800))
            offset += item['samples48']
        sub,en = a.captions(dict(n=117,plan=a.clock.PLAN,cues=rows,frames=(offset+799)//800))
        self.assertFalse(en['holds'])
        self.assertEqual([r['ko'] for r in sub],[r['ko'] for r in lines])
        self.assertEqual(sub[28]['en'],'Trees')
        for i,token in [(9,'1/24'),(11,'15°'),(17,'7.5°'),(42,'1/60'),(43,'16 px'),
                        (44,'0 px'),(49,'30 to 60'),(50,'6°'),(52,'12°'),(59,'180°'),(64,'90°')]:
            self.assertIn(token,sub[i-1]['en'])

    def test_captions_never_expand_over_a_gap(self):
        sub,report = self.assembly.captions(self.job)
        self.assertFalse(report['holds'])
        for c,s in zip(self.job['cues'],sub,strict=True):
            self.assertEqual((s['start'],s['end']),(c['captionStart'],c['captionEnd']))
        for change in (dict(captionEnd=3),dict(ko='replaced'),dict(captionStart=10**6)):
            job = deepcopy(self.job)
            job['cues'][0].update(change)
            self.assertRaises(ValueError,a.captions,job)

    def test_samples_cover_disclosures_and_game_pointer(self):
        samples = self.assembly.samples(self.job)
        self.assertEqual(samples,sorted(set(samples)))
        for cue in self.job['cues']:
            self.assertIn(cue['anchorFrame'],samples)
            if 'firstFrame' in cue:
                self.assertTrue({cue['firstFrame']-1,cue['firstFrame']}<=set(samples))
            if cue['id'] in (23,34,37,47,51):
                first = cue['start']+cue['clockFrames'].index(1)
                self.assertTrue({first-1,first,first+1}<=set(samples))
            if cue['id']==70:
                stop = cue['start']+cue['sourcePts'].index(23585*256)
                self.assertTrue({stop-1,stop}<=set(samples))
        self.assertEqual(samples[-1],self.job['frames']-1)

    def test_guarded_editor_releases_reader(self):
        editor = a.Assembly()
        with patch.object(a.game117,'prepare') as prepare,patch.object(a.game117,'Reader') as reader, \
             patch.object(editor,'owned') as owned,patch.object(editor.composer,'Composer') as compose:
            with self.assertRaises(ValueError),editor.editor(self.job,None):
                self.fail()
            prepare.assert_not_called()
            editor._phase = 'preview-117'
            compose.side_effect = ValueError('bad guide')
            with self.assertRaisesRegex(ValueError,'bad guide'),editor.editor(self.job,None):
                self.fail()
            reader.return_value.close.assert_called_once_with()
            owned.assert_called_with('preview-117')

    def test_no_worker_for_mismatch(self):
        self.assertRaises(ValueError,a.Assembly,118)
        self.assertRaises(ValueError,a._paths,'0'*20)
        self.assertRaises(ValueError,a._paths,'../'+61*'a')
        with patch.object(a.voice,'scope',side_effect=ValueError('scope')), \
             patch.object(a.shared.Assembly,'resource') as reserve:
            with self.assertRaisesRegex(ValueError,'scope'),self.assembly.resource('mix-117'):
                self.fail()
            reserve.assert_not_called()
        with patch.object(self.assembly,'resource') as reserve:
            self.assertRaises(ValueError,self.assembly.mix,('a'*64,{},self.job,None,b'',None,None,None))
            reserve.assert_not_called()

    def test_immutable_edition_input_tuple(self):
        job = deepcopy(self.job)
        keys = [f's{i:02}' for i in range(1,20)]
        edits = {k:k.encode() for k in keys}
        selected = {'n':117}
        report = dict(items=[dict(id=k,asrSha=a.digest(edits[k])) for k in keys])
        rows = (selected,report,edits)
        pcm = b'fixture'
        job.update(shots=keys,pcmSha=a.digest(pcm),voice=a.digest(a.encode(selected)),audit=a.digest(a.encode(report)))
        job['gate']['listen'] = 'fixture'
        pins = {**a.PINS,'trials/117-selected-listen-v1.json':'fixture'}
        selection_pins = job['voice'],job['audit'],job['pcmSha']
        sound,selection = Mock(),Mock()
        sound.M,sound.MUSIC = a.edit.M,'test'
        with patch.object(a,'_services',return_value=(sound,selection)),patch.object(a,'disk'), \
             patch.object(a,'PINS',pins),patch.object(a,'SELECTION',selection_pins), \
             patch.object(a.voice,'scope'),patch.object(a,'_sources',return_value='sample'), \
             patch.object(a,'sha',return_value='test'),patch.object(a.clock,'build',return_value=(job,rows,pcm)), \
             patch.object(a.game117,'prepare') as prepare,patch.object(a.shared.Assembly,'resource') as acquire:
            bundle = self.assembly.inputs()
            pin,meta,_,_,_,qa,media,dest = bundle
            self.assertEqual(pin,a.digest(a.encode(meta)))
            self.assertEqual((qa,media,dest),a._paths(pin))
            evidence = dict(self.assembly.evidence(bundle))
            self.assertEqual(a.digest(evidence[qa/'inputs.json']),pin)
            self.assertEqual(a.digest(evidence[qa/'english.json']),meta['english'])
            self.assertEqual(evidence[qa/'s19-words.json'],edits['s19'])
            edits['s01'] = b'changed'
            self.assertRaisesRegex(ValueError,'selection',self.assembly.inputs)
            prepare.assert_not_called()
            acquire.assert_not_called()
            sound.mix.assert_not_called()


if __name__=='__main__':
    unittest.main()
